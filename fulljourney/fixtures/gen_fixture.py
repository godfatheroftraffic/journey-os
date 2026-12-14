"""Deterministic FullJourney lifecycle fixture for the oN8 outcome-wiring proof.

Customers are simulated *per acquisition cohort* taken from the TargetIQ
contextual fixture, so the join back into the outcome model is real rather than
decorative: cohort -> customers -> lifecycle events -> realized LTV -> "which
contexts produced customers that stayed and paid again".

Planted retention effects (the truth the wiring must be able to express):

    weight_management 1.18 · parenting 1.10 · health_wellness 1.05
    lifestyle 1.00 · finance 0.95 · general_news 0.92 · entertainment 0.85
    es-US 1.12 · in_article 1.08 · creative testimonial 1.10 · listicle 0.90

Run (no network, no billing system touched):
    python3 journeyos/fulljourney/fixtures/gen_fixture.py
"""

from __future__ import annotations

import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
TARGETIQ_FIXTURE = REPO / "targetiq" / "contextual" / "fixtures" / "context_supply_events.json"
OUT = HERE / "fulljourney_lifecycle.json"

SEED = 1108
SITE = "restore"
MAX_CUSTOMERS_PER_ENV = 24
T0 = datetime(2026, 7, 1, 12, 0, tzinfo=timezone.utc)

RETENTION = {
    "content_category": {
        "weight_management": 1.18,
        "parenting": 1.10,
        "health_wellness": 1.05,
        "lifestyle": 1.00,
        "finance": 0.95,
        "general_news": 0.92,
        "entertainment": 0.85,
    },
    "locale": {"es-US": 1.12, "en-US": 1.00},
    "placement": {"in_article": 1.08, "search_retarget": 1.04, "feed": 1.00, "native_display": 0.94},
    "creative_family": {"testimonial": 1.10, "ugc_street": 1.05, "explainer": 1.0, "founder_story": 1.0, "price_framing": 0.98, "listicle": 0.90},
}

AOV = 99.0


