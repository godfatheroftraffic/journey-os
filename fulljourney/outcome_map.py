"""FullJourney -> canonical TargetIQ outcome vocabulary + outcome-graph edges.

FullJourney is the billing / lifecycle engine (activation, pre-rebill, rebill,
dunning, cancel, reorder, win-back). TargetIQ may only learn from the 18-event
canonical vocabulary frozen in

    targetiq/schemas/TargetIQ_outcome-event.schema.json

so this module is the *only* place where a FullJourney word is allowed to become
a TargetIQ word. Three mapping classes, declared per raw event:

* ``EMIT``        — 1:1 translation into a canonical event, shape-valid against
                    the frozen schema.
* ``DERIVED``     — canonical event computed from a FullJourney fact (a settled
                    charge is ``renewal_succeeded``; a subscription that is
                    still running with no charge yet is *not*).
* ``ENRICH_ONLY`` — no canonical event exists and none is invented. The fact is
                    kept as graph/attribute evidence only.

The drift guard reads the frozen schema's ``outcome`` enum at import time and
refuses to run if this module maps to a word TargetIQ does not know.
"""

from __future__ import annotations

import hashlib
import json
import uuid
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Tuple

SCHEMA_PATH = (
    Path(__file__).resolve().parents[2] / "targetiq" / "schemas" / "TargetIQ_outcome-event.schema.json"
)
GRAPH_SCHEMA_PATH = Path(__file__).resolve().parents[1] / "schemas" / "JourneyOS_outcome-graph.schema.json"

EMIT = "EMIT"
DERIVED = "DERIVED"
ENRICH_ONLY = "ENRICH_ONLY"

# raw FullJourney event type -> (canonical outcome or None, class, note)
MAPPING: Dict[str, Tuple[Optional[str], str, str]] = {
    "enrollment_activated": (
        "activation_completed",
        EMIT,
        "first fulfilment / onboarding step completed after a paid signup",
    ),
    "pre_rebill_notice_sent": (
        "renewal_due",
        DERIVED,
        "notice for cycle N means cycle N is now due; carries cycle_number",
    ),
    "charge_succeeded": (
        "renewal_succeeded",
        EMIT,
        "settled charge for cycle N; amount is the settled value",
    ),
    "charge_declined": (
        "renewal_failed",
        EMIT,
        "decline carries a normalized reason_code (card_declined, insufficient_funds, ...)",
    ),
    "dunning_retry_succeeded": (
        "dunning_recovered",
        EMIT,
        "a previously failed cycle settled inside the retry window",
    ),
    "dunning_retry_failed": (
        None,
        ENRICH_ONLY,
        "no canonical event for an intermediate failed retry — the cycle is already renewal_failed",
    ),
    "cancel_intent_started": (
        "cancel_requested",
        EMIT,
        "customer opened the cancel flow; not yet a cancellation",
    ),
    "cancel_flow_saved": (
        "cancel_saved",
        EMIT,
        "accepted a save offer inside the flow",
    ),
    "cancellation_confirmed": (
        "subscription_cancelled",
        EMIT,
        "terminal state for that subscription",
    ),
    "continuity_kept": (
        "renewal_succeeded",
        DERIVED,
        "cycle observed as kept; emit only when a settled charge backs it — a running subscription alone is not revenue",
    ),
    "reorder_placed": (
        "reorder",
        EMIT,
        "repeat purchase of the same offer outside the subscription cadence",
    ),
    "next_offer_accepted": (
        "next_offer_accepted",
        EMIT,
        "upsell / next-step offer accepted at or after checkout",
    ),
    "winback_reactivated": (
        "reactivated",
        EMIT,
        "previously cancelled customer restarted a subscription",
    ),
    "refund_issued": (
        None,
        ENRICH_ONLY,
        "refunds reduce value on the graph edge; no canonical refund event exists",
    ),
    "payment_method_updated": (
        None,
        ENRICH_ONLY,
        "reduces dunning risk, produces no outcome",
    ),
}

# reason codes the frozen schema allows on renewal_failed / cancel_requested
REASON_CODES = {
    "card_declined",
    "insufficient_funds",
    "expired_card",
    "do_not_honor",
    "processing_error",
    "customer_cancelled",
    "price",
    "timing",
    "side_effect_concern",
    "other",
}

VALUE_BEARING = {
    "renewal_succeeded",
    "renewal_failed",
    "renewal_due",
    "dunning_recovered",
    "purchase",
}


def canonical_vocabulary() -> List[str]:
    """The frozen TargetIQ outcome enum — read from the contract, never retyped."""
    doc = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    return list(doc["properties"]["outcome"]["enum"])


def assert_no_drift() -> None:
    vocab = set(canonical_vocabulary())
    mapped = {target for target, _cls, _note in MAPPING.values() if target}
    unknown = sorted(mapped - vocab)
    if unknown:
        raise SystemExit(
            "FullJourney mapping targets words outside the frozen TargetIQ vocabulary: "
            + ", ".join(unknown)
        )


assert_no_drift()


def subject_key(customer_ref: str) -> str:
    """Pseudonymous 64-hex key. The raw FullJourney customer ref never leaves this box."""
    if not customer_ref:
        raise ValueError("customer_ref required")
    return hashlib.sha256(customer_ref.encode("utf-8")).hexdigest()


def cohort_id(site_id: str, acquisition: Mapping[str, Any]) -> str:
    """Stable, anonymous id for an acquisition pattern (the thing TargetIQ learns)."""
    keys = ("env_id", "creative_id", "creative_family", "funnel_id", "offer_code", "locale")
    payload = "|".join(f"{k}={acquisition.get(k, '')}" for k in keys)
    return "cohort_" + hashlib.sha1(f"{site_id}|{payload}".encode()).hexdigest()[:12]


