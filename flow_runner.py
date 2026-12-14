"""Journey OS flow runner — trigger / wait / branch on the 18-event vocabulary.

A journey = a trigger event + ordered steps. Each step = wait + message + the
events that stop it. The runner decides, per person, which message to send when
— and cancels the moment a "stop-on" (converter) event lands after the trigger
and before the send. This is Klaviyo's "stop the flow when the order completes"
rule, rebuilt on Journey OS's frozen 18-event vocabulary.

The six journeys below are the Journey OS Game Plan (Dec 10) journeys, in money
order: unfinished order, card declined, onboarding follow-up, reorder due, new
customer nurture, win-back. Names are vertical-agnostic — the same journeys run
for any product, service or vertical (health, SaaS, ecommerce…).

Pure decision engine: it emits actions (send / cancel), it never sends. Sending
is Journey OS's channel layer (Unipile / Leadlock). Fail-closed, digests only,
deterministic — same store + same events -> same actions.

The vocabulary is read from the frozen envelope schema, never retyped, with a
drift guard at import (same pattern as ``fulljourney/outcome_map.py``).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

SCHEMA_PATH = (
    Path(__file__).resolve().parents[1]
    / "targetiq" / "schemas" / "TargetIQ_event-envelope.schema.json"
)


def event_enum() -> list[str]:
    """The frozen 18-event vocabulary — read from the contract, never retyped."""
    doc = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    return list(doc["properties"]["event"]["enum"])


EVENT_VOCABULARY = frozenset(event_enum())


@dataclass(frozen=True)
class Event:
    kind: str
    occurred_at: str  # ISO-8601


@dataclass(frozen=True)
class Branch:
    """A conditional variant (Braze Canvas): if the person has this event since
    the trigger, send this message instead of the step default."""
    event: str
    message: str


@dataclass(frozen=True)
class Step:
    wait_days: int
    message: str
    stop_on: tuple[str, ...] = ()
    branches: tuple[Branch, ...] = ()


@dataclass(frozen=True)
class Journey:
    name: str
    trigger: str
    steps: tuple[Step, ...]

    def validate(self) -> None:
        if self.trigger not in EVENT_VOCABULARY:
            raise ValueError(f"trigger {self.trigger!r} is not in the frozen 18-event vocabulary")
        if not self.steps:
            raise ValueError(f"journey {self.name!r} has no steps")
        for step in self.steps:
            if step.wait_days < 0:
                raise ValueError(f"wait_days must be >= 0, got {step.wait_days}")
            if not step.message.strip():
                raise ValueError("step message must be non-empty")
            for ev in step.stop_on:
                if ev not in EVENT_VOCABULARY:
                    raise ValueError(f"stop_on {ev!r} is not in the frozen 18-event vocabulary")
            for b in step.branches:
                if b.event not in EVENT_VOCABULARY:
                    raise ValueError(f"branch event {b.event!r} is not in the frozen 18-event vocabulary")
                if not b.message.strip():
                    raise ValueError("branch message must be non-empty")


@dataclass(frozen=True)
class Action:
    kind: str      # "send" | "cancel"
    message: str
    at_day: int
    reason: str = ""

    def as_dict(self) -> dict:
        return {"kind": self.kind, "message": self.message, "at_day": self.at_day, "reason": self.reason}


# The six Journey OS journeys, in money order (biggest leak first).
# "Card declined" maps to renewal_failed — the closest frozen word for a failed
# payment; the game plan flags that CoreAge's own payment events are needed for
# the precise trigger.

UNFINISHED_ORDER = Journey(
    name="unfinished_order",
    trigger="checkout_started",
    steps=(
        Step(wait_days=1, message="finish_order", stop_on=("purchase",)),
    ),
)

CARD_DECLINED = Journey(
    name="card_declined",
    trigger="renewal_failed",
    steps=(
        Step(wait_days=1, message="update_card_retry",
             stop_on=("renewal_succeeded", "purchase", "dunning_recovered")),
    ),
)

ONBOARDING_FOLLOWUP = Journey(
    name="onboarding_followup",
    trigger="purchase",
    steps=(
        Step(wait_days=1, message="complete_setup", stop_on=("activation_completed",)),
    ),
)

REORDER_DUE = Journey(
    name="reorder_due",
    trigger="renewal_due",
    steps=(
        Step(wait_days=1, message="one_tap_reorder",
             stop_on=("reorder", "purchase", "renewal_succeeded")),
    ),
)

NEW_CUSTOMER_NURTURE = Journey(
    name="new_customer_nurture",
    trigger="activation_completed",
    steps=(
        Step(wait_days=1, message="onboarding_nurture",
             stop_on=("renewal_succeeded", "reorder", "purchase")),
    ),
)

WINBACK = Journey(
    name="winback",
    trigger="subscription_cancelled",
    steps=(
        Step(wait_days=7, message="winback_offer",
             stop_on=("reactivated", "reorder", "purchase")),
    ),
)

DEFAULT_JOURNEYS = (
    UNFINISHED_ORDER, CARD_DECLINED, ONBOARDING_FOLLOWUP,
    REORDER_DUE, NEW_CUSTOMER_NURTURE, WINBACK,
)


def assert_no_drift() -> None:
    for j in DEFAULT_JOURNEYS:
        j.validate()


def _parse(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def evaluate(journey: Journey, events: list[Event], now: Optional[datetime] = None) -> list[Action]:
    """Decide one person's actions for one journey.

    The stop window for step N is (previous step's due, this step's due] — i.e.
    "check for converters since the last message". A converter lands before the
    send -> cancel; otherwise -> send. The journey ends at the first cancel.
    """
    journey.validate()
    now = now or datetime.now(timezone.utc)

    triggers = [e for e in events if e.kind == journey.trigger]
    if not triggers:
        return []
    trigger_dt = _parse(triggers[-1].occurred_at)

    parsed = [(_parse(e.occurred_at), e.kind) for e in events]
    actions: list[Action] = []
    prev_due = trigger_dt
    for step in journey.steps:
        due = prev_due + timedelta(days=step.wait_days)
        if due > now:
            break  # not due yet; later steps are later still
        stopped = None
        for dt, kind in parsed:
            if kind in step.stop_on and prev_due < dt <= due:
                stopped = kind
                break
        if stopped:
            actions.append(Action("cancel", step.message, step.wait_days, f"stopped:{stopped}"))
            break  # a converter ended the journey
        message = _branch_message(step, parsed, trigger_dt, prev_due, due)
        actions.append(Action("send", message, step.wait_days))
        prev_due = due
    return actions


def _branch_message(step: Step, parsed: list[tuple[datetime, str]],
                    trigger_dt: datetime, prev_due: datetime, due: datetime) -> str:
    """Pick the step message: if the person has a branch event since the trigger,
    use the most recent such branch's message; else the default."""
    if not step.branches:
        return step.message
    hits = [
        (dt, b.message)
        for b in step.branches
        for dt, kind in parsed
        if kind == b.event and trigger_dt < dt <= due
    ]
    if not hits:
        return step.message
    hits.sort()
    return hits[-1][1]


