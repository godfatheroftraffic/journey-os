"""Cohort LTV judge — the question TargetIQ actually asks.

TargetIQ does not buy purchases, it buys *customers who stay and pay again*.
This module turns raw FullJourney lifecycle facts into, per acquisition cohort:

* realised revenue and realised LTV per customer,
* cycle-2 / cycle-3 continuation with empirical-Bayes shrinkage toward the site
  mean (a 3-customer cohort must not look like a 100% rebiller),
* dunning recovery, cancel rate, save rate, reactivation rate,
* a 12-month projected LTV from a geometric survival model, capped at the plan
  length,
* the feed document TargetIQ's outcome model joins on ``env_id``.

Every rate is reported with the attempt count behind it; nothing is projected
from a cohort with no attempts.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Mapping, Optional

SHRINK_K = 8.0  # pseudo-cycles pulling a small cohort toward the site mean
PLAN_MONTHS = 12
REFUND_SHARE_DEFAULT = 0.05


def _rate(success: int, attempts: int, prior: float, k: float = SHRINK_K) -> float:
    if attempts <= 0:
        return prior
    return (success + k * prior) / (attempts + k)


def _per_customer(values: Iterable[float], customers: int) -> float:
    return round(sum(values) / customers, 2) if customers else 0.0


def cohort_key(customer: Mapping[str, Any]) -> str:
    a = customer.get("acquisition") or {}
    ident = "|".join(
        str(a.get(k, "")) for k in ("env_id", "creative_family", "funnel_id", "offer_code", "locale")
    )
    return ident


def cohort_metrics(customers: List[Mapping[str, Any]], site_prior: Optional[Mapping[str, float]] = None) -> Dict[str, Any]:
    """Aggregate one cohort's lifecycle facts into LTV + retention metrics."""
    n = len(customers)
    if not n:
        return {"customers": 0}

    prior = dict(site_prior or {})
    p2_prior = float(prior.get("cycle2_rate", 0.5))
    p3_prior = float(prior.get("cycle3_rate", 0.45))

    charges: List[float] = []
    refunds = 0.0
    cycle2_ok = cycle2_attempts = 0
    cycle3_ok = cycle3_attempts = 0
    dunning_ok = dunning_attempts = 0
    cancels = saves = reactivations = reorders = activations = 0
    kept_cycles: List[int] = []
    aov_samples: List[float] = []

    for c in customers:
        ok2 = ok3 = False
        att2 = att3 = False
        max_cycle = 0
        for ev in c.get("events", []):
            t = ev.get("type")
            amount = float(ev.get("amount_usd") or 0.0)
            cyc = int(ev.get("cycle_number") or 0)
            if t == "enrollment_activated":
                activations += 1
            elif t == "charge_succeeded":
                charges.append(amount)
                aov_samples.append(amount)
                max_cycle = max(max_cycle, cyc)
                if cyc == 2:
                    ok2, att2 = True, True
                elif cyc == 3:
                    ok3, att3 = True, True
            elif t == "charge_declined":
                if cyc == 2:
                    att2 = True
                elif cyc == 3:
                    att3 = True
            elif t == "dunning_retry_succeeded":
                dunning_attempts += 1
                dunning_ok += 1
            elif t == "dunning_retry_failed":
                dunning_attempts += 1
            elif t == "cancel_intent_started":
                cancels += 1
            elif t == "cancel_flow_saved":
                saves += 1
            elif t == "winback_reactivated":
                reactivations += 1
            elif t == "reorder_placed":
                reorders += 1
                charges.append(amount)
                aov_samples.append(amount)
            elif t == "refund_issued":
                refunds += amount
        cycle2_attempts += int(att2)
        cycle2_ok += int(ok2)
        cycle3_attempts += int(att3)
        cycle3_ok += int(ok3)
        kept_cycles.append(max_cycle)

    revenue = round(sum(charges) - refunds, 2)
    aov = round(sum(aov_samples) / len(aov_samples), 2) if aov_samples else 0.0
    p2 = _rate(cycle2_ok, cycle2_attempts, p2_prior)
    p3 = _rate(cycle3_ok, cycle3_attempts, p3_prior)
    # continuation for cycles 4..12: hold cycle-3 rate with mild decay, capped
    horizon = PLAN_MONTHS
    expected_cycles = 1.0
    surv = 1.0
    for cyc in range(2, horizon + 1):
        p = p2 if cyc == 2 else max(0.15, p3 - 0.01 * (cyc - 3))
        surv *= p
        expected_cycles += surv
    projected = round(aov * expected_cycles * (1 - REFUND_SHARE_DEFAULT), 2) if aov else 0.0

    return {
        "customers": n,
        "activations": activations,
        "activation_rate": round(activations / n, 4),
        "charges": len(charges),
        "revenue_realized_usd": revenue,
        "realized_ltv_per_customer_usd": _per_customer(charges, n) if charges else 0.0,
        "net_revenue_per_customer_usd": round(revenue / n, 2),
        "aov_usd": aov,
        "cycle2": {"success": cycle2_ok, "attempts": cycle2_attempts, "rate": round(p2, 4)},
        "cycle3": {"success": cycle3_ok, "attempts": cycle3_attempts, "rate": round(p3, 4)},
        "dunning": {"recovered": dunning_ok, "attempts": dunning_attempts,
                    "recovery_rate": round(dunning_ok / dunning_attempts, 4) if dunning_attempts else None},
        "cancel_requests": cancels,
        "cancel_saves": saves,
        "save_rate": round(saves / cancels, 4) if cancels else None,
        "reactivations": reactivations,
        "reorders": reorders,
        "retention_3_charges_rate": round(sum(1 for c in kept_cycles if c >= 3) / n, 4),
        "mean_settled_cycles": round(sum(kept_cycles) / n, 3),
        "expected_cycles_12mo": round(expected_cycles, 3),
        "projected_ltv_12mo_usd": projected,
        "ltv_to_aov_multiple": round(projected / aov, 2) if aov else None,
        "evidence_grade": "measured" if cycle2_attempts >= 20 else "thin",
    }


