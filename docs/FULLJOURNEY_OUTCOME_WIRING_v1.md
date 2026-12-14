# FullJourney Outcome Wiring — v1 (oN8, 2026-11-08)

Status: built, tested, validated against the frozen TargetIQ contract, **DARK**.
No destination enabled, no postback posted, no billing system called.

Code: `journeyos/fulljourney/` · Schema: `journeyos/schemas/` · Proofs:
`journeyos/fulljourney/proofs/` · Buy side:
`targetiq/docs/TARGETIQ_CONTEXTUAL_DISCOVERY_v1.md`

---

## 1. Why this exists

TargetIQ can only optimise what it can see. It sees a purchase and the money in
front of it; FullJourney sees what happens *after* — cycle 2, cycle 3, dunning,
saves, cancels, reorders, win-backs. A context that buys cheap customers who
churn in month two looks like a winner to the buy side and is a loser to the
business.

So FullJourney publishes outcomes in the **same canonical vocabulary** TargetIQ
already consumes, and a cohort LTV feed that re-ranks context by what a customer
is actually worth.

```
FullJourney raw lifecycle facts
      -> canonical outcome events   (frozen TargetIQ vocabulary, validated)
      -> outcome graph              (cohort -> lifecycle -> economics)
      -> cohort LTV judge           (realised + projected 12-month value)
      -> TargetIQ feed (join key: env_id)
```

---

## 2. Canonical mapping (`outcome_map.py`)

Three classes of raw fact, deliberately separated:

| FullJourney raw event | Canonical | Class | Why |
|---|---|---|---|
| `enrollment_activated` | `activation_completed` | EMIT | onboarding completed after a paid signup |
| `pre_rebill_notice_sent` | `renewal_due` | DERIVED | a notice for cycle N means N is now due; carries `cycle_number` |
| `charge_succeeded` | `renewal_succeeded` | EMIT | settled charge for cycle N; `value` = settled amount |
| `charge_declined` | `renewal_failed` | EMIT | carries a normalised `reason_code` |
| `dunning_retry_succeeded` | `dunning_recovered` | EMIT | a previously failed cycle settled inside the retry window |
| `dunning_retry_failed` | — | ENRICH_ONLY | no canonical event for an intermediate retry; the cycle is already `renewal_failed` |
| `cancel_intent_started` | `cancel_requested` | EMIT | opened the flow, not yet a cancellation |
| `cancel_flow_saved` | `cancel_saved` | EMIT | accepted a save |
| `cancellation_confirmed` | `subscription_cancelled` | EMIT | terminal for that subscription |
| `continuity_kept` | `renewal_succeeded` | DERIVED | **only** when a settled charge backs it (see §3) |
| `reorder_placed` | `reorder` | EMIT | repeat purchase |
| `next_offer_accepted` | `next_offer_accepted` | EMIT | upsell accepted (no charge attached) |
| `winback_reactivated` | `reactivated` | EMIT | returned after cancel |
| `refund_issued` | — | ENRICH_ONLY | money back is not a funnel step; it adjusts economics |
| `payment_method_updated` | — | ENRICH_ONLY | attribute on the subject, not an outcome |

`MAPPING` is one table; `build_outcome_event()` is the only way an event is
created. Anything unmapped raises instead of guessing.

### Vocabulary drift guard

`assert_no_drift()` reads the **frozen** enum straight out of
`targetiq/schemas/TargetIQ_outcome-event.schema.json` and refuses to start if a
mapped target is not in it. The test suite falsifies the mapping on purpose and
proves the guard fires — a guard that cannot fail is decoration.

---

## 3. Two rules that stop fake revenue

**A kept cycle is not a payment.** `continuity_kept` is a subscription observed
still running. Emitting `renewal_succeeded` for it would book revenue that may
never settle. It is emitted only when a settled charge exists; otherwise the
event is counted under `skipped_derived_precondition_unmet`. In the fixture that
is 36 kept cycles held back — 36 payments that would otherwise have been
invented.

