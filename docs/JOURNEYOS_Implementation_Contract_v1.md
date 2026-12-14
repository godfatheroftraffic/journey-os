# AmplifAI JourneyOS — Implementation Contract v1

**Source:** Google Drive — JourneyOS SRD folder
**Last Modified:** 2026-04-25
**GitHub Destination:** journeyos/docs/

---

## Purpose

This document is the implementation contract beneath the JourneyOS Master SRD. The SRD defines architecture. This contract defines canonical schemas, interface contracts, state machines, endpoint contracts, build order, and validation requirements. An AI build system can implement JourneyOS from this document with minimal ambiguity.

---

## Implementation Principles

1. Nothing hardcoded that belongs in config
2. Universal layers remain brand-agnostic
3. Brand facts only come from brand configs
4. Channel differences belong in channel configs
5. Orchestration belongs in workflow layer, not agent configs
6. Testing and diagnosis are core system layers, not optional utilities
7. Every artifact must be versionable
8. Runtime vendors are replaceable
9. Schemas are the source of structure
10. Chat is not memory — stored artifacts are source of truth
11. One agent serves unlimited brands. Brand facts via variables and KB only — never in the main prompt
12. Dynamic variables bridge the 350+ parameter intelligence system and the voice execution layer
13. All prices in voice prompts and voicemail scripts must be written as words (TTS compliance)
14. Custom functions target GHL webhooks currently → n8n endpoints when orchestration layer is built. Swap URL only — zero other changes
15. Platform temperature for sales agents: 0.4. Default 0.8 causes script drift and hallucination
16. Opening scripts are locked verbatim. No rewording without Carlos approval
17. Cross-brand failure patterns propagate to master-runtime.txt — a failure confirmed across 2+ brands is a universal patch

---

## Canonical Artifact Set (Minimum Deployable)

1. master-runtime.txt
2. agent-config.json
3. brand-config.json
4. knowledge-base.json
5. channel-config.json
6. diagnosis-schema.json
7. checkout-config.json (if checkout involved)
8. deployment-instructions.txt
9. version-manifest.json
10. platform-settings-config.json
11. demo-agent-config.json
12. channel-adapter-config.json
13. transfer-targets.json
14. partnership-proposal.docx

---

## Canonical Schema — Agent Config

```json
{
  "agent_id": "string",
  "agent_name": "string",
  "journey_stage": "string",
  "primary_goal": "string",
  "frame": {"name": "string", "description": "string"},
  "openings": [{"opening_id": "string", "use_case": "string", "script": "string"}],
  "discovery": {"questions": ["string"], "branch_rules": [{"if": "string", "then": "string"}]},
  "mirror_system": {"required": true, "pattern": ["mirror", "validate", "pause", "respond", "advance"]},
  "objection_map": [{"objection_id": "string", "category": "string", "signals": ["string"], "response_logic": ["string"], "reclose": "string"}],
  "belief_stack": ["understanding", "logic", "trust", "ease", "value", "action"],
  "conversation_states": ["open", "discovery", "mirror_align", "belief_rebuild", "value_delivery", "preclose", "close", "live_completion", "confirmation", "support_redirect"],
  "close_system": {"primary_cta": "string", "secondary_cta": "string", "checkout_control_rules": ["string"]},
  "link_recovery": {"first_retry": "string", "second_retry": "string", "fallback_path": "string"},
  "support_redirect": {"triggers": ["string"], "action": "string"},
  "hard_rules": ["string"],
  "version": "string"
}
```

---

## Canonical Schema — Dynamic Variables

```json
{
  "call_trigger_variables": {
    "lead_context": {
      "first_name": "string",
      "awareness_level": "string",
      "primary_concern": "string",
      "past_attempt": "yes | no",
      "product_interest": "string",
      "archetype": "string",
      "funnel_source": "string"
    },
    "intelligence_context": {
      "aps_score": "string (0-100)",
      "funnel_step": "step_0 | step_1 | step_2 | step_3"
    },
    "journey_context": {
      "call_reason": "string",
      "voicemail_cta": "string",
      "journey_stage": "string",
      "customer_status": "new | active | lapsed | cancelled"
    },
    "brand_context": {
      "brand_name": "string",
      "agent_name": "string",
      "offer_bonus": "string",
      "price_daily": "string — written as words for TTS",
      "price_monthly": "string — written as words for TTS",
      "plan_name": "string",
      "checkout_url": "string"
    }
  }
}
```

