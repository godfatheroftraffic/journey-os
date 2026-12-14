# Klaviyo → Journey OS — which pieces we add

**Purpose:** Klaviyo's 80/20 belongs in **Journey OS** (not FunnelIQ). This maps
each Klaviyo extract to what Journey OS already has, and names exactly what to
add.

**Context:** Journey OS = the follow-up brain (JOURNEY-OS-PLAN-2026-12-03.md):
signals in → one brain per brand → messages out (Unipile email/WhatsApp/IG/FB,
Leadlock AI voice/SMS) → personal welcome-back page, learn-loop, decision log,
**LTV per customer is the one number**. `journeyos/fulljourney/` already wires
FullJourney lifecycle facts → the 18-event canonical vocabulary
(`outcome_map.py`), an aggregate outcome graph (`graph.py`), and cohort LTV
(`cohort_ltv.py`) — 22 tests.

## The mapping

| Klaviyo piece | Journey OS already has | What we ADD |
|---|---|---|
| **Flow engine** (trigger → wait → branch → message) | Plan §2.2 "Triggers… each fires from a signal or a timer" — but **no runner exists yet** (fulljourney only maps outcomes) | `journeyos/flow_runner.py`: a journey = trigger(event) + steps(waits/branches) + message, evaluated against the outcome graph |
| **"Stop the flow when the order completes"** (converter filter) | — | Fold into `flow_runner`: before a send, check for a newer event (`dunning_recovered`, `renewal_succeeded`, `purchase`) and cancel the step |
| **Dedup (`unique_id`) + revenue `$value`** | `outcome_map.py` hashes + emits `postback_eligible` | Add idempotency: a repeated charge must not double-count in `cohort_ltv` (first event wins) |
| **Predictive CLV / churn** | `cohort_ltv.py` (geometric 12-month survival, cluster rollup) | Add a `churn_risk` label (`renewal_failed` without `dunning_recovered` in window) that feeds the winback journey trigger |
| **Benchmarks framing** | the learn-loop's "measure against the hypothesis" | Add a benchmark column to the voice-journey / phase report (you vs industry) |
| Segments / "know each person" | Plan §2.1 (persona, channel preference, objections, consent/DND) | Covered — no build |
| Native email/SMS | Unipile + Leadlock (Journey OS channels) | **Skip** — already owned |
| CDP / identity | Segment + Hightouch + LiveRamp passes | **Skip** — already scoped |

## Build order

1. `journeyos/flow_runner.py` — trigger/wait/branch + stop-on-conversion (the core).
2. `journeyos/fulljourney/cohort_ltv.py` — add `churn_risk`.
3. `journeyos/fulljourney/outcome_map.py` — idempotency guard (first event wins).
4. Benchmarks in the report.

## Done definition

A dunning journey (`renewal_failed` → wait 3d → winback message) is cancelled the
moment `dunning_recovered` lands; `churn_risk` computes deterministically; a
repeated charge does not double-count revenue; zero raw PII; receipts on the
ledger.

## The one line

**Journey OS is Klaviyo's "flows + segments + predictive CLV" — with the outcome
graph already built. The missing piece is the flow runner that reacts to the
18-event vocabulary and stops when the person converts.**
