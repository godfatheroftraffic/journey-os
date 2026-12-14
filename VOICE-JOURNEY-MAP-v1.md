# VOICE JOURNEY MAP v1 — AI Week Medellín → membership
**Status:** DRAFT — copy for recording. Nothing sent, nothing published. 2026-11-08
**Scope:** which journey messages should be WhatsApp voice notes, which stay text, what is missing, and how every touch is tracked in JourneyOS.
**Event facts used:** Thu 2026-11-12 18:30–23:00 COT (La Roca, El Poblado — neighbourhood only, never the address), Fri 2026-11-13 deep dives/podcast day, Sat 2026-11-14 Install Day (separate, in person). Livestream = Thu+Fri. Membership = weekly builder sessions at members.theaihub.vip.

---

## 0. Format rules (locked)

1. **Voice note = 20–45 seconds, one idea.** Name in the first three seconds. No link spoken, no price spoken, no address spoken.
2. **VOICE+TEXT** = record the note *and* send the text version with the link/checklist. Never voice-only when a link or detail is the payload.
3. **TEXT ONLY** where the payload is an address, receipt, price table, schedule or payment link.
4. **No claim that is not true at send time** — seat holds, capacity, access windows, recording availability.
5. **No health/PII intake content** in any note. Feedback used publicly only with permission.
6. Language: EN for expat segment, ES for local segment. Same three beats in both — never a translation that adds a promise.

---

## 1. Panel result (20 modeled seats × 39 journey messages)

Scores come from `voice-journey-board.json` run through the multi-seat harness. One AI applying 20 named journey-marketing lenses (Jeff Walker, Dean Jackson, Brunson, Kern, Kennedy, Abraham, Hormozi, Schwartz, Halbert, Settle, Chaperon, Todd Brown, Georgi, Chet Holmes, Cialdini, Blair Warren, Eyal, a live-event show-rate operator, a LatAm WhatsApp voice-note operator, a claims auditor). **This is a modeled review, not 20 human endorsements, and nothing here is conversion-tested.**

Top 10 by mean (sd / floor in the report file):

| # | ID | Message | Why it wins |
|---|---|---|---|
| 1 | M18 | Approved, not bought (T-5) | personal approval + one reply decides the seat |
| 2 | M32 | Thanks + Saturday bridge | the exact post-event monetization Carlos described |
| 3 | M29 | Thu night → Friday bridge | sells tomorrow to people already in the room |
| 4 | M30 | Friday → Install Day bridge | the paid ladder inside the event |
| 5 | E01 | Approved → what next | the note that stops the "what did I just get approved for" drop |
| 6 | M22 | T-7 one problem to bring | anticipation + prep in one take |
| 7 | M23 | T-4 who you'll meet | room-as-product |
| 8 | M17 | Seat held / expiry | only with a real hold |
| 9 | M34 | Membership invitation post-event | the highest-value note in the set |
| 10 | M25 | T-1 tomorrow, reply YES | micro-commitment that lifts show rate |

Weakest (keep as text): arrival instructions, deposit→balance, purchase confirmed, member-area orientation.

## 2. Verdict on the 16 already scripted

**VOICE (8):** E01 approved→next · E02 choose your week · E04 Friday story · E05 Friday or Install Day · E06 can't come to Medellín · E09 unsure which option · E14 thank you→do something · E16 honest feedback.
**VOICE+TEXT (2):** E07 first contact→apply · E03 members start here.
**TEXT ONLY (6):** E08 application received · E10 purchase confirmed · E11 invite a friend · E12 Install prep · E13 arrival instructions · E15 recordings→action.
Reason in one line: the voice-carrying ones live on tone and belief; the text ones carry a link, a receipt, a checklist or an address, and a voice note makes them worse.

## 3. What is missing (23 messages) — grouped by stage

**1 Discover/apply**
- M40 Silent applicant re-engage (applied, no purchase, no reply) — VOICE

**2 Approved** (the biggest revenue leak in the whole journey)
- M17 Seat held / approval expiry — VOICE+TEXT (only with a real hold date)
- M18 Approved but not bought, T-5 — VOICE
- (E09 objection clarifier covers "unsure which option")