**An intermediate failed retry is not a second failure.** The cycle already has
a `renewal_failed`; adding one per retry would triple-count failure and make
dunning look catastrophic.

---

## 4. Event documents

Each canonical event is a TargetIQ outcome document:

| Field | Rule |
|---|---|
| `outcome_id` | `uuid5(NAMESPACE_URL, site:customer_ref:event_id)` — deterministic, no personal data |
| `subject_key` | **sha256 of the FullJourney customer ref**, never the ref itself |
| `subject_type` | `contact_hash` |
| `evidence_ref` | `fulljourney:<sha1(event_id)>` — hashed, because FullJourney event ids embed the customer ref |
| `outcome` | must be in the frozen vocabulary |
| `occurred_at` | ISO-8601 UTC from the source fact |
| `value` / `currency` | required for money-moving outcomes (`renewal_succeeded`, `renewal_failed`, `dunning_recovered`, `purchase`, …) |
| `cycle_number` | required for renewal-class outcomes, 1 = first charge |
| `reason_code` | validated against the schema enum; unknown codes are refused |
| `postback_eligible` | **false** tonight — this is proof, not outbound |
| `attribution` | conversion / campaign / publisher / offer from the acquisition record; no PII |

Fixture run: 2,773 raw facts → **2,577 canonical events**; 160 facts routed to
enrich-only; 36 derived held back; 0 unmapped.

```
activation_completed 393 · renewal_due 704 · renewal_succeeded 1017
renewal_failed 198 · dunning_recovered 76 · cancel_requested 50 · cancel_saved 18
subscription_cancelled 57 · reorder 41 · next_offer_accepted 18 · reactivated 5
```

Digest of the emitted stream: `ee5a2a23a0be624c65c7a55ede0289ca0c0689fb9b2e7bfc71787701e5b6f13c`
(written into the summary so the exact stream can be proven later).

---

## 5. Outcome graph (`graph.py`, `journeyos/schemas/JourneyOS_outcome-graph.schema.json`)

Contract file: `journeyos/schemas/JourneyOS_outcome-graph.schema.json` (draft-07).

* Nodes: `acquisition_cohort` → `lifecycle_state` → `economic_outcome`.
  **A customer is never a node.** Cohorts are the unit, so the graph can be
  shared and reasoned over without carrying anybody's journey.
* Edges: `progressed_to` (cohort reached a lifecycle state), `contributed`
  (lifecycle state produced revenue), `reactivated_from` (win-back, the one
  allowed cycle).
* Invariants enforced by `validate_graph()`: unique node ids, every edge
  references an existing node, single `site_id` per graph, no person-level
  attributes (`email`, `phone`, `name`, `address`, `dob`, …), and the graph must
  be acyclic **except** for `reactivated_from` edges.

Fixture run: 261 nodes, 373 edges (`progressed_to` 209, `contributed` 159,
`reactivated_from` 5), acyclic projection `ok`, `person_level_attributes: 0`.

---

## 6. Cohort LTV judge (`cohort_ltv.py`)

Per cohort (acquisition = env × creative × funnel × offer × locale):

* activation rate, settled charges, revenue realised, AOV, realised LTV/customer;
* cycle-2 and cycle-3 success rates — **empirical-Bayes shrunk** toward the site
  prior with k = 8 attempts, so a 1-of-2 cohort is not treated as a 50% renewal
  rate;
* dunning recovery, cancel rate, save rate, reactivation rate, reorder rate;
* `retention_3_charges_rate`, `mean_settled_cycles`;
* **expected cycles in 12 months**: geometric survival with cycle-2 rate, then
  cycle-3 rate decaying 0.01/cycle, floored at 0.15 and capped at the plan
  horizon (12);