def personalize(template: str, context: dict) -> str:
    """Liquid-style fill: replace {{key}} tokens from context. Unknown keys are
    left as-is (never silently emptied — a missing token is visible, not hidden)."""
    import re as _re
    return _re.sub(
        r"\{\{\s*([A-Za-z0-9_.-]+)\s*\}\}",
        lambda m: str(context[m.group(1)]) if m.group(1) in context else m.group(0),
        template,
    )


def person_actions(journeys: tuple[Journey, ...], events: list[Event],
                   now: Optional[datetime] = None) -> list[dict]:
    """All due/cancelled actions for one person, across all journeys."""
    out = []
    for j in journeys:
        for a in evaluate(j, events, now):
            out.append({"journey": j.name, **a.as_dict()})
    return out


def churn_risk(events: list[Event], now: Optional[datetime] = None,
               window_days: int = 30) -> bool:
    """True when a person is at retention risk: a ``renewal_failed`` within
    ``window_days`` with no recovery (``dunning_recovered`` / ``renewal_succeeded``
    / ``purchase``) after it. Deterministic — feeds the winback journey priority."""
    now = now or datetime.now(timezone.utc)
    cutoff = now - timedelta(days=window_days)
    fails = [e for e in events if e.kind == "renewal_failed" and _parse(e.occurred_at) >= cutoff]
    if not fails:
        return False
    latest_fail = max(_parse(e.occurred_at) for e in fails)
    for e in events:
        if e.kind in ("dunning_recovered", "renewal_succeeded", "purchase"):
            if _parse(e.occurred_at) > latest_fail:
                return False
    return True


assert_no_drift()
