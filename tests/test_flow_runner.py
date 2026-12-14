"""Flow-runner tests — proof, not vibes.

Run:  PYTHONPATH=/root/amplifai-vault python3 -m pytest journeyos/tests/test_flow_runner.py -q
"""

from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from journeyos import flow_runner as fr

NOW = datetime(2026, 12, 13, 12, 0, 0, tzinfo=timezone.utc)


def _t(days_ago: float) -> str:
    return (NOW - timedelta(days=days_ago)).isoformat()


# ---------------------------------------------------------------- vocab -----

def test_all_six_journeys_pass_drift_guard():
    fr.assert_no_drift()
    assert len(fr.DEFAULT_JOURNEYS) == 6


def test_off_vocabulary_trigger_refused():
    with pytest.raises(ValueError):
        fr.Journey("bad", "purchase_completed", (fr.Step(1, "m"),)).validate()


# ---------------------------------------------------------------- journeys --

def test_unfinished_order_sends_after_wait():
    events = [fr.Event("checkout_started", _t(3))]
    actions = fr.evaluate(fr.UNFINISHED_ORDER, events, now=NOW)
    assert [a.kind for a in actions] == ["send"]
    assert actions[0].message == "finish_order"


def test_unfinished_order_stops_on_purchase():
    events = [fr.Event("checkout_started", _t(3)), fr.Event("purchase", _t(2))]
    actions = fr.evaluate(fr.UNFINISHED_ORDER, events, now=NOW)
    assert actions[0].kind == "cancel"
    assert "purchase" in actions[0].reason


def test_card_declined_sends_update_card():
    events = [fr.Event("renewal_failed", _t(5))]
    actions = fr.evaluate(fr.CARD_DECLINED, events, now=NOW)
    assert [a.kind for a in actions] == ["send"]
    assert actions[0].message == "update_card_retry"


def test_card_declined_stops_on_recovery():
    events = [fr.Event("renewal_failed", _t(5)), fr.Event("renewal_succeeded", _t(4))]
    actions = fr.evaluate(fr.CARD_DECLINED, events, now=NOW)
    assert actions[0].kind == "cancel"


def test_onboarding_followup_sends_setup():
    events = [fr.Event("purchase", _t(3))]
    actions = fr.evaluate(fr.ONBOARDING_FOLLOWUP, events, now=NOW)
    assert [a.kind for a in actions] == ["send"]
    assert actions[0].message == "complete_setup"


def test_onboarding_followup_stops_on_activation():
    events = [fr.Event("purchase", _t(3)), fr.Event("activation_completed", _t(2))]
    actions = fr.evaluate(fr.ONBOARDING_FOLLOWUP, events, now=NOW)
    assert actions[0].kind == "cancel"


def test_reorder_due_sends_reorder():
    events = [fr.Event("renewal_due", _t(2))]
    actions = fr.evaluate(fr.REORDER_DUE, events, now=NOW)
    assert actions[0].message == "one_tap_reorder"


def test_reorder_due_stops_on_reorder():
    events = [fr.Event("renewal_due", _t(2)), fr.Event("reorder", _t(1))]
    actions = fr.evaluate(fr.REORDER_DUE, events, now=NOW)
    assert actions[0].kind == "cancel"


def test_nurture_sends_welcome():
    events = [fr.Event("activation_completed", _t(2))]
    actions = fr.evaluate(fr.NEW_CUSTOMER_NURTURE, events, now=NOW)
    assert [a.kind for a in actions] == ["send"]


def test_winback_sends_after_7d():
    events = [fr.Event("subscription_cancelled", _t(10))]
    actions = fr.evaluate(fr.WINBACK, events, now=NOW)
    assert actions[0].message == "winback_offer"


def test_winback_stops_on_reactivate():
    events = [fr.Event("subscription_cancelled", _t(10)), fr.Event("reactivated", _t(9))]
    actions = fr.evaluate(fr.WINBACK, events, now=NOW)
    assert actions[0].kind == "cancel"


# ---------------------------------------------------------------- semantics --

def test_not_due_yet():
    events = [fr.Event("renewal_failed", _t(0.5))]
    assert fr.evaluate(fr.CARD_DECLINED, events, now=NOW) == []


def test_no_trigger_means_no_actions():
    events = [fr.Event("purchase", _t(3))]
    assert fr.evaluate(fr.WINBACK, events, now=NOW) == []


def test_converter_after_send_does_not_retro_cancel():
    events = [fr.Event("renewal_failed", _t(5)), fr.Event("renewal_succeeded", _t(1))]
    actions = fr.evaluate(fr.CARD_DECLINED, events, now=NOW)
    assert [a.kind for a in actions] == ["send"]  # already sent before the converter


def test_person_actions_across_all_journeys():
    events = [
        fr.Event("checkout_started", _t(2)),
        fr.Event("renewal_failed", _t(5)),
        fr.Event("subscription_cancelled", _t(10)),
    ]
    out = fr.person_actions(fr.DEFAULT_JOURNEYS, events, now=NOW)
    journeys = {a["journey"] for a in out}
    assert "unfinished_order" in journeys
    assert "card_declined" in journeys
    assert "winback" in journeys
    # journeys with no trigger fire nothing
    assert "reorder_due" not in journeys
    assert "onboarding_followup" not in journeys


def test_churn_risk_when_failed_and_not_recovered():
    events = [fr.Event("renewal_failed", _t(5))]
    assert fr.churn_risk(events, now=NOW) is True


def test_churn_risk_false_after_recovery():
    events = [fr.Event("renewal_failed", _t(5)), fr.Event("dunning_recovered", _t(4))]
    assert fr.churn_risk(events, now=NOW) is False


def test_churn_risk_false_without_failure():
    events = [fr.Event("purchase", _t(5))]
    assert fr.churn_risk(events, now=NOW) is False


def test_churn_risk_false_when_stale():
    events = [fr.Event("renewal_failed", _t(60))]  # outside 30d window
    assert fr.churn_risk(events, now=NOW) is False


# ---------------------------------------------------------------- branches --

BRANCHED = fr.Journey(
    name="branched",
    trigger="purchase",
    steps=(
        fr.Step(wait_days=1, message="default_msg",
                branches=(fr.Branch("activation_completed", "activated_msg"),)),
    ),
)


def test_branch_picks_variant_message():
    events = [fr.Event("purchase", _t(3)), fr.Event("activation_completed", _t(2))]
    actions = fr.evaluate(BRANCHED, events, now=NOW)
    assert actions[0].message == "activated_msg"


def test_branch_defaults_when_no_branch_event():
    events = [fr.Event("purchase", _t(3))]
    actions = fr.evaluate(BRANCHED, events, now=NOW)
    assert actions[0].message == "default_msg"


def test_off_vocabulary_branch_refused():
    with pytest.raises(ValueError):
        fr.Journey("bad", "purchase",
                   (fr.Step(1, "m", branches=(fr.Branch("nope", "x"),)),)).validate()


# ---------------------------------------------------------------- liquid ----

def test_personalize_fills_tokens_and_keeps_unknowns():
    out = fr.personalize("Hi {{first_name}}, next step: {{next_step}}",
                         {"first_name": "Ana", "next_step": "update your card"})
    assert out == "Hi Ana, next step: update your card"
    assert fr.personalize("Hi {{missing}}", {}) == "Hi {{missing}}"