* **projected LTV 12-month** = AOV × expected cycles × (1 − refund share);
* `evidence_grade`: `measured` at ≥20 cycle-2 attempts, else `thin`;
* `quality_label`: premium / solid / marginal / churn_prone by projection
  quartile — **`unranked`** when the cohort is thin or has fewer than 3
  customers. A label is a ranking claim; 16 of 26 environment-level cohorts in
  the fixture do not qualify and say so rather than being dressed up.

### Cluster rollup — the same doctrine as the buy side

A single long-tail environment cannot carry a retention verdict any more than it
can carry a spend verdict. Cohorts are therefore also pooled by content category
(`cluster_cohorts`, key `ctx_<category>`), which is the unit TargetIQ reports
spend on:

| Cluster | Customers | Cycle-2 (attempts) | Projected LTV | Cancel | Save | Label |
|---|---|---|---|---|---|---|
| `ctx_weight_management` | 147 | 0.769 (147) | **$512.83** | 18 | 0.44 | **premium** |
| `ctx_parenting` | 40 | 0.631 (40) | $414.29 | 4 | 0.25 | solid |
| `ctx_health_wellness` | 76 | 0.622 (76) | $356.37 | 13 | 0.38 | solid |
| `ctx_lifestyle` | 40 | 0.631 (40) | $293.18 | 4 | 0.50 | marginal |
| `ctx_finance` | 20 | 0.653 (20) | $256.94 | 1 | 0.00 | churn_prone |
| `ctx_general_news` | 53 | 0.545 (53) | $242.83 | 8 | 0.25 | churn_prone |
| `ctx_entertainment` | 17 | 0.491 (17) | $193.08 | 2 | 0.00 | unranked (thin) |

Six of seven clusters reach `measured`. `weight_management` retains at 76.9% on
cycle 2 and is worth 2.1× `general_news` — that is the planted truth recovered
from lifecycle facts alone, with no buy-side data in the calculation.

Fixture totals: 393 customers, 26 cohorts, $51,678 realised, mean projected
12-month LTV **$360.72** (3.6× AOV), site priors cycle-2 0.659 / cycle-3 0.794.

---

## 7. The feed contract

`proofs/oN8-fulljourney-cohort-ltv.json` → `targetiq_feed`:

```json
{"feed_version": "1.0", "join_key": "env_id",
 "usage": "re-rank context; never overwrite purchase truth",
 "rows": [{"env_id": "...", "projected_ltv_12mo_usd": 0.0,
           "realized_ltv_per_customer_usd": 0.0, "cycle2_rate": 0.0,
           "evidence_grade": "measured|thin", ...}]}
```

Consumed by `targetiq/contextual/journeyos_link.py`:

```
ltv_contribution = observed contribution
                 + purchases × (projected LTV − realised LTV) × 0.70
```

0.70 is the future-margin factor (≈30% goes to COGS + refunds). The uplift is
purchase-weighted, so an environment that bought 4 customers cannot move a plan
on a projection, and **purchase counts are never rewritten** — a test asserts
counts and `env_id`s are byte-identical before and after the join.

Result on the restore panel: 26/26 environments matched; hidden gems surface
(`search_retarget` 7 → 4, LTV $491; `finance_help` 26 → 23), value destroyers
drop (`healthline_like` 3 → 6), and the retention-sensitive context levels are
`weight_management +$15.10/1k`, `testimonial +$13.41`, `in_article +$10.18`,
`mobile +$7.04` against `desktop −$8.69`, `native_display −$0.98`.

Note the honesty of the numbers: the LTV model's CV R² (0.53) is **lower** than
the front-end model's (0.61). Projections are noisier than purchases — that is
why LTV re-ranks, never replaces, and why thin cohorts carry no ranking claim.

---

## 8. Validation

`tools/validate_outcome_stream.mjs` runs every emitted event through the frozen
TargetIQ validator (`targetiq/schemas/validate.mjs`) — shape **and** policy:

