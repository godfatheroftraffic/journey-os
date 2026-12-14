# journeyos/fulljourney — outcome wiring v1 (oN8)

Turn FullJourney lifecycle facts into TargetIQ's canonical outcome vocabulary,
an aggregate outcome graph, and a cohort LTV feed that re-ranks context by what
a customer is worth after checkout.

    python3 journeyos/fulljourney/fixtures/gen_fixture.py
    python3 journeyos/fulljourney/run.py
    node journeyos/fulljourney/tools/validate_outcome_stream.mjs \
         --json journeyos/fulljourney/proofs/oN8-outcome-validation.json
    python3 -m unittest discover -s journeyos/fulljourney/tests -v     # 22 tests

| Module | Job |
|---|---|
| `outcome_map.py` | raw → canonical mapping (EMIT / DERIVED / ENRICH_ONLY), hashing, drift guard |
| `graph.py` | cohort → lifecycle → economics graph + invariants (no person nodes) |
| `cohort_ltv.py` | shrunk cycle rates, geometric 12-month survival, cluster rollup, feed |
| `run.py` | fixture → events → graph → LTV → proofs |
| `tools/validate_outcome_stream.mjs` | every event through the frozen TargetIQ validator |

Schema: `journeyos/schemas/JourneyOS_outcome-graph.schema.json`.
Full write-up: `journeyos/docs/FULLJOURNEY_OUTCOME_WIRING_v1.md`.

DARK: no destination, no postback, no billing call. `postback_eligible` is false
on every emitted event.