def _mult(dims: dict) -> float:
    m = 1.0
    for dim, table in RETENTION.items():
        value = dims.get(dim)
        if value in table:
            m *= table[value]
    return m


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _customer(ref: str, env: dict, rng: random.Random, sequences: list) -> dict:
    """One customer's lifecycle: activation, rebills, dunning, cancel, win-back."""
    dims = {
        "content_category": env["context"]["content_category"],
        "locale": env["context"]["locale"],
        "placement": env["context"]["placement"],
        "creative_family": env["creative"]["creative_family"],
    }
    ret = _mult(dims)
    events = []
    seq = 0
    cursor = T0 + timedelta(days=rng.randint(0, 30), hours=rng.randint(0, 20))

    def add(kind: str, **kw) -> None:
        nonlocal seq
        seq += 1
        events.append({"type": kind, "event_id": f"{ref}-e{seq:02d}", "occurred_at": _iso(cursor), **kw})

    acquisition = {
        "env_id": env["env_id"],
        "publisher": env["env_id"].split("__")[0],
        "campaign": env["funnel"]["funnel_id"],
        "offer": env["funnel"]["offer_code"],
        "creative_family": dims["creative_family"],
        "conversion": env["env_id"],
    }
    base = {"acquisition": acquisition, "plan_code": "PROG-A"}

    add("enrollment_activated", amount_usd=AOV, cycle_number=1, **base)
    cursor += timedelta(days=rng.randint(2, 9))
    activated = True

    p_cycle2 = min(0.92, max(0.08, 0.58 * ret))
    charge = 2
    status = "active"
    dunning_used = False
    for cycle in (2, 3):
        if status != "active":
            break
        add("pre_rebill_notice_sent", cycle_number=cycle, **base)
        cursor += timedelta(days=rng.randint(1, 3))
        if cycle == 2:
            ok = rng.random() < p_cycle2
        else:
            ok = rng.random() < min(0.9, p_cycle2 + 0.12)
        if ok:
            add("continuity_kept", settled=True, amount_usd=AOV, cycle_number=cycle, **base)
            add("charge_succeeded", amount_usd=AOV, cycle_number=cycle, **base)
            charge = cycle
        else:
            reason = rng.choice(["card_declined", "insufficient_funds", "do_not_honor"])
            add("charge_declined", amount_usd=AOV, cycle_number=cycle, reason_code=reason, **base)
            cursor += timedelta(days=2)
            if rng.random() < 0.42:
                add("dunning_retry_failed", cycle_number=cycle, reason_code=reason, **base)
                cursor += timedelta(days=2)
                add("dunning_retry_succeeded", amount_usd=AOV, cycle_number=cycle, **base)
                status = "active"
                charge = cycle
            else:
                status = "delinquent"
        cursor += timedelta(days=rng.randint(20, 34))

    if status == "active" and rng.random() < 0.10:
        # subscription still running, cycle not charged yet: DERIVED, must NOT emit
        cursor += timedelta(days=rng.randint(1, 5))
        add("continuity_kept", settled=False, cycle_number=charge + 1, **base)

    if status == "active" and rng.random() < 0.16:
        cursor += timedelta(days=rng.randint(2, 12))
        add("cancel_intent_started", reason_code=rng.choice(["price", "timing", "customer_cancelled"]), **base)
        if rng.random() < 0.41:
            add("cancel_flow_saved", **base)
            add("next_offer_accepted", amount_usd=39.0, **base)
        else:
            add("cancellation_confirmed", **base)
            status = "cancelled"
            if rng.random() < 0.11:
                cursor += timedelta(days=rng.randint(20, 55))
                add("winback_reactivated", amount_usd=AOV, cycle_number=charge + 1, **base)
                add("charge_succeeded", amount_usd=AOV, cycle_number=charge + 1, **base)
                status = "active"
                charge += 1

    if status == "delinquent" and rng.random() < 0.22:
        cursor += timedelta(days=rng.randint(5, 25))
        add("cancellation_confirmed", reason_code="customer_cancelled", **base)
        status = "cancelled"

    if rng.random() < 0.09:
        cursor += timedelta(days=rng.randint(3, 20))
        add("reorder_placed", amount_usd=AOV, cycle_number=charge, **base)

    if rng.random() < 0.07:
        cursor += timedelta(days=rng.randint(1, 15))
        add("refund_issued", amount_usd=AOV, **base)
    if rng.random() < 0.13:
        cursor += timedelta(days=rng.randint(1, 10))
        add("payment_method_updated", **base)

    sequences.append(status)
    return {
        "customer_ref": ref,
        "site_id": SITE,
        "env_id": env["env_id"],
        "acquisition": {
            **acquisition,
            "content_category": dims["content_category"],
            "placement": dims["placement"],
            "locale": dims["locale"],
            "device_type": env["context"]["device_type"],
            "funnel_id": env["funnel"]["funnel_id"],
            "offer_code": env["funnel"]["offer_code"],
            "creative_id": env["creative"].get("creative_id", env["env_id"]),
        },
        "final_status": status,
        "events": events,
    }


def main() -> None:
    data = json.loads(TARGETIQ_FIXTURE.read_text(encoding="utf-8"))
    envs = [r for r in data["rows"] if r["site_id"] == SITE]
    rng = random.Random(SEED)
    customers, sequences = [], []
    for env in envs:
        bought = int(env["counts"]["purchases"])
        n = max(1, min(MAX_CUSTOMERS_PER_ENV, bought))
        for i in range(n):
            ref = f"fj_{env['env_id'][:18]}_{i:03d}"
            customers.append(_customer(ref, env, rng, sequences))

    doc = {
        "fixture_version": "1.0",
        "generated_by": "journeyos/fulljourney/fixtures/gen_fixture.py",
        "seed": SEED,
        "site_id": SITE,
        "source_cohort_source": "targetiq/contextual/fixtures/context_supply_events.json",
        "planted_retention_effects": RETENTION,
        "note": (
            "Simulated lifecycle fixture. No billing system, no customer data, no network. "
            "Customers are synthetic; customer_ref is a local pseudonym and is hashed before "
            "any event leaves this module."
        ),
        "customers": customers,
    }
    OUT.write_text(json.dumps(doc, separators=(",", ":")), encoding="utf-8")
    events = sum(len(c["events"]) for c in customers)
    status = {}
    for s in sequences:
        status[s] = status.get(s, 0) + 1
    print(f"wrote {OUT} customers={len(customers)} events={events} status={status}")


if __name__ == "__main__":
    main()
