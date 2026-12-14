# Journey OS — Game Plan (working version, Dec 10 2026)

**Pilot:** CoreAge Rx · then copy brand by brand and sell inside RoboMO.
**Source:** the working game plan Carlos + Dan agreed from (reports site share
`a990f5c1…`). Supersedes `JOURNEY-OS-PLAN-2026-12-03.md` as the current plan.

One shared brain for every step of the customer journey — Carlos's Journey OS and
Dan's Orchestrator, merged. Built backwards from the result we want.

```
SIGNALS IN          ONE SHARED BRAIN              CHANNELS
CRM (GHL first)     remembers each person ·       voice · text · email
checkout · chat ·   picks who, which step, which  PERSONAL PAGE (opens on next step)
300+ page signals   channel, when, what words ·   ADS + DSP (health rules first)
                    learns                        EVERY STEP TRACKED
                                                  (Zero Leak: totals out, private stays in)
```

---

## Start from the end

**LTV is the one number** — the most lifetime value and revenue per customer, not
clicks or replies.

> Trip from the destination: pick where you land, then each leg that gets you
> there. Result: more patients finish their order, get their refill on time and
> stay longer.

So the brain must know where each person is, what they told us, and what moves
them — so it needs one record per person, signals from every step, and a way to
reach them on the channel they answer. So every message lands on a personal page
that opens on their next step, and every step is tracked so it learns. So we
start with what CoreAge already has.

## CoreAge today (CRM read Dec 10)

- **4,034** open orders unmoved >30 days (newest 13,000 of 106,858 read).
- **553,696** contacts · **121,174** tagged customers · **13,236** do-not-contact
  (always left out).
- **97%** of buyers placed one order (≈6 weeks of orders): **refills are the prize**.
- **161 of 241** automations live — good messages exist, they just don't adapt.
- Check-in needed >30 days: **372** patients. Doctor message sent **1,846**, no
  action yet **1,370**, intake done **347**, paid-no-intake **99**.

## The picture

One control room per brand. What works travels up to head office and comes back
down to every brand.

- **Per person:** last step, next step, quiz + chat answers, objections, best
  channel and hour, consent + do-not-disturb.
- **Per vertical:** which messages, offers and timing win — so brand 100 starts
  smart.
- **Decides:** who, which step, which channel, when, what words. One sender per
  person, never two messages at once.
- **Own server per brand**, copied from one template: same bones, different skin.

## Signals in (300+ per visitor)

Everything passes **Zero Leak** first — names, emails, phones, quiz answers and
drug words never leave to an ad platform; only totals and approved fields, with
the visitor's yes.

| Source | What comes in |
|---|---|
| Landing page + quiz | page steps, scroll, time, clicks, quiz answers, intent score |
| FunnelIQ chat | questions and objections, in their own words |
| CRM (GHL first) | lead, stage, tags, replies, opt-outs; keyed by CRM contact id |
| Checkout | started, paid, declined, refunded, refill due |
| Ads | which ad and page brought them (the "door") |

## The brain

A good pharmacist: remembers you, knows what you asked, calls before you run out.

| Journey state | What the brain does |
|---|---|
| Funnel entry · qualification | scores intent live; high intent → call in minutes; lower → text/email |
| Abandoned checkout | back to the pay page, plan already chosen |
| Card declined | "update your card" page, then retry the order |
| Onboarding · active | what to expect, answers to their questions, check-ins |
| Retention risk | refill reminder before they run out, one-tap reorder, save offers |
| Win-back · referral | by segment, with what they told us before |

**Six beliefs come before checkout:** this is for me · my past tries have an
explanation · this makes sense · it is medically legitimate · the value is worth
the price · the next step is safe. The brain fills the missing one.

## Journeys, in money order (switch on the biggest leak first)

| # | Journey | CoreAge signal today | Lands on |
|---|---|---|---|
| 1 | Unfinished order | checkout started, not paid | pay page, plan chosen |
| 2 | Card declined | needs CoreAge's payment events | update card, retry |
| 3 | Check-in / intake not done | 372 + 347 + 99 over 30 days | the exact next question |
| 4 | Refill due or missed | 97% one-order buyers | one-tap reorder |
| 5 | New patient nurture | doctor message step: 1,846 | what to expect, their questions |
| 6 | Win-back + referral | 121,174 tagged customers | offer by segment |

