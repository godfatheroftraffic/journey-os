# AmplifAI JourneyOS — Master README
**Version:** 1.0
**Last Updated:** April 29, 2026
**Purpose:** Complete context for any AI or developer joining this project. Read this first.

---

## WHAT IS JOURNEYOS

JourneyOS is AmplifAI's autonomous compounding intelligence engine. It converts leads across any vertical using AI voice agents, text agents, and omnichannel follow-up — all powered by a proprietary intelligence layer that gets smarter with every call.

**The moat:** The intelligence — prompts, knowledge bases, scoring system, objection data — is owned by AmplifAI and lives in GitHub. The infrastructure (LeadLock for voice, n8n for automation, Supabase for data) is interchangeable. The intelligence is not.

---

## CURRENT LIVE STATUS (April 29, 2026)

**Brand 1: CoreAge RX (WLMD / Justin)**
- Agent: Sofia — Lead Recovery — Grok Voice Think Fast 1.0 / Eve voice
- Status: Tested and ready. Pending SMS number activation from Dan.
- Agent ID: `0d79557d-b535-4018-9fd9-e8d5f975fc5c`
- Test score: 80+ adjusted (test mode artifacts removed)

**Brand 2: PrideRx (John)**
- Agent: Sofia — Lead Recovery — Grok / Eve voice
- Status: Fully configured. Tested 13/13 pass. Pending GHL workflow.
- 1,559 leads waiting. 38 new leads/day. All SMS-enabled.

---

## TECH STACK

```
ACQUISITION LAYER:
Ad → Keitaro → Echo Landing Page (350+ params) → TypeBot → GHL

INTELLIGENCE LAYER (AmplifAI owns):
GitHub → brand-config.json → system prompts → KB files → n8n

VOICE LAYER:
GHL webhook → n8n → LeadLock API → Sofia (Grok Voice Think Fast)
→ Post-call webhook → n8n → Supabase → ReplyOps scoring

TEXT LAYER:
LeadLock Text Assistant → SMS/WhatsApp/Instagram

MCP LAYER (planned):
Sofia → LeadLock → remote MCP → mcp.amplifai.systems → n8n
```

---

## 4-LAYER SYSTEM ARCHITECTURE

**Layer 1 — Traffic:** Ad → AdKernel DSP → Keitaro (bot filtering, geo/device routing, A/B splits)

**Layer 2 — Qualification (TypeBot):** Captures name/email/phone + goals/objections/timeline. Detects archetype. Computes motivation_type, belief_barrier, aps_score. If APS ≥ 70 → Sofia calls in 10-15 min.

**Layer 3 — Close (Sofia):** n8n waits 10-15 min (give them time to buy themselves). If no purchase → Sofia dials with full TypeBot fingerprint. Gets verbal yes → SMS fires immediately. Stays on call until purchase confirmed.

**Layer 4 — Channels (14-day follow-up if not closed):**
- Day 0: Sofia call attempt
- Day 1: WhatsApp (references their goal from TypeBot)
- Day 2: TypeBot re-engagement SMS (new angle based on objection)
- Day 3: Sofia calls again (opens with their exact objection)
- Day 7: DSP retargeting (creative matches objection class)
- Day 14: Final Sofia call (loss aversion + deadline frame)

---

## 5-LAYER INTELLIGENCE ARCHITECTURE

| Layer | File | Contains |
|-------|------|---------|
| 1 — Universal Prompt | `agents/glp1/lead_recovery/prompt.md` | Behavior rules, mirror system, zero brand facts |
| 2 — Brand Config | `brands/{brand}/brand-config.json` | Dynamic variables: brand_name, checkout_url, pricing, offer |
| 3 — Vertical KB | `vertical_zepbound/knowledge.json` | How medication works, FDA/regulatory context, program structure |
| 4 — Vertical FAQs | `vertical_zepbound/faqs.csv` | Shared Q&A with `{{variables}}` for cross-brand use |
| 5 — Brand FAQs | `brands/{brand}/brand-faqs.csv` | Brand-specific: shipping, cancellation, compliance rules |

**Critical rule (Munger inversion):** Never mix brand-specific facts into vertical KB. Never put medical content in any KB. If answer = "route to provider" → not in the KB.

---

## DYNAMIC VARIABLE INJECTION

n8n reads brand config → builds outbound call payload → passes to LeadLock API.

**Brand variables (same per brand):**
`{{brand_name}}`, `{{checkout_url}}`