**3 Choose / buy**
- M19 Checkout abandoned — VOICE+TEXT
- M20 Payment failed / link expired — TEXT
- M21 Install Day deposit → balance — TEXT

**4 Anticipation + show rate**
- M22 T-7 one problem to bring — VOICE
- M23 T-4 who you'll meet — VOICE
- M24 T-2 logistics + what to bring — TEXT
- M25 T-1 tomorrow, reply YES — VOICE
- M26 Day-of, doors in ~4h — VOICE
- M28 Livestream T-30 min — VOICE+TEXT

**5 Event days**
- M29 Thu night → Friday bridge — VOICE
- M30 Friday → Install Day bridge — VOICE

**6 After**
- M31 No-show recovery, same night — VOICE
- M32 Thanks + Saturday bridge, next morning — VOICE
- M33 Recordings access + one action — TEXT
- M34 Membership invitation — VOICE
- M39 Referral ask, T+14d — VOICE+TEXT

**7 Member (retention + JourneyOS lifecycle)**
- M35 Member welcome, first 24h — VOICE
- M36 Week-1 check-in — VOICE
- M37 Renewal reminder / progress — VOICE+TEXT
- M38 Cancel-save / failed-payment win-back — VOICE

Full record: `voice-journey-admin.json` (39 items, verdict, send window, tracking keys, status).

---

## 4. SHOOT ORDER — 22 takes, this morning

Record EN take → ES take → next. One idea per take. No prices, no address, no link spoken.

### BATCH 1 — shoot first (needed before approvals and this week)

