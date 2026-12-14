# Flow Runner — Lego Box Cover (the follow-up brain)

> The box cover for the journey piece. Front = for a five-year-old (read to
> Carlos). Back = for the next AI.

---

# FRONT — for the human

## WHAT it is

The **follow-up brain**. When something happens in a customer's journey — they
started checkout but didn't pay, their card bounced, their subscription lapsed —
this part decides **what message to send and when**, and it **stops the moment
they're back on track.**

```
something happened → wait a little → nudge them → but STOP if they already fixed it
```

## WHY we built it

Because the follow-up is where the money lives: more people finish the order,
more people renew, more people come back. And because we stole this exact trick
from Klaviyo (the follow-up king) — the "stop the flow when the order completes"
rule.

## HOW it works (in plain words)

- Six **journeys**, in money order: finish your order · update your card · finish
  your setup · reorder · welcome aboard · win-back.
- Each journey has a **trigger** (what starts it), a **wait** (how long to hold),
  and a **stop** (if they already fixed it, we don't nag them).
- **Branches** (the Braze trick): one step can send a *different* message based
  on what the person did — "they already answered the quiz → send this; they
  didn't → send that."
- **Fill in the blanks** (the Liquid trick): every message says *their* name and
  *their* next step — `Hi {{first_name}}, here's your {{next_step}}`.
- It only **decides** — it never sends. Sending is done by the channels (voice,
  text, email) later.

---

# BACK — for the AI

## What it is

`journeyos/flow_runner.py` — a pure, deterministic decision engine over the
frozen 18-event vocabulary (`targetiq/schemas/TargetIQ_event-envelope.schema.json`,
drift-guarded at import). Input: a person's events. Output: actions
(`send` / `cancel`). It never sends.

## The six journeys (vertical-agnostic names, money order)

| Journey | Trigger | Wait | Stop-on | Message |
|---|---|---|---|---|
| `unfinished_order` | `checkout_started` | 1d | `purchase` | `finish_order` |
| `card_declined` | `renewal_failed` | 1d | `renewal_succeeded`, `purchase`, `dunning_recovered` | `update_card_retry` |
| `onboarding_followup` | `purchase` | 1d | `activation_completed` | `complete_setup` |
| `reorder_due` | `renewal_due` | 1d | `reorder`, `purchase`, `renewal_succeeded` | `one_tap_reorder` |
| `new_customer_nurture` | `activation_completed` | 1d | `renewal_succeeded`, `reorder`, `purchase` | `onboarding_nurture` |
| `winback` | `subscription_cancelled` | 7d | `reactivated`, `reorder`, `purchase` | `winback_offer` |

## Core semantics (the Klaviyo rule)

`evaluate(journey, events, now) -> [Action]` — for each step, the stop window is
`(previous step's due, this step's due]`: a converter that landed after the last
message cancels the next one. A converter that landed **after** a step already
sent does NOT retro-cancel it. The journey ends at the first cancel.

## API

- `Journey(name, trigger, steps)` · `Step(wait_days, message, stop_on=(), branches=())` · `Branch(event, message)` · `Event(kind, occurred_at)`
- `evaluate(journey, events, now=None)` → `[Action(kind, message, at_day, reason)]` — a step with `branches` sends the most recent branch's message when that event landed since the trigger.
- `person_actions(DEFAULT_JOURNEYS, events, now=None)` → `[{"journey", ...action}]`
- `personalize(template, context)` → Liquid-style `{{key}}` fill; unknown tokens left visible.
- `churn_risk(events, now=None, window_days=30)` → True when `renewal_failed` in window with no recovery after.
- `DEFAULT_JOURNEYS` = the six, in money order.
- `event_enum()` / `EVENT_VOCABULARY` read the frozen schema; `assert_no_drift()` at import.

## Run / test

```
PYTHONPATH=/root/amplifai-vault python3 -m pytest journeyos/tests/test_flow_runner.py -q   # 25 tests
```

## Guardrails (unchanged)

Vertical-agnostic names (no health terms) · digests only, never raw PII ·
deterministic (same events → same actions) · the runner decides, channels send ·
new journeys must `validate()` against the frozen vocabulary.

## Done (the Klaviyo + Braze + Customer.io pieces)

- ✅ Flow runner (6 journeys) + stop-on-conversion (Klaviyo)
- ✅ Multi-branch + Liquid personalization (Braze-gap)
- ✅ `churn_risk` label (in `flow_runner.py`)
- ✅ Message A/B testing + auto-winner — `journeyos/experiment.py` (Customer.io-gap, 5 tests)
- Remaining: benchmark column in the report (cosmetic).

## Voice — the human bar

Every message must read like a real person who knows her — **she feels like
she's in the room with them.** See [`MESSAGE_VOICE.md`](MESSAGE_VOICE.md).
