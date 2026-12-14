# Message Experiments — Lego Box Cover (the A/B brain)

> Front = for a five-year-old. Back = for the next AI.

---

# FRONT — for the human

## WHAT it is

The **taste-test machine**. When we're not sure which message works best, we show
two versions to different people, watch which one *actually makes them buy or
renew*, and then send the winner to everyone — forever after.

```
two messages → split the people → count who converted → keep the winner
```

## WHY we built it

Because guessing which words sell is expensive. This machine stops the guessing:
it *measures* which message makes money, then only sends that one. More renewals
= more lifetime value. Same traffic, more of it converts = more money per click.

## HOW it works (plain words)

- **Split**: each person always gets the same version (fair, no favorites).
- **Count**: did they do the thing that matters — buy, renew, come back? (Not
  "did they open the email" — that's vanity.)
- **Crown the winner**: the version that converts more wins. But a lucky 1-for-1
  does NOT beat a proven 8-out-of-10 — we don't trust tiny samples.

---

# BACK — for the AI

## What it is

`journeyos/experiment.py` — pure, deterministic A/B for journey messages.

- `Variant(name, message)` · `Experiment(name, metric_event, variants)`
- `allocate(experiment, person_key)` — stable hash assignment (same person → same variant).
- `Results.record(variant, converted)` — count sends + conversions.
- `winner(experiment, results)` — best **shrunk** conversion rate
  `(converted + k·prior)/(sent + k)`, prior 0.10, k 8 (same idea as `cohort_ltv`).
- `rates(...)` — shrunk rates for reporting.

## The two metrics it feeds

- **LTV / ARPU** (back end): winner renews more.
- **eCPM / EPC** (front end): winner converts more of the traffic we already buy.

## Run / test

```
PYTHONPATH=/root/amplifai-vault python3 -m pytest journeyos/tests/test_experiment.py -q   # 5 tests
```

## Guardrails

Digests only · deterministic · no raw PII · never sends (it only decides).