def outcome_id(site_id: str, customer_ref: str, raw_event_id: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"fulljourney:{site_id}:{customer_ref}:{raw_event_id}"))


def _attribution(acquisition: Mapping[str, Any]) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for key, limit in (
        ("conversion", 128),
        ("campaign", 128),
        ("banner", 128),
        ("publisher", 128),
        ("offer", 64),
        ("goal_id", 64),
    ):
        value = acquisition.get(key)
        if value:
            out[key] = str(value)[:limit]
    return out


def build_outcome_event(site_id: str, customer_ref: str, raw: Mapping[str, Any]) -> Optional[Dict[str, Any]]:
    """Translate one raw FullJourney event into a frozen-schema outcome document.

    Returns ``None`` for ENRICH_ONLY facts (they cannot become an event) and for
    DERIVED facts whose preconditions are not met (a kept cycle with no settled
    charge is not revenue).
    """
    raw_type = str(raw.get("type", ""))
    if raw_type not in MAPPING:
        raise KeyError(f"unmapped FullJourney event type: {raw_type!r}")

    canonical, klass, _note = MAPPING[raw_type]
    if canonical is None:
        return None
    if klass == DERIVED and raw_type == "continuity_kept" and not raw.get("settled"):
        return None

    doc: Dict[str, Any] = {
        "schema_version": "1.0",
        "outcome_id": outcome_id(site_id, customer_ref, str(raw.get("event_id", ""))),
        "site_id": site_id,
        "outcome": canonical,
        "subject_key": subject_key(customer_ref),
        "subject_type": "contact_hash",
        "occurred_at": raw["occurred_at"],
        "source": "fulljourney",
        "postback_eligible": False,  # DARK: nothing posts to an ad platform tonight
        # hashed, never the raw id: FullJourney event ids embed the customer ref
        "evidence_ref": "fulljourney:"
        + hashlib.sha1(str(raw.get("event_id", "")).encode()).hexdigest(),
    }

    amount = raw.get("amount_usd")
    if canonical in VALUE_BEARING or amount is not None:
        if amount is not None:
            doc["value"] = round(float(amount), 2)
            doc["currency"] = "USD"
    if canonical in VALUE_BEARING:
        doc.setdefault("value", 0.0)
        doc.setdefault("currency", "USD")
        doc["cycle_number"] = int(raw.get("cycle_number", 1))

    if raw.get("reason_code"):
        reason = str(raw["reason_code"])
        if reason not in REASON_CODES:
            raise ValueError(f"reason_code {reason!r} is not in the frozen enum")
        doc["reason_code"] = reason
    if raw.get("plan_code"):
        doc["plan_code"] = raw["plan_code"]
    if raw.get("order_ref"):
        doc["order_ref"] = raw["order_ref"]

    attribution = _attribution(raw.get("acquisition") or {})
    if attribution:
        doc["attribution"] = attribution
    return doc


def to_edges(
    site_id: str,
    acquisition: Mapping[str, Any],
    canonical: str,
    occurred_at: str,
    value_usd: Optional[float] = None,
) -> List[Dict[str, Any]]:
    """Cohort -> lifecycle -> economics edges, the shape the outcome graph stores.

    Individual customers are never nodes: only the acquisition *cohort* they came
    through. That keeps the graph aggregate and anonymous while preserving the
    only causal question TargetIQ asks — did this pattern of supply produce
    customers that stayed and paid again?
    """
    cid = cohort_id(site_id, acquisition)
    life = f"life:{canonical}:{cid}"
    econ = f"econ:contribution:{cid}"
    edges: List[Dict[str, Any]] = [
        {
            "from": cid,
            "to": life,
            "kind": "progressed_to",
            "site_id": site_id,
            "at": occurred_at,
        }
    ]
    if value_usd is not None:
        edges.append(
            {
                "from": life,
                "to": econ,
                "kind": "contributed",
                "site_id": site_id,
                "at": occurred_at,
                "value_usd": round(float(value_usd), 2),
            }
        )
    if canonical == "reactivated":
        edges.append(
            {
                "from": life,
                "to": f"life:subscription_cancelled:{cid}",
                "kind": "reactivated_from",
                "site_id": site_id,
                "at": occurred_at,
            }
        )
    return edges


def cohort_node(site_id: str, acquisition: Mapping[str, Any]) -> Dict[str, Any]:
    return {
        "id": cohort_id(site_id, acquisition),
        "type": "acquisition_cohort",
        "site_id": site_id,
        "attributes": {
            "env_id": acquisition.get("env_id"),
            "content_category": acquisition.get("content_category"),
            "placement": acquisition.get("placement"),
            "locale": acquisition.get("locale"),
            "device_type": acquisition.get("device_type"),
            "creative_family": acquisition.get("creative_family"),
            "funnel_id": acquisition.get("funnel_id"),
            "offer_code": acquisition.get("offer_code"),
        },
    }


def lifecycle_node(site_id: str, canonical: str, acquisition: Mapping[str, Any]) -> Dict[str, Any]:
    return {
        "id": f"life:{canonical}:{cohort_id(site_id, acquisition)}",
        "type": "lifecycle_state",
        "site_id": site_id,
        "attributes": {"outcome": canonical},
    }


def economic_node(site_id: str, acquisition: Mapping[str, Any]) -> Dict[str, Any]:
    return {
        "id": f"econ:contribution:{cohort_id(site_id, acquisition)}",
        "type": "economic_outcome",
        "site_id": site_id,
        "attributes": {"metric": "contribution_usd"},
    }