The audit ranking confirms the order (winners → starting messages, leaks → first
journeys). Counts are patients part-way through, not lost sales.

## Channels

| Channel | Runs on | Role |
|---|---|---|
| AI voice | Leadlock (Sofia) | high-intent calls in minutes; refill + save calls |
| Text | Leadlock | nudges, links to the personal page |
| Email / WhatsApp / Instagram / Facebook | Unipile (brand accounts) | added per brand in minutes |
| Anything with an API | adapter | plugs in later |

Starting cadence: day 0 call, day 1 WhatsApp, day 2 text, day 3 call, day 7 ad
reminder, day 14 last call — then the brain tunes it per person. Guardrails:
consent, DND, quiet hours in their time zone, weekly caps, health wording,
medical footer.

## The smart funnel (personal page)

Every message links to a **FunnelIQ + Echo page** that opens on the person's
exact next step — prefilled, ad-congruent, with a chat that knows them. **A
sealed link: no name, email or phone in the address.** Later: an AI video welcome.

## Ads, the DSP and the 300 signals

| Piece | What it does | Status |
|---|---|---|
| TargetIQ contextual | buys sites/apps where buyers come from, totals only | in use today |
| AdKernel DSP | reminders + placements, cost per first order | in use today |
| Lifetime-value re-rank | patients who stay longer push budget to the winning doors | built, sample data, off |
| Journey-step audiences | "reached checkout, didn't buy" → ad audience | needs Carlos's written change + visitor yes |
| Meta, Google | server events, visitor's yes only, site address only | Zero Leak tested, not live |

Standing rule: health brands run contextual ads only, no retargeting. Journey
audiences for CoreAge = Carlos's decision + per-platform health-rule check.

## It learns by itself, inside guardrails

Guess → test → measure → keep the winner. Tests wording, timing, channel, calls.
Logs every decision (shown / approved / rejected / edited) as clean training
data — later our own model decides the way Carlos does. A weekly change list goes
to Carlos; new rules wait for his yes. Learning is pooled by vertical.

## Who builds what

| Piece | Dan | Us (AmplifAI / Dynamic ROI) |
|---|---|---|
| The brain (Orchestrator) | builds + runs on its own server | journey rules, timing, stop rules, approvals, one settings file |
| Voice + text | Leadlock, Sofia, white-label | scripts, knowledge, vertical winners |
| Email / WhatsApp / social | adapter | Unipile accounts per brand |
| Personal pages + chat | sealed-link hand-off | FunnelIQ + Echo pages |
| Tracking + privacy | events from every step | Zero Leak, consent, health wording |
| Ads + DSP | journey-step events | TargetIQ, AdKernel DSP, Meta, Google |
| Dashboard | revenue events | RoboMO dashboard (revenue by journey/step/channel) |

**To agree:** the brain is RoboMO's (multi-brand, white-label), and who owns its data.

## Rollout

| Step | What | Done when | State |
|---|---|---|---|
| 0 | Read-only CoreAge CRM audit | winners + leaks ranked | done Dec 10 |
| 1 | Connect CRM, Leadlock, Unipile, FunnelIQ + Echo to one brain | every contact shows last + next step | to build |
| 2 | First 3 journeys on test contacts (unfinished order, declined card, refill) | every step tracked end to end | to build |
| 3 | Shadow mode: the brain decides, sends nothing | choices beat today's workflows on paper | to build |
| 4 | Live on 10-20% of CoreAge vs today's workflows | extra revenue per 1,000 contacts measured | Carlos's yes |
| 5 | All journeys, then next brands through RoboMO | second brand set up in hours | after step 4 |

## Built vs to build

- **Exists:** FunnelIQ + Echo pages; Sofia voice agent (tested April); Zero Leak
  (full test passed Dec 10); TargetIQ contextual + AdKernel DSP; LTV re-rank
  (sample data); CoreAge CRM read.
