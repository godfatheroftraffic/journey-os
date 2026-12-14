#!/usr/bin/env python3
"""Emit the members-admin manifest for the voice-journey list (no drift: reads verdicts.json)."""
import json
from datetime import datetime, timezone

rows = json.load(open("/root/amplifai-vault/journeyos/voice-journey-verdicts.json"))

WHEN = {
    "E07": "On inbound first contact, before the application link",
    "M40": "T+48h after application if no purchase and no reply",
    "E08": "Immediately on submit (auto)",
    "E01": "Within 1h of approval",
    "M17": "T+24h after approval if no purchase",
    "M18": "T-5 before event, approved + unpaid only",
    "E09": "T+72h after approval if no purchase",
    "E02": "T+1h after E01, approved only",
    "M19": "T+2h after checkout abandoned",
    "M20": "Immediately on failed/expired payment",
    "E05": "T-6, buyers + approved",
    "E06": "T-6, non-Medellin segment only",
    "E10": "Immediately on paid (auto)",
    "M21": "Immediately on Install Day deposit received",
    "E11": "T-5, paid + approved",
    "M22": "T-7",
    "M23": "T-4",
    "M24": "T-2",
    "M25": "T-1, 10:00 COT",
    "M26": "Event day, 14:00 COT",
    "E12": "T-2, Install Day buyers only",
    "E13": "T-1, all attendees (TEXT ONLY)",
    "M28": "T-30min before livestream",
    "M29": "Thu 23:00 COT, in-room + remote",
    "M30": "Fri 12:00 COT, in-room",
    "E04": "T-3",
    "M31": "Event night +3h, no-show only",
    "M32": "Event night +12h (next morning)",
    "E14": "Event night +20h",
    "E15": "When recordings are live",
    "M33": "Recording access day, buyers",
    "E16": "T+48h after event",
    "M34": "T+72h after event, attendees without membership",
    "M39": "T+14d, members with 2+ sessions attended",
    "M35": "Within 24h of membership start",
    "E03": "Members day 1",
    "M36": "Members day 7",
    "M37": "T-3 before weekly renewal",
    "M38": "Within 1h of cancel intent / failed renewal",
}

MANIFEST = {
    "schema": "aihub.voice-journey.v1",
    "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "source": "journeyos/voice-journey-board.json (39 candidates x 20 modeled seats)",
    "panel_note": "Scores are one AI applying 20 named journey-marketing lenses. Not human endorsements, not conversion-tested.",
    "event": {"name": "AI Week Medellin", "thu": "2026-11-12", "fri": "2026-11-13", "sat": "2026-11-14"},
    "rules": [
        "Voice = 20-45s, one idea, name in first 3s, no prices, no private address, no link spoken.",
        "Every VOICE+TEXT note ships with a text version carrying the link/checklist.",
        "TEXT ONLY where detail, address, receipt or payment link is the payload.",
        "Approval, payment and attendance claims must be true at send time; consent before public use of feedback.",
    ],
    "items": [],
}

for r in sorted(rows, key=lambda x: (x["stage"], x["id"])):
    MANIFEST["items"].append({
        "id": r["id"],
        "label": r["label"],
        "stage": r["stage"],
        "verdict": r["verdict"],
        "send_when": WHEN.get(r["id"], "TBD"),
        "voice_fit": r["voice_fit"],
        "leverage": r["leverage"],
        "status": "not_recorded",
        "langs": ["en", "es"],
        "owner": "Carlos",
        "track": {"sent": "touch_sent", "replied": "touch_replied", "join_key": "touch_id"},
    })

out = "/root/amplifai-vault/journeyos/voice-journey-admin.json"
json.dump(MANIFEST, open(out, "w"), indent=1, ensure_ascii=False)
print(out, len(MANIFEST["items"]), "items")
print({v: sum(1 for i in MANIFEST["items"] if i["verdict"] == v) for v in ("VOICE", "VOICE+TEXT", "TEXT")})
