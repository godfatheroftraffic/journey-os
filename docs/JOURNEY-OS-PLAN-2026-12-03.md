# Journey OS and Dan's Orchestrator: one brain, first test on CoreAge

> **Current working version (Dec 10 2026):** see
> [`JOURNEY-OS-GAME-PLAN-2026-12-10.md`](JOURNEY-OS-GAME-PLAN-2026-12-10.md) — the
> agreed game plan with the CoreAge CRM read, journeys in money order, rollout,
> and the copy-paste brief.

Approved by Carlos 2026-12-03 about 02:00Z; sent to Dan 02:21Z. This is THE Journey OS plan. Same content as the plan page sent to Dan (reports site, sha 45ff6bde).

GHL gave Carlos the green light to test AI follow-up marketing on CoreAge. CoreAge says it is not getting the results it wants from follow-up today, and it has about a year of leads and workflows in GHL.

On the call of December 2, Carlos and Dan agreed they are describing the same thing: Carlos's Journey OS (a message at every step of the journey, on every channel) and Dan's Orchestrator (an AI that tests and learns). It becomes **one brain**, tried first on CoreAge, then copied to other brands in the same field, and **sold inside RoboMO**.

Marked **(call)** = what was said on the December 2 call.

## 1. The picture

Think of it as one control room per brand. Signals come in from the top, the brain decides, and messages go out the bottom. What works travels up to a head office and comes back down to every brand.

```
 CoreAge GHL (plus any other customer system or tool that can connect)
        |
        |  signals: something happened, or a timer went off
        v
 +------------------- ONE BRAIN: its own server, one per brand (call) -------------------+
 | It remembers each person: last step, next step, questions and objections from the    |
 |   chat, type of person, the channel they answer on, consent and do-not-disturb        |
 | It learns in a loop (call): data in -> guess what will work (day, week, month) ->     |
 |   run it -> measure -> keep it or try again                                           |
 | It writes down every decision (call): what it was shown, then approved, rejected      |
 |   or edited                                                                           |
 +---------------------------------------------------------------------------------------+
        |  messages go out
        v
 CHANNELS                      PERSONAL WELCOME-BACK PAGE (call)     AD BANNERS
 "80% coverage to start"       "Hey Dan, welcome back, let's         Carlos's ad platform
 (call)                        update your card": their name,        brings people back
 Unipile: email, WhatsApp,     order history, a chat that knows
 Instagram, Facebook           them, later an AI video welcome
 Leadlock: AI calls and texts

 Results flow up to the master brain. Best practices and fixes flow back down to every brand. (call)
```

## 2. What it must do

1. **Know each person.** It reads GHL: their step, their last contact, and the questions and objections they raised in the FunnelIQ chat. It knows their type, what to say and which channel they answer on, then moves them to their next step. (call)
2. **Triggers.** Added to cart but did not buy, card declined, refill due, and every other step of the journey. Each one fires from a signal or a timer on the brand's own server. (call)
3. **Every message leads to a personal welcome-back page.** "Welcome back, Dan", with their name and order history, a chat that already knows them, and one tap to the next step: update the card, finish the order, reorder. An AI video welcome comes later. No personal details go in the link. (call)
4. **It tests and learns by itself.** It makes a guess, tests timing, wording, channel and calls, measures the result against the guess, and improves. Carlos approves or rejects the wording. (call)
5. **It writes down every decision** (what it was shown, then approved, rejected or edited) as clean records. That builds our own training data, so later we can train our own model that decides the way Carlos does. That is the long-term edge. (call)
6. **The one number that matters:** the most lifetime value and revenue per customer, not just clicks or replies. (call)
7. **Guardrails:** consent, do-not-disturb, quiet hours, weekly limits, one sender per person, health-wording rules for prescriptions, and the medical footer on pages.

## 3. How it is built

Dan's proposal from the call.

- **Its own server**, separate from our other AI workers and from Dan's own AI ("Big Dog"), so neither slows the other down. It is lean and does only this job. Dan suggested a server for about **$6.49 a month** (a sale price); he will send the link, and Carlos said he would buy it.
- **One core brain plus add-ons.** The Orchestrator is one add-on, Carlos's marketing is another, and Dan's outreach is another. Improving the core improves every brand.
- **One code home with two versions:** CoreAge, and a clean template for the next brands.
- **One copy per brand.** A new brand gets its own server, copied from the template. "Same bones, different skin."
- **Information flows up.** Every brand's results feed the master brain, and fixes and best practices flow back to all of them.

## 4. Order of work

Agreed on the call: biggest impact first, then in order.

1. **Carlos:** finish this plan and send it to Dan, buy the server from Dan's link, **switch Leadlock back on "tomorrow"** (December 3), and give Dan access to CoreAge's GHL so his AI can read it.
2. **Check CoreAge's GHL:** what works today, where people drop off, the biggest leaks. (call)
3. **Switch on the biggest-impact journey first** (likely unfinished orders or declined cards, decided by the check), then the rest in order.
4. **Prove it on CoreAge's volume.** January is the busy weight-loss season (New Year's resolutions). Then copy it to the next brands in the field.
5. **Invoice:** Carlos said "the invoice ... for the 50" the day after Leadlock is back. The amount is to be confirmed between Carlos and Dan.

## 5. Brief for Dan's AI

Copy and paste this as it is.

> Build the "Orchestrator" add-on for a lean core-brain server, per Carlos and Dan's call of Dec 2. Pilot: CoreAge (GLP-1 telehealth; Rx rules: no drug names unless approved, required disclosures, consent/DND/quiet hours enforced). One repo, two branches (coreage, template); one server per brand cloned from the template; results flow up to a master brain and updates propagate down.
>
> Inputs: GoHighLevel webhooks plus scheduled jobs (lead, quiz/application step, chat messages incl. questions/objections, checkout started, payment succeeded/declined/refunded, refill due, reply, opt-out); any CRM or tool by API later. Per contact, keyed by the GHL contact ID: last step, next step, objections, persona, channel preference, consent/DND.
>
> Loop: ingest → hypothesis (day/week/month) → execute (cadence, copy, channel, AI calls) → measure against the hypothesis → refine or replace.
>
> Channels: Unipile (email, WhatsApp, Instagram, Facebook) and Leadlock (AI voice, SMS); one sender per contact. Every message links to a personalized bridge page (name, order history, a chat that knows them, a one-tap next step such as update card / finish order / reorder; no PII in the URL).
>
> Log every decision as a key-value record (context → approved/rejected/edited) for future fine-tuning. Optimize for lifetime value and revenue per customer. Copy changes are approved by Carlos.
>
> First deliverable: a read-only audit of CoreAge's GHL (pipelines, workflows, messages ranked by revenue, drop-off points, declined cards, refills, opt-outs, best channel and hour), then the highest-impact journey live first.