```
PASS  2577 events | ACCEPT=2577 DROP=0 REJECT=0
```

**A real bug was found and fixed upstream in the validator.** `P2_raw_phone`
ran `PHONE_RE` over every string, and a 32–64 char hex digest frequently
contains a 10-digit run — so hashed ids were being dropped as phone numbers.
First FullJourney pass: 117 of 2,577 events dropped, all pure false positives
(`$.evidence_ref`, `$.subject_key`). Fix, in `targetiq/schemas/validate.mjs`:

```js
const looksHashed = /^[A-Za-z0-9_:.-]*[a-f0-9]{32,64}$/i.test(_value);
if (!uuidRe.test(_value) && !looksHashed && PHONE_RE.test(_value)) { ... }
```

This cannot weaken phone detection: a raw phone has no 32+ hex-char tail. The
schema suite still passes 30/30 fixtures (6 valid, 11 poison, 13 invalid) and
its own `node --test` suite stays at 0 failures. Without the fix, every
FullJourney outcome would have needed a workaround that weakened the contract;
the contract was wrong, so the contract was fixed.

---

## 9. Runbook

```sh
python3 journeyos/fulljourney/fixtures/gen_fixture.py      # deterministic lifecycle fixture
python3 journeyos/fulljourney/run.py                       # events + graph + LTV + proofs
node journeyos/fulljourney/tools/validate_outcome_stream.mjs \
     --json journeyos/fulljourney/proofs/oN8-outcome-validation.json
python3 -m unittest discover -s journeyos/fulljourney/tests -v
```

| Proof | Contents |
|---|---|
| `proofs/oN8-outcome-events.jsonl` | 2,577 canonical event documents |
| `proofs/oN8-outcome-graph.json` | 261 nodes / 373 edges |
| `proofs/oN8-fulljourney-cohort-ltv.json` | cohorts, cluster rollup, TargetIQ feed |
| `proofs/oN8-outcome-validation.json` | per-event verdicts from the frozen validator |
| `proofs/oN8-fulljourney-summary.json` | counts, mapping table, graph report, digest, samples |
| `proofs/oN8-fulljourney-run.txt` | human summary of the run |

22 tests pass, including: drift guard falsification, subject hashing, enrich-only
suppression, kept-cycle-without-charge suppression, reason-code refusal,
tenant-scoped cohort ids, graph invariants (foreign site, person attribute,
cycle, allowed reactivation loop), cluster rollup reconciliation, shrinkage,
label honesty, feed keyed by `env_id`, and an end-to-end run asserting every
emitted outcome is in the frozen vocabulary and none is postback-eligible.

---

## 10. Limits — what is simulated and what is not

| Piece | Status |
|---|---|
| Mapping + canonical events | `VERIFIED` against the frozen contract (2,577/2,577 ACCEPT, 0 drops) |
| Outcome graph | `VERIFIED` invariants on fixture data |
| Cohort LTV maths | `VERIFIED` on simulated lifecycles; recovers the planted retention effect |
| Live FullJourney / billing feed | `BLOCKED_BY_CREDENTIAL` — needs the FullJourney API credential (Carlos, Human 1%) |
| Real Stripe charge events | `NOT_SUPPORTED` tonight — no key use, no charge API |
| Postback to any destination | deliberately `false`; enabling it is a separate, human-approved step |

Simulation honesty: the fixture plants retention effects (`weight_management`
1.18×, `es-US` 1.12×, `in_article` 1.08×, testimonial 1.10× vs listicle 0.90×)
so that the judge can be tested against known truth. Recovering them proves the
maths, **not** that a real account behaves that way.

Before this drives money: (1) real FullJourney export for 90 days, (2) confirm
`continuity_kept` settled-charge semantics against live billing, (3) replace the
fixed 0.70 future-margin factor with the account's actual COGS/refund mix, (4)
decide whether postbacks are ever enabled and to which destination.
