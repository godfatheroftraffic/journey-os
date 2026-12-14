"""oN8 run: FullJourney lifecycles -> canonical events -> outcome graph -> LTV feed.

    python3 journeyos/fulljourney/run.py            # run + write proofs
    python3 journeyos/fulljourney/run.py --print    # human summary

Writes (all local, no network, nothing posted to any ad platform):

    proofs/oN8-outcome-events.jsonl        canonical TargetIQ events (schema-shaped)
    proofs/oN8-outcome-graph.json          aggregate cohort -> lifecycle -> economics graph
    proofs/oN8-fulljourney-cohort-ltv.json per-cohort LTV + the env_id feed for TargetIQ
    proofs/oN8-fulljourney-summary.json    tallies, mapping table, samples, digest
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import cohort_ltv  # noqa: E402
import outcome_map  # noqa: E402
from graph import build_graph, validate_graph  # noqa: E402

FIXTURE = HERE / "fixtures" / "fulljourney_lifecycle.json"
PROOFS = HERE / "proofs"


def run() -> Dict[str, Any]:
    doc = json.loads(FIXTURE.read_text(encoding="utf-8"))
    site_id = doc["site_id"]
    customers = doc["customers"]

    emitted: List[Dict[str, Any]] = []
    with_acq: List[Dict[str, Any]] = []
    acquisitions: Dict[str, Dict[str, Any]] = {}
    skipped_enrich: Counter = Counter()
    skipped_derived: Counter = Counter()
    raw_counts: Counter = Counter()
    unmapped: Counter = Counter()

    for customer in customers:
        acq = customer["acquisition"]
        acquisitions[outcome_map.cohort_id(site_id, acq)] = acq
        for raw in customer["events"]:
            raw_counts[raw["type"]] += 1
            if raw["type"] not in outcome_map.MAPPING:
                unmapped[raw["type"]] += 1
                continue
            canonical, klass, _note = outcome_map.MAPPING[raw["type"]]
            event = outcome_map.build_outcome_event(site_id, customer["customer_ref"], raw)
            if event is None:
                if klass == outcome_map.ENRICH_ONLY:
                    skipped_enrich[raw["type"]] += 1
                else:
                    skipped_derived[raw["type"]] += 1
                continue
            emitted.append(event)
            with_acq.append({**event, "_acquisition": acq})

    graph = build_graph(site_id, acquisitions.values(), with_acq)
    graph_report = validate_graph(graph)

    cohorts = cohort_ltv.build_cohorts(customers)
    feed = cohort_ltv.targetiq_feed(cohorts)

    PROOFS.mkdir(parents=True, exist_ok=True)
    events_path = PROOFS / "oN8-outcome-events.jsonl"
    payload = "\n".join(json.dumps(e, sort_keys=True) for e in emitted) + "\n"
    events_path.write_text(payload, encoding="utf-8")
    digest = hashlib.sha256(payload.encode()).hexdigest()

    (PROOFS / "oN8-outcome-graph.json").write_text(json.dumps(graph, indent=1), encoding="utf-8")
    (PROOFS / "oN8-fulljourney-cohort-ltv.json").write_text(
        json.dumps({**cohorts, "targetiq_feed": feed}, indent=1), encoding="utf-8"
    )

    summary = {
        "proof_id": "oN8-fulljourney-outcome-wiring-v1",
        "site_id": site_id,
        "fixture": str(FIXTURE.relative_to(HERE.parents[1])),
        "mode": "DARK",
        "mode_note": "no destination enabled, no postback posted, no billing system called",
        "canonical_vocabulary": outcome_map.canonical_vocabulary(),
        "mapping": {
            raw: {"canonical": target, "class": klass, "note": note}
            for raw, (target, klass, note) in outcome_map.MAPPING.items()
        },
        "counts": {
            "customers": len(customers),
            "raw_events": sum(raw_counts.values()),
            "raw_event_types": dict(sorted(raw_counts.items())),
            "canonical_events_emitted": len(emitted),
            "canonical_events_by_outcome": dict(sorted(Counter(e["outcome"] for e in emitted).items())),
            "skipped_enrich_only": dict(sorted(skipped_enrich.items())),
            "skipped_derived_precondition_unmet": dict(sorted(skipped_derived.items())),
            "unmapped": dict(sorted(unmapped.items())),
        },
        "graph": graph_report,
        "cohort_ltv": {
            "totals": cohorts["totals"],
            "site_priors": cohorts["site_priors"],
            "feed_rows": len(feed["rows"]),
            "quality_labels": dict(
                sorted(Counter(c["quality_label"] for c in cohorts["cohorts"]).items())
            ),
        },
        "events_digest_sha256": digest,
        "events_file": str(events_path.relative_to(HERE.parents[1])),
        "samples": emitted[:2] + emitted[-1:],
        "policy": {
            "subject_key": "sha256 of the FullJourney customer ref — 64-hex, no raw identifiers",
            "postback_eligible": "false on every event (DARK)",
            "graph_granularity": "acquisition cohort, never a person",
            "raw_pii_present": False,
        },
    }
    (PROOFS / "oN8-fulljourney-summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    return summary


def main(argv: List[str]) -> int:
    summary = run()
    c = summary["counts"]
    print(f"customers={c['customers']} raw_events={c['raw_events']} canonical={c['canonical_events_emitted']}")
    print("by outcome:", c["canonical_events_by_outcome"])
    print("skipped enrich-only:", c["skipped_enrich_only"])
    print("skipped derived (precondition unmet):", c["skipped_derived_precondition_unmet"])
    print("graph:", summary["graph"])
    print("ltv totals:", summary["cohort_ltv"]["totals"])
    print("quality labels:", summary["cohort_ltv"]["quality_labels"])
    print("events digest:", summary["events_digest_sha256"][:16])
    if "--print" in argv:
        top = sorted(
            json.loads((PROOFS / "oN8-fulljourney-cohort-ltv.json").read_text())["cohorts"],
            key=lambda x: x["projected_ltv_12mo_usd"],
            reverse=True,
        )[:5]
        print("\ntop cohorts by projected 12-month LTV:")
        for row in top:
            a = row["acquisition"]
            print(
                f"  ${row['projected_ltv_12mo_usd']:>7.2f}  {row['customers']:>3}c  "
                f"c2={row['cycle2']['rate']:.2f}  save={row['save_rate']}  "
                f"{a['content_category']}/{a['placement']}/{a['locale']}  [{row['quality_label']}]"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
