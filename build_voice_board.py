#!/usr/bin/env python3
"""Build the 20-seat board for the AI Hub voice-journey review.

Attributes (all positively oriented, 0-10, rated from the message AS DESIGNED):
  wd = voice advantage   - does the message gain meaning from a human voice?
  sl = show/act leverage - does it move attendance, reply or purchase?
  an = anticipation      - does it build pull toward the next step/date?
  ml = monetization      - does it open the next paid step?
  lg = structured-detail fit - does it NEED a link, price table, address or checklist?
  pf = speak-safety      - is it safe to say out loud (no private address, no PII, no claims risk)?
  bf = brevity fit       - does it compress into 20-40 spoken seconds without losing the point?
"""
import json

ATTRS = ["wd", "sl", "an", "ml", "lg", "pf", "bf"]

# id, short label, [wd, sl, an, ml, lg, pf, bf]
C = [
    # ---- existing 16 (Capo list) ----
    ("E01", "VIP approved -> what next",        [10, 9, 9, 7, 5, 8, 9]),
    ("E02", "Choose your AI week",              [9, 8, 8, 8, 6, 9, 8]),
    ("E03", "Members area start here",          [7, 5, 5, 6, 8, 9, 6]),
    ("E04", "Friday / podcast day story",       [10, 6, 8, 6, 4, 9, 8]),
    ("E05", "Friday or Install Day",            [9, 7, 7, 9, 6, 8, 8]),
    ("E06", "Can't come to Medellin",           [9, 7, 6, 7, 7, 9, 7]),
    ("E07", "First contact -> apply",           [8, 8, 7, 7, 7, 9, 7]),
    ("E08", "Application received",             [6, 6, 6, 5, 8, 9, 6]),
    ("E09", "Unsure which option to buy",       [10, 9, 6, 9, 6, 8, 8]),
    ("E10", "Purchase confirmed",               [7, 5, 6, 6, 9, 7, 6]),
    ("E11", "Invite the right friend",          [6, 6, 5, 5, 8, 9, 6]),
    ("E12", "Install Day preparation",          [7, 8, 6, 6, 10, 6, 6]),
    ("E13", "Arrival instructions",             [2, 9, 5, 4, 10, 2, 4]),
    ("E14", "Thank you -> now do something",    [10, 7, 6, 7, 5, 9, 9]),
    ("E15", "Recordings -> take action",        [6, 6, 5, 7, 9, 9, 6]),
    ("E16", "Honest feedback",                  [10, 5, 4, 4, 6, 8, 8]),

    # ---- missing: application / approval / money ----
    ("M17", "Approved: seat held / expiry",     [9, 10, 8, 9, 7, 7, 8]),
    ("M18", "Approved, not bought (T-5)",       [10, 10, 8, 10, 5, 8, 8]),
    ("M19", "Checkout abandoned",               [9, 9, 6, 10, 7, 8, 7]),
    ("M20", "Payment failed / link expired",    [7, 7, 4, 9, 9, 9, 6]),
    ("M21", "Install deposit -> balance",       [6, 6, 5, 9, 10, 6, 5]),
    ("M40", "Silent applicant re-engage",       [9, 7, 6, 7, 5, 9, 8]),

    # ---- missing: anticipation + show rate ----
    ("M22", "T-7 one problem to bring",         [10, 8, 10, 7, 4, 9, 9]),
    ("M23", "T-4 who you'll meet",              [10, 8, 10, 7, 4, 9, 9]),
    ("M24", "T-2 logistics + what to bring",    [5, 9, 7, 5, 10, 5, 5]),
    ("M25", "T-1 tomorrow, reply YES",          [9, 10, 9, 6, 6, 9, 7]),
    ("M26", "Day-of doors (4h out)",            [9, 10, 8, 5, 6, 6, 6]),
    ("M28", "Livestream T-30 min",              [7, 9, 7, 5, 8, 8, 5]),
    ("M29", "Thu night -> Friday bridge",       [10, 9, 9, 8, 5, 9, 8]),
    ("M30", "Friday -> Install Day bridge",     [10, 9, 8, 10, 5, 8, 8]),

    # ---- missing: post-event monetization ----
    ("M31", "No-show recovery",                 [10, 8, 7, 8, 6, 8, 8]),
    ("M32", "Thanks + Saturday bridge",         [10, 9, 8, 9, 5, 9, 9]),
    ("M33", "Recordings access + one action",   [7, 7, 6, 8, 9, 9, 6]),
    ("M34", "Membership invitation post-event", [10, 9, 7, 10, 5, 8, 8]),

    # ---- missing: membership retention ----
    ("M35", "Member welcome (first 24h)",       [10, 8, 6, 6, 6, 9, 8]),
    ("M36", "Member week-1 check-in",           [10, 7, 5, 6, 4, 9, 9]),
    ("M37", "Renewal reminder / progress",      [8, 8, 6, 9, 6, 9, 7]),
    ("M38", "Cancel-save / win-back",           [10, 9, 6, 9, 4, 8, 8]),
    ("M39", "Referral ask (member benefit)",    [8, 7, 6, 8, 6, 9, 7]),
]