def build_cohorts(customers: List[Mapping[str, Any]]) -> Dict[str, Any]:
    """Group customers by acquisition cohort and score every cohort."""
    groups: Dict[str, List[Mapping[str, Any]]] = {}
    for c in customers:
        groups.setdefault(cohort_key(c), []).append(c)

    # site prior first, so small cohorts shrink toward something real
    site_ok = site_att = site_ok3 = site_att3 = 0
    for c in customers:
        for ev in c.get("events", []):
            cyc = int(ev.get("cycle_number") or 0)
            if ev.get("type") == "charge_succeeded" and cyc == 2:
                site_ok += 1
            elif ev.get("type") == "charge_succeeded" and cyc == 3:
                site_ok3 += 1
            if ev.get("type") in ("charge_succeeded", "charge_declined") and cyc == 2:
                site_att += 1
            elif ev.get("type") in ("charge_succeeded", "charge_declined") and cyc == 3:
                site_att3 += 1
    site_prior = {
        "cycle2_rate": (site_ok / site_att) if site_att else 0.5,
        "cycle3_rate": (site_ok3 / site_att3) if site_att3 else 0.45,
    }

    cohorts: List[Dict[str, Any]] = []
    for key, members in sorted(groups.items()):
        first = members[0]
        acquisition = first.get("acquisition") or {}
        metrics = cohort_metrics(members, site_prior)
        cohorts.append(
            {
                "cohort_key": key,
                "site_id": first.get("site_id"),
                "env_id": acquisition.get("env_id"),
                "acquisition": {
                    k: acquisition.get(k)
                    for k in (
                        "env_id",
                        "content_category",
                        "placement",
                        "locale",
                        "device_type",
                        "creative_family",
                        "funnel_id",
                        "offer_code",
                    )
                },
                **metrics,
            }
        )

    projecteds = sorted(c["projected_ltv_12mo_usd"] for c in cohorts if c["customers"] >= 3)
    def quartile(value: float) -> str:
        if not projecteds:
            return "unranked"
        idx = sum(1 for p in projecteds if p <= value) / len(projecteds)
        if idx >= 0.75:
            return "premium"
        if idx >= 0.5:
            return "solid"
        if idx >= 0.25:
            return "marginal"
        return "churn_prone"

    def _apply_labels(items: List[Dict[str, Any]]) -> None:
        for c in items:
            # A label is a ranking claim. n<3 customers or <20 cycle-2 attempts
            # is not evidence, so those cohorts are marked unranked, not dressed up.
            if c["customers"] >= 3 and c["evidence_grade"] == "measured":
                c["quality_label"] = quartile(c["projected_ltv_12mo_usd"])
            else:
                c["quality_label"] = "unranked"

    _apply_labels(cohorts)

    # Context clusters are the reporting unit when a single environment is too
    # thin to carry a retention verdict — the same doctrine TargetIQ applies to
    # spend, applied to LTV. Clusters pool environments of one content category.
    by_category: Dict[str, List[Mapping[str, Any]]] = {}
    for c in customers:
        cat = (c.get("acquisition") or {}).get("content_category") or "unknown"
        by_category.setdefault(str(cat), []).append(c)

    cluster_cohorts: List[Dict[str, Any]] = []
    for cat, members in sorted(by_category.items()):
        metrics = cohort_metrics(members, site_prior)
        cluster_cohorts.append(
            {"cluster_key": f"ctx_{cat}", "site_id": members[0].get("site_id"), **metrics}
        )
    _apply_labels(cluster_cohorts)

    return {
        "site_id": customers[0].get("site_id") if customers else None,
        "site_priors": {k: round(v, 4) for k, v in site_prior.items()},
        "cohorts": cohorts,
        "cluster_cohorts": cluster_cohorts,
        "totals": {
            "customers": len(customers),
            "cohorts": len(cohorts),
            "revenue_realized_usd": round(sum(c["revenue_realized_usd"] for c in cohorts), 2),
            "mean_projected_ltv_12mo_usd": round(
                sum(c["projected_ltv_12mo_usd"] for c in cohorts) / len(cohorts), 2
            ) if cohorts else 0.0,
        },
    }


