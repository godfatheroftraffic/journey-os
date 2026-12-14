"""Lead gate — validate the lead BEFORE follow-up (Anura's rule).

We own the follow-up (Journey OS calls/SMS). Every lead is gated before we spend
a call or a text: blocked leads, no-consent leads, and junk (unengaged) leads are
skipped. This saves follow-up spend AND cuts TCPA / health-compliance risk — a
fake or unconsenting lead must never be contacted.

Pure, deterministic, digests-only.
"""

from __future__ import annotations

from dataclasses import dataclass

CALL = "CALL"
SKIP = "SKIP"


@dataclass(frozen=True)
class LeadDecision:
    action: str    # CALL | SKIP
    reason: str = ""

    def as_dict(self) -> dict:
        return {"action": self.action, "reason": self.reason}


def lead_decision(*, blocked: bool, consent_ok: bool, engaged: bool) -> LeadDecision:
    """Decide whether a lead is worth a call/text.

    blocked: junk gate (blocklist/sivt) · consent_ok: provable consent ·
    engaged: real engagement (EPS above the junk threshold — time on page /
    scroll), i.e. a human showing intent, not an accidental or bot click.
    """
    if blocked:
        return LeadDecision(SKIP, "blocked")
    if not consent_ok:
        return LeadDecision(SKIP, "no_consent")
    if not engaged:
        return LeadDecision(SKIP, "junk_lead")
    return LeadDecision(CALL)