SEATS = [
    ("Jeff Walker - Product Launch Formula", {"wd": 3, "an": 3, "sl": 2, "ml": 1.5, "lg": 0.5, "pf": 0.5, "bf": 1}),
    ("Dean Jackson - 9-word / show-rate",     {"sl": 3, "wd": 2, "bf": 2.5, "lg": 0.5, "pf": 1, "an": 1.5, "ml": 1}),
    ("Russell Brunson - hook / epiphany",     {"wd": 3, "an": 2.5, "sl": 2, "bf": 1.5, "ml": 1, "lg": 0.5, "pf": 0.5}),
    ("Frank Kern - behavioral dynamic",       {"wd": 3, "sl": 2.5, "an": 2, "pf": 1, "bf": 1, "ml": 1, "lg": 0.5}),
    ("Dan Kennedy - direct response",         {"sl": 3, "ml": 2.5, "wd": 2, "bf": 1.5, "lg": 1, "pf": 1, "an": 1}),
    ("Jay Abraham - lifetime value ladder",   {"ml": 3, "sl": 2, "an": 2, "wd": 1.5, "lg": 1, "pf": 1, "bf": 0.5}),
    ("Alex Hormozi - offer / retention",      {"ml": 3, "sl": 2.5, "wd": 1.5, "bf": 1.5, "pf": 1, "an": 1, "lg": 0.5}),
    ("Eugene Schwartz - awareness stages",    {"wd": 3, "an": 2, "bf": 2, "sl": 1.5, "ml": 1, "pf": 0.5, "lg": 0.5}),
    ("Gary Halbert - personal letter",        {"wd": 3.5, "bf": 1.5, "sl": 2, "an": 1, "ml": 1, "pf": 0.5, "lg": 0.5}),
    ("Ben Settle - daily personality email",  {"wd": 3, "bf": 2, "an": 1.5, "sl": 1.5, "ml": 1, "pf": 0.5, "lg": 0.5}),
    ("Andre Chaperon - soap opera sequence",  {"an": 3, "wd": 3, "bf": 1.5, "sl": 1.5, "ml": 1, "pf": 0.5, "lg": 0.5}),
    ("Todd Brown - E5 big idea",              {"an": 3, "wd": 2, "ml": 2, "sl": 1.5, "bf": 1, "pf": 0.5, "lg": 0.5}),
    ("Stefan Georgi - RMBC short form",       {"bf": 3, "sl": 2.5, "wd": 2, "an": 1, "ml": 1, "pf": 0.5, "lg": 0.5}),
    ("Chet Holmes - education-based",         {"an": 2.5, "sl": 2.5, "wd": 2, "ml": 1.5, "bf": 1, "pf": 0.5, "lg": 0.5}),
    ("Robert Cialdini - commitment/reciprocity", {"sl": 2.5, "an": 2, "wd": 2, "pf": 1.5, "bf": 1, "ml": 1, "lg": 0.5}),
    ("Blair Warren - one-sentence persuasion",{"wd": 3, "an": 2.5, "bf": 1.5, "sl": 1.5, "ml": 1, "pf": 0.5, "lg": 0.5}),
    ("Nir Eyal - habit / trigger design",     {"sl": 3, "ml": 1.5, "wd": 1.5, "bf": 1.5, "an": 1, "pf": 1, "lg": 0.5}),
    ("Event show-rate operator (live events)", {"sl": 3.5, "lg": 2, "pf": 2, "wd": 1.5, "bf": 1.5, "an": 1, "ml": 1}),
    ("WhatsApp voice-note operator (LatAm)",  {"wd": 3.5, "bf": 2.5, "pf": 2, "sl": 1.5, "an": 1, "ml": 1, "lg": 0.5}),
    ("Compliance / claims auditor",           {"pf": 4, "lg": 3, "bf": 1, "sl": 1.5, "wd": 1, "an": 1, "ml": 0.5}),
]

board = {
    "attributes": ATTRS,
    "candidates": {cid: dict(zip(ATTRS, vals)) for cid, _label, vals in C},
    "seats": [{"name": n, "weights": w} for n, w in SEATS],
}
labels = {cid: label for cid, label, _ in C}
meta = {"labels": labels, "attrs": ATTRS}

with open("/root/amplifai-vault/journeyos/voice-journey-board.json", "w") as f:
    json.dump(board, f, indent=1)
with open("/root/amplifai-vault/journeyos/voice-journey-labels.json", "w") as f:
    json.dump(meta, f, indent=1)
print("candidates", len(board["candidates"]), "seats", len(board["seats"]))
