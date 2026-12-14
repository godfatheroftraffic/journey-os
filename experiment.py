"""Message experiments — split-test variants and promote the winner (Customer.io A/B).

A journey step can run 2+ message variants. We assign each person a variant
deterministically (stable, no bias), record whether they converted (the outcome
event — purchase / renewal / reactivation), and promote the variant with the
best *shrunk* conversion rate. Small samples don't crown a lucky 1-for-1.

Back-end metric: conversion here is the event that drives **LTV / ARPU** (the
message that wins renews more). Front-end: the winning message raises the
**eCPM / EPC** of the journey by converting more of the traffic we already paid
for.

Pure, deterministic, digests-only — no raw PII, no network.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field

# Shrinkage toward a weak prior, same idea as cohort_ltv's empirical Bayes:
# a 1/1 variant must not beat an 8/10.
PRIOR_RATE = 0.10
SHRINK_K = 8.0


@dataclass(frozen=True)
class Variant:
    name: str
    message: str


@dataclass(frozen=True)
class Experiment:
    name: str
    metric_event: str          # the conversion event (purchase / renewal_succeeded / reactivated)
    variants: tuple[Variant, ...]

    def validate(self) -> None:
        if not self.variants:
            raise ValueError("experiment needs at least one variant")
        names = [v.name for v in self.variants]
        if len(set(names)) != len(names):
            raise ValueError("variant names must be unique")
        for v in self.variants:
            if not v.message.strip():
                raise ValueError("variant message must be non-empty")


@dataclass
class Results:
    sent: dict[str, int] = field(default_factory=dict)
    converted: dict[str, int] = field(default_factory=dict)

    def record(self, variant_name: str, converted: bool) -> None:
        self.sent[variant_name] = self.sent.get(variant_name, 0) + 1
        if converted:
            self.converted[variant_name] = self.converted.get(variant_name, 0) + 1


def allocate(experiment: Experiment, person_key: str) -> Variant:
    """Deterministic, stable assignment: same person → same variant every run."""
    h = int(hashlib.sha256(person_key.encode("utf-8")).hexdigest(), 16)
    return experiment.variants[h % len(experiment.variants)]


def _rate(converted: int, sent: int, prior: float = PRIOR_RATE, k: float = SHRINK_K) -> float:
    if sent <= 0:
        return prior
    return (converted + k * prior) / (sent + k)


def winner(experiment: Experiment, results: Results) -> Variant:
    """The variant with the best shrunk conversion rate."""
    experiment.validate()
    best = None
    best_rate = -1.0
    for v in experiment.variants:
        rate = _rate(results.converted.get(v.name, 0), results.sent.get(v.name, 0))
        if rate > best_rate:
            best, best_rate = v, rate
    assert best is not None
    return best


def rates(experiment: Experiment, results: Results) -> dict[str, float]:
    return {
        v.name: round(_rate(results.converted.get(v.name, 0), results.sent.get(v.name, 0)), 4)
        for v in experiment.variants
    }