**1. M18 — approved, not bought** *(panel #1)*
EN: "I didn't approve you to fill a chair. I approved you because of what you wrote."
ES: "No te aprobé para llenar una silla. Te aprobé por lo que escribiste."
Beats: what they said they are building / who in the room is working on the same problem / one reply decides the seat.
Send: T-5, approved + unpaid only.

**2. E01 — approved → what next**
EN: "You're approved. Now let's make this more than just a night out."
ES: "Ya estás aprobado. Ahora hagamos que esto sea más que una salida."
Beats: your confirmation has the entry details / Thursday is the room, Friday is the systems, Saturday is your own build / nothing extra to buy to keep the invitation.
Send: within 1h of approval.

**3. M17 — seat held**
EN: "I approved you myself. Here is how long I can hold the seat."
ES: "Te aprobé yo mismo. Te digo hasta cuándo puedo guardar el cupo."
Beats: approved, not waitlisted / held until [real date] / if the date does not work, reply and tell me.
Send: T+24h after approval, unpaid only. **Do not record the date — say "until the date in your confirmation."**

**4. E09 — unsure which option**
EN: "Before you buy anything, tell me which part of your business is actually stuck."
ES: "Antes de comprar nada, dime qué parte de tu negocio está trabada."
Beats: connections, systems, or hands-on install are three different answers / most people buy the wrong one / reply in one sentence and I'll point you.
Send: T+72h after approval, unpaid.

**5. E02 — choose your week**
EN: "Meet the builders, understand their systems, or work on your own?"
ES: "¿Conocer a los builders, entender sus sistemas o trabajar en el tuyo?"
Beats: Thursday you meet people / Friday you understand what they built / Saturday you work on your own machine, sold separately.
Send: T+1h after E01.

**6. M22 — T-7, one problem**
EN: "Bring one problem. Not twenty ideas."
ES: "Trae un problema. No veinte ideas."
Beats: one workflow that eats your week / we put it on the table Thursday / write it down before you travel.
Send: T-7 (today is T-4, so this one is already late — use it as the T-4 note with M23 folded in).

**7. M23 — T-4, who you'll meet**
EN: "The room is the product. Let me tell you who is standing in it."
ES: "El salón es el producto. Déjame contarte quién va a estar ahí."
Beats: two or three builder descriptions in plain language / you will recognise your own problem inside someone else's build / arrive early, the hallway is where it happens.
Send: T-4.

**8. M25 — T-1, tomorrow, reply YES**
EN: "Tomorrow. One reply tells me you're coming."
ES: "Mañana. Una respuesta me dice que vienes."
Beats: doors and start time / reply YES / if you cannot make it, tell me now so the seat goes to someone who can.
Send: T-1, 10:00 COT.

**9. M26 — day-of, doors**
EN: "Doors in four hours. I'm setting up the room right now."
ES: "Abrimos en cuatro horas. Estoy montando el salón ahora."
Beats: what is already on the tables / come early / reply if you are on the way.
Send: 14:00 COT Thursday.

**10. M32 — thanks + Saturday bridge** *(the example Carlos gave)*
EN: "Thank you for last night. You were in the room — now let's use it."
ES: "Gracias por anoche. Estuviste en el salón — ahora usémoslo."
Beats: pick one person from last night and message them today / Saturday is the hands-on day, separate from the pass / reply and I'll send the details.
Send: next morning, 09:00 COT.

**11. M29 — Thu night → Friday bridge**
EN: "You met them last night. Today you find out how they actually built it."
ES: "Anoche los conociste. Hoy vas a ver cómo lo construyeron de verdad."
Beats: last night was people / today is systems / bring the question you did not get to ask.
Send: Thu 23:00 COT.

**12. M30 — Friday → Install Day bridge**
EN: "You understand it now. Saturday is where you install it."
ES: "Ya lo entiendes. El sábado es donde lo instalas."
Beats: Friday is understanding / Saturday is your own setup, with Dallion / separate from the pass, limited seats.
Send: Fri 12:00 COT.

### BATCH 2 — same session or before Thursday

**13. E05 — Friday or Install Day**
EN: "Do you want to understand the system, or work on your own setup?"
ES: "¿Quieres entender el sistema o trabajar en tu propia configuración?"
Beats: Friday answers / Saturday builds / one is included in the pass, one is not.

**14. E06 — not in Medellín (VOICE+TEXT)**
EN: "Not in Medellín? That doesn't mean you miss the conversation."
ES: "¿No estás en Medellín? Eso no significa que te pierdas la conversación."
Beats: Thursday and Friday are streamed / pick the access that fits / Saturday is in person only.

**15. E04 — Friday story**
EN: "A demo shows you what works. Who shows you what went wrong?"
ES: "Una demo te muestra lo que funciona. ¿Quién te cuenta lo que salió mal?"
Beats: beyond the polished demo / decisions and mistakes / Friday.

**16. M40 — silent applicant**
EN: "You applied and then it went quiet. That's usually a sign, not a mistake."
ES: "Aplicaste y después se quedó en silencio. Normalmente eso es una señal, no un error."
Beats: name the two usual reasons (timing, doubt) / the seat is not gone / one reply.

**17. M19 — checkout abandoned (VOICE+TEXT)**
EN: "You stopped at the last step. Something didn't feel right."
ES: "Te quedaste en el último paso. Algo no te cerró."
Beats: I'm not chasing you / name the doubt: money, time or fit / I answer it in one message.

**18. M34 — membership invitation**
EN: "The event ends. The room doesn't have to."
ES: "El evento termina. El salón no tiene que terminar."
Beats: weekly builder sessions / what members actually do together / reply for the link.

**19. M35 — member welcome**
EN: "You're in. Before you open anything, decide what you want to fix."
ES: "Ya estás dentro. Antes de abrir nada, decide qué quieres arreglar."
Beats: one problem / one session / introduce yourself.

**20. M36 — week-1 check-in**
EN: "One week in. What did you actually try?"
ES: "Una semana dentro. ¿Qué probaste de verdad?"
Beats: the one thing you changed / where you got stuck / reply with either.

**21. M38 — cancel-save**
EN: "Before you cancel, tell me what stopped working."
ES: "Antes de cancelar, dime qué dejó de funcionar."
Beats: sessions, time, or fit / I'd rather fix it than win you back later / one reply.

**22. M31 — no-show recovery**
EN: "You didn't make it tonight. Here's the part you can still use."
ES: "No pudiste venir. Esto es lo que todavía puedes usar."
Beats: one line on what happened / what is still available to you / one action this week.

**23. E14 / E16 — thanks and feedback**
E14 EN: "The event's over. What are you going to do with what you learned?" / ES: "El evento terminó. ¿Qué vas a hacer con lo que aprendiste?"
E16 EN: "What should we do again, and what should we never do again?" / ES: "¿Qué deberíamos repetir y qué no deberíamos volver a hacer?"

### TEXT ONLY (do not record)
E08 application received · E10 purchase confirmed · E11 invite a friend · E12 Install Day prep checklist · E13 arrival instructions · E15 recordings access · M20 payment failed · M21 deposit→balance · M24 T-2 logistics · M28 livestream link (voice optional add-on: "we go live in thirty minutes", text carries the link) · M33 recording access · M37 renewal (voice + receipt) · E03 member orientation (voice + text).

---

## 5. Jeff Walker structure applied (compressed to a 4-day window)

| PLF beat | Here | Notes |
|---|---|---|
| Pre-pre-launch (anticipation) | promos already filmed | do not re-shoot |
| PLC 1 — opportunity | "what this room is" | done |
| PLC 2 — transformation | "what people built after" | needs real examples only |
| PLC 3 — ownership | "who this is for" | done |
| Open cart | applications open | approval is the scarcity, and it is real |
| Mid-launch objections | M18, E09, M19 | the three notes that recover the most revenue |
| Cart close | M25 T-1 + M26 day-of | true capacity only, never fake |
| Experience | M29, M30 | sell the next day from inside the room |
| Post-launch | M32, M34, M39 | thanks → membership → referral |

The sequence itself is the "sideways sales letter": each voice note is one beat, no link, and the next note pays off the last one. Nobody has to click to keep receiving the story.

## 6. Show-rate ladder (structure, fill counts at send time)

T-7 anticipation (M22) → T-4 room (M23) → T-2 logistics text (M24) → T-1 reply-YES (M25) → day-of doors (M26) → +1h "we started" (text) → next morning no-show recovery (M31) + thanks (M32).
Every reminder asks for one micro-reply. A reminder with no reply request is a broadcast.

## 7. WhatsApp mechanics — what is actually true

- From Carlos's own number, a voice note is **sent, not tracked**. There is no per-note play receipt on a personal WhatsApp account. What is trackable: that it was sent (log it), any reply, and the next action (page view, checkout, RSVP, attendance).
- Tracking plays requires WhatsApp Business API: approved templates for business-initiated messages, a 24-hour session window, and a provider. That is a build decision, not a filming decision.
- Voice notes carry no links. The link always rides in the adjacent text message. Never read a URL aloud.

## 8. JourneyOS tracking contract (consistent with FullJourney doctrine)

Two layers, never mixed:

**ENRICH_ONLY (internal, never emitted as outcomes)**
`touch_sent {touch_id, stage, craft, lang, template_version, sent_at, channel}`
`touch_replied {touch_id, replied_at, reply_class}`
`touch_next_action {touch_id, action, at}`

**EMIT (canonical, joinable to revenue)**
`application_submitted`, `approved`, `checkout_started`, `purchase`, `attendance_confirmed`, `attended`, `no_show`, `recording_access`, `membership_started`, `activation_completed`, `next_offer_accepted`, `renewal_succeeded`, `renewal_failed`, `cancel_saved`, `reactivated`.

Rule: only the second list is a business outcome. `touch_*` rows are the attribution key that answers "which note moved which purchase" — they never postback. This matches the frozen FullJourney rule (`postback_eligible: false`, DARK wiring).

## 9. Members Admin status

Staged, **not live**: `voice-journey-admin.json` (39 items with stage, verdict, send window, status `not_recorded`, owner, tracking keys). Rendering it inside `members.theaihub.vip` admin needs one additive route/worker deploy and a named GO. Until then the list lives in this file and the JSON, and status is updated there.

## 10. Files

- `journeyos/voice-journey-board.json` — 39 candidates × 20 seats, raw ratings
- `journeyos/voice-journey-report.txt` — harness output (mean, sd, floor, per-seat picks, matrix)
- `journeyos/voice-journey-verdicts.json` — verdict per item + voice-fit and leverage scores
- `journeyos/voice-journey-admin.json` — the admin manifest
- `journeyos/build_voice_board.py`, `verdict_voice.py`, `admin_manifest.py` — reproducible generators
