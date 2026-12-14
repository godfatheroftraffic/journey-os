"""Message-experiment tests — proof, not vibes.

Run:  PYTHONPATH=/root/amplifai-vault python3 -m pytest journeyos/tests/test_experiment.py -q
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from journeyos import experiment as ex


def _exp():
    return ex.Experiment(
        name="dunning_copy",
        metric_event="dunning_recovered",
        variants=(ex.Variant("a", "Update your card"), ex.Variant("b", "Your card needs a refresh")),
    )


def test_allocate_is_deterministic_and_stable():
    e = _exp()
    assert ex.allocate(e, "person-1").name == ex.allocate(e, "person-1").name


def test_winner_picks_higher_conversion():
    e = _exp()
    r = ex.Results()
    for _ in range(20):
        r.record("a", True)
    for _ in range(20):
        r.record("b", False)
    assert ex.winner(e, r).name == "a"


def test_shrinkage_blocks_lucky_small_sample():
    e = _exp()
    r = ex.Results()
    r.record("a", True)          # 1/1 — naive 100%
    for _ in range(10):
        r.record("b", _ % 10 < 8)  # 8/10 — naive 80%
    # Naive would crown "a" (100% > 80%); shrinkage must crown "b" (larger sample).
    assert ex.winner(e, r).name == "b"


def test_duplicate_variant_names_refused():
    e = ex.Experiment("x", "purchase",
                      (ex.Variant("a", "m1"), ex.Variant("a", "m2")))
    with pytest.raises(ValueError):
        e.validate()


def test_rates_are_probabilities():
    e = _exp()
    r = ex.Results()
    r.record("a", True)
    r.record("a", False)
    rates = ex.rates(e, r)
    assert 0.0 < rates["a"] < 1.0