**Lead intelligence variables (unique per lead from GHL/TypeBot):**
`{{first_name}}`, `{{awareness_level}}`, `{{motivation_type}}`, `{{pain_primary}}`, `{{desire_primary}}`, `{{aps_score}}`, `{{archetype}}`, `{{belief_barrier}}`, `{{objection_class}}`, `{{product}}`

**Canonical variable name:** `awareness_level` (NOT awareness_stage)

---

## EPS / APS PREDICTIVE SCORING

**EPS (Estimated Predictive Score):** Assigned at ad level. Based on historical conversion data for archetype + angle + channel.

**APS (Actual Predictive Score):** Starts at EPS. Updates in real time:
- Scroll >75%: +5 | Time on page >30s: +10 | CTA click: +15
- TypeBot completed: +30 | Email verified: +15 | Phone verified: +15
- Exit intent: -5

**Routing:** APS ≥ 70 AND no purchase → Sofia dials immediately (10-15 min wait)

---

## TYPEBOT → SOFIA CONTEXT INJECTION EXAMPLE

```
Sofia receives before speaking word one:

context: {
  first_name: "Marcus",
  awareness_level: "solution_aware",
  motivation_type: "pain",
  pain_primary: "tried keto didn't last",
  desire_primary: "lose 40 lbs before summer",
  aps_score: "82",
  archetype: "skeptic",
  belief_barrier: "won't work for me",
  objection_class: "trust"
}

Sofia opens: "Hey Marcus — I know you mentioned losing weight before
summer and that you've tried keto without lasting results..."

Not a cold call. A continuation.
```

---

## THREE SOFIA VARIANTS

1. **Sofia Acquisition** (LIVE) — closes first purchase. Trigger: APS ≥ 70 + no purchase.
2. **Sofia Retention** (Phase 2) — prevents churn before rebill. Trigger: Day 25.
3. **Sofia Upsell** (Phase 3) — presents next tier. Trigger: Day 45 after results.

---

## CANONICAL NAMING RULES

- Variable: `awareness_level` (NOT awareness_stage)
- Agent names: `Sofia - {Brand} - Lead Recovery - Grok`
- Opening variants status: `control` / `testing` / `retired` (NOT champion)
- KB types: brand = brand-specific. vertical = shared science layer.

---

## IMMEDIATE PRIORITY STACK

| # | Task | Owner | Status |
|---|------|-------|--------|
| 1 | Dan activate SMS number for CoreAge RX | Dan | Pending |
| 2 | Create GHL tags for both brands | Zac | Pending |
| 3 | Confirm CoreAge RX live checkout URL | Zac | Pending |
| 4 | Configure post-call webhook → n8n | Zac | Pending |
| 5 | Set up PrideRx GHL workflow | Zac | Pending |
| 6 | Test live call on CoreAge RX leads | Carlos | Ready |
| 7 | Run PrideRx recovery campaign (1,559 leads) | Carlos | Ready after #5 |
| 8 | n8n email workflow (6 nodes + SendGrid) | Zac | Planned |
| 9 | MCP server build spec | Carlos/Dev | Planned |

---

## SUPABASE SCHEMA (REQUIRED TABLES)

Tables: `call_logs`, `objection_data`, `contact_intelligence`, `test_results`, `error_logs`

Row-level security: Enable on all tables. API keys in environment variables — never hardcoded.

---

## HIPAA / COMPLIANCE FLAGS

1. HIPAA BAA: request from Dan for LeadLock voice data handling
2. PHI stripping: n8n must strip before passing to non-BAA systems
3. Data flow documentation: written record of every system touching patient data
4. NMI fraud screening: flag high-risk orders before fulfillment

**Status:** All pending. Must resolve before scaling beyond test phase.

---

## THE PLATFORM PLAY (Top 20 Minds — Unanimous)

The vertical KB is the moat. Brand 2 starts with everything Brand 1 learned. Brand 10 starts with everything all 9 brands learned. In 12 months: the most complete GLP-1 AI sales knowledge base on the planet. The intelligence compounds with every brand, every call, every closed deal.

"This is AWS. Built for CoreAge RX. Every new GLP-1 brand gets full vertical intelligence on day one." — Bezos lens

"After 100 brands and 12 months, AmplifAI has conversion intelligence no competitor can buy, copy, or replicate." — Thiel lens

Do the work with one client better than anyone thought possible. Close CoreAge RX first. That case study closes the next 10. — Graham lens