- **To build:** the shared brain + per-person record; sealed-link personal pages;
  joining the visitor's yes to each order; journey-step audiences (if allowed);
  CoreAge payment events; full order history read.

## Settle today (six decisions for Carlos + Dan)

1. **Ownership** — brain lives on RoboMO's side, multi-brand white-label; who owns it + its data.
2. **Money** — offer on file $2,500 activate + $1 per attributed sale/refill, no monthly. Nothing signed/paid without Carlos's yes.
3. **CoreAge access** — full CRM read + payment events (paid/declined/refunded).
4. **Health privacy** — BAA for voice data; HIPAA covered-entity check; consent wording naming partners.
5. **Health retargeting** — keep contextual-only, or Carlos changes the rule in writing.
6. **Channels** — Unipile sending unlocked; Leadlock name removed for clients; "call me now or keep chatting" button.

**No results are promised.**

---

## How it plugs into what we've built (link to the code)

- **Journeys (money order)** → `journeyos/flow_runner.py` — the trigger/wait/
  branch engine on the frozen 18-event vocabulary, with **stop rules**
  (stop-on-conversion). The six journeys are already defined, with
  **vertical-agnostic names** (same bones for any product/service/vertical):
  `unfinished_order`, `card_declined`, `onboarding_followup`, `reorder_due`,
  `new_customer_nurture`, `winback`.
- **The brain's per-person record** → `targetiq/pipeline/enrichment/` identity +
  `journeyos/fulljourney/` outcome graph + cohort LTV (the "one number").
- **Signals in → Zero Leak** → `targetiq/schemas/validate.mjs` (policy gate: no
  PII/health/ad-host leakage) + `journeyos/fulljourney/outcome_map.py` (lifecycle
  → canonical vocabulary).
- **Channels** → Unipile/Leadlock adapters (to build); the runner only *decides*,
  it never sends.

## For your AI (the whole plan in one copy-paste)

> JOURNEY OS GAME PLAN (Dec 10 2026). Pilot: CoreAge Rx (GLP-1 telehealth), then
> by vertical through RoboMO. GOAL: most lifetime value and revenue per customer.
> WHAT: one shared brain (Dan's Orchestrator + Carlos's Journey OS); one record
> per person keyed by CRM contact id (GHL first): last/next step, quiz + chat
> answers, objections, orders, refills, payment status, best channel + hour,
> consent/DND; per vertical: winning messages, offers, timing. LOOP: signal →
> state → personalize → orchestrate → act → learn; log every decision
> (shown/approved/rejected/edited); weekly change list to Carlos; new rules wait
> for his yes. SIGNALS: 300+ page signals (Echo 350+), FunnelIQ chat, CRM,
> checkout (paid/declined/refunded/refill due), ad source — all through Zero Leak.
> JOURNEYS (money order): unfinished order; card declined → update card + retry;
> check-in/intake not done; refill due/missed → one-tap reorder; new-patient
> nurture; win-back + referral. CHANNELS: Leadlock AI voice (Sofia) + text;
> Unipile email/WhatsApp/Instagram/Facebook per brand; API adapter; one sender per
> person. Guardrails: consent, DND, quiet hours, weekly caps, health wording,
> medical footer. PAGES: every message links (sealed, no PII) to a FunnelIQ/Echo
> page opening on the person's next step, prefilled, ad-congruent, with a chat
> that knows them. ADS: TargetIQ contextual + AdKernel DSP; LTV re-rank (built,
> off); journey-step audiences only with Carlos's written change + visitor yes;
> Meta/Google server events yes-only. COREAGE: 553,696 contacts, 121,174
> customers, 13,236 DNC, 97% one-order, 161/241 automations, 4,034 orders unmoved
> >30 days. ROLLOUT: 0 audit (done) → 1 connect → 2 three journeys on test → 3
> shadow mode → 4 live 10-20% (Carlos's yes) → 5 all journeys + next brands.
> OPEN: ownership/data; money ($2,500 + $1/attributed sale); CoreAge payment
> events + full CRM read; BAA + covered-entity + consent wording; health
> retargeting rule; Unipile unlock; Leadlock white-label. No results are promised.
