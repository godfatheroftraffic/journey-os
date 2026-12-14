#!/usr/bin/env python3
"""Apply the explicit voice/text verdict rule to the scored board and emit the map."""
import json

b = json.load(open("/root/amplifai-vault/journeyos/voice-journey-board.json"))
labels = json.load(open("/root/amplifai-vault/journeyos/voice-journey-labels.json"))["labels"]
C = b["candidates"]

STAGE = {
    "E07": "1 Discover/apply", "M40": "1 Discover/apply", "E08": "1 Discover/apply",
    "E01": "2 Approved", "M17": "2 Approved", "M18": "2 Approved", "E09": "2 Approved",
    "E02": "3 Choose/buy", "M19": "3 Choose/buy", "M20": "3 Choose/buy",
    "E05": "3 Choose/buy", "E06": "3 Choose/buy", "E10": "3 Choose/buy",
    "M21": "3 Choose/buy", "E11": "3 Choose/buy",
    "M22": "4 Anticipation", "M23": "4 Anticipation", "M24": "4 Anticipation",
    "M25": "4 Anticipation", "M26": "4 Anticipation", "E12": "4 Anticipation",
    "E13": "4 Anticipation", "M28": "4 Anticipation",
    "M29": "5 Event days", "M30": "5 Event days", "E04": "5 Event days",
    "M31": "6 After", "M32": "6 After", "E14": "6 After", "E15": "6 After",
    "M33": "6 After", "E16": "6 After", "M34": "6 After", "M39": "6 After",
    "M35": "7 Member", "E03": "7 Member", "M36": "7 Member", "M37": "7 Member",
    "M38": "7 Member",
}

def verdict(a):
    wd, lg, pf, bf = a["wd"], a["lg"], a["pf"], a["bf"]
    if lg >= 9 or pf <= 3:
        return "TEXT"
    if wd >= 9 and pf >= 6 and lg <= 6:
        return "VOICE"
    if wd >= 7:
        return "VOICE+TEXT"
    return "TEXT"

rows = []
for cid, a in C.items():
    rows.append({
        "id": cid, "label": labels[cid], "stage": STAGE.get(cid, "?"),
        "verdict": verdict(a),
        "voice_fit": round((a["wd"] + a["bf"] + a["pf"] - a["lg"]) / 3, 1),
        "leverage": round((a["sl"] * 2 + a["an"] + a["ml"] + a["wd"]) / 5, 1),
        "a": a,
    })

rows.sort(key=lambda r: (r["stage"], -r["leverage"]))
for r in rows:
    print("%s %-6s %-38s %-12s vf=%4.1f lev=%4.1f" % (
        r["stage"][:1], r["id"], r["label"], r["verdict"], r["voice_fit"], r["leverage"]))

json.dump(rows, open("/root/amplifai-vault/journeyos/voice-journey-verdicts.json", "w"), indent=1)
print("\ncounts:", {v: sum(1 for r in rows if r["verdict"] == v) for v in ["VOICE", "VOICE+TEXT", "TEXT"]})