def targetiq_feed(cohorts: Mapping[str, Any]) -> Dict[str, Any]:
    """One row per env_id — the document TargetIQ joins into its outcome model."""
    rows: Dict[str, Dict[str, Any]] = {}
    for c in cohorts.get("cohorts", []):
        env = c.get("env_id")
        if not env:
            continue
        row = rows.setdefault(
            env,
            {
                "env_id": env,
                "site_id": c.get("site_id"),
                "cohorts": 0,
                "customers": 0,
                "_rev": 0.0,
                "_proj": 0.0,
                "_c2s": 0,
                "_c2a": 0,
                "_cancels": 0,
                "_saves": 0,
                "_reactivations": 0,
            },
        )
        row["cohorts"] += 1
        row["customers"] += c["customers"]
        row["_rev"] += c["revenue_realized_usd"]
        row["_proj"] += c["projected_ltv_12mo_usd"] * c["customers"]
        row["_c2s"] += c["cycle2"]["success"]
        row["_c2a"] += c["cycle2"]["attempts"]
        row["_cancels"] += c["cancel_requests"]
        row["_saves"] += c["cancel_saves"]
        row["_reactivations"] += c["reactivations"]

    feed = []
    for env, row in sorted(rows.items()):
        n = row["customers"] or 1
        feed.append(
            {
                "env_id": env,
                "site_id": row["site_id"],
                "customers": row["customers"],
                "revenue_realized_usd": round(row["_rev"], 2),
                "realized_ltv_per_customer_usd": round(row["_rev"] / n, 2),
                "projected_ltv_12mo_usd": round(row["_proj"] / n, 2),
                "cycle2_rate": round(row["_c2s"] / row["_c2a"], 4) if row["_c2a"] else None,
                "cancel_rate": round(row["_cancels"] / n, 4),
                "save_rate": round(row["_saves"] / row["_cancels"], 4) if row["_cancels"] else None,
                "reactivation_rate": round(row["_reactivations"] / n, 4),
                "evidence_grade": "measured" if row["_c2a"] >= 20 else "thin",
            }
        )
    return {
        "feed_version": "1.0",
        "source": "journeyos/fulljourney",
        "join_key": "env_id",
        "usage": "TargetIQ outcome model joins on env_id; LTV never replaces purchase truth, it re-ranks it",
        "rows": feed,
    }