---

## Omnichannel Channel Map

Confirmed native channels: Voice call, SMS, WhatsApp, Instagram DM, Telegram, TikTok, Facebook Messenger, Web chat, Voicemail drop, Email

**Channel Adapter Rule:** Same prompt, KB, and variables power every channel. Channel-specific behavior defined in channel-config. n8n determines which channel fires based on contact state, APS score, and call outcome.

---

## Call Trigger Interface

```
POST /outbound/trigger
{
  "agent_id": "string (required)",
  "to_number": "string (E.164, required)",
  "from_phone_number_id": "string | null",
  "ghl_contact_id": "string | null",
  "dynamic_variables": { ...all variables from schema above }
}
```

**APS Routing Logic:**
- aps_score >= 70: fire trigger immediately
- aps_score 50-69: queue within 2 hours
- aps_score < 50: SMS/email only, no call

---

## Supabase Tables (4 required)

1. `voice_call_analyses` — per-call scores, failures, transcripts, recommendations
2. `voice_failure_patterns` — aggregated failure tracking by type, severity, status
3. `voice_agent_versions` — deployment history, scores before/after
4. `voice_knowledge_updates` — KB update log, approval trail

All tables partitioned by `brand_id` — no cross-brand data bleed.

---

## Journey State Map

1. Ad Exposure → 2. Funnel Entry → 3. Qualification → 4. Consideration → 5. Abandoned Checkout → 6. Conversion → 7. Onboarding → 8. Active Customer → 9. Retention Risk → 10. Winback → 11. Support Escalation

---

## Conversation State Map

open → discovery → mirror_align → belief_rebuild → value_delivery → preclose → close → live_completion → confirmation → support_redirect

---

## Task Graph / Build Order

**Phase 1 — Core Foundation:**
1. Create folder structure (GitHub voice-apps directory)
2. Define canonical schemas
3. Build platform agent with universal prompt — zero brand facts
4. Define all 20 dynamic variables in platform agent config
5. Upload brand-config.json and knowledge-base.json to KB
6. Set voice settings: temperature 0.4, AMD on, contact intelligence on
7. Validate with text test mode — all 12 80/20 scenarios must pass before live calls

**Phase 1A — CRM Custom Functions (parallel):**
- Create CRM webhook receivers for 5 core functions
- Configure post-call webhook → CRM receiver URL
- Configure transfer targets + whisper enabled
- DO NOT enable create_opportunity or trigger_workflow until Dan confirms stable

**Phase 2 — Testing Engine**
**Phase 3 — Channel Architecture**
**Phase 4 — Orchestration Integration**
**Phase 5 — Memory / Signals**
**Phase 6 — Operator Layer**

---

## Self-Selling Demo Workflow

1. Prospect expresses interest
2. POST /agents/wizard/import-website with prospect's URL
3. Platform scrapes site → extracts business name, services, pricing, FAQs
4. Demo agent configured with prospect's own brand context
5. Demo fires — prospect speaks to agent that knows their business
6. Close on the call

---

## Team Responsibility Model

**Carlos / AmplifAI owns:** Platform account, all agent prompts, all KB files, dynamic variable definitions, GitHub version control, partnership terms

**CRM Team (Zac) owns:** CRM sub-account config, webhook receivers, workflow logic, tag schema, pipeline stages, SMS templates, telephony setup

---

## CRM Tag Schema

| Tag | Add When | Remove When |
|-----|----------|-------------|
| in-sales-call | Call starts | Call ends |
| converted | mark_converted fires | Never |
| existing-customer | existing_customer_detected fires | Never |
| nurture-sequence | APS < 50 or 3 failed attempts | On re-engagement |
| callback-requested | schedule_callback fires | After callback |
| pending-review | Post-call webhook fires | After review |
