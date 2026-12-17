"""Fika Commons reference policy.

Decides what a reader may see from an Open Founder Record under the founder's
Founder Terms. Standard library only, so anyone can read and audit it.

The rules are checked in a fixed order, and the first rule that refuses wins:

1. the purpose must be a known use
2. the founder has not withdrawn access
3. the reader is not barred by the founder council
4. the terms have not expired
5. the founder allows this use
6. the reader is in the founder's audience
"""

from __future__ import annotations

import datetime as _dt
from dataclasses import dataclass, field

USES = ("read", "ai-input", "ai-train", "resale")
NEVER_ALLOWED = ("ai-train", "resale")


@dataclass(frozen=True)
class Decision:
    allowed: bool
    reason: str
    fields: list[str] = field(default_factory=list)


def decide(terms: dict, reader: str, purpose: str, today: _dt.date | None = None) -> Decision:
    """Return whether `reader` may use the record for `purpose`, and which fields."""
    today = today or _dt.datetime.now(_dt.timezone.utc).date()
    reader = (reader or "").strip().lower()
    purpose = (purpose or "read").strip().lower()

    if not reader:
        return Decision(False, "the reader did not say who they are")
    if purpose not in USES:
        return Decision(False, f"unknown purpose '{purpose}'")
    if terms.get("revoked"):
        return Decision(False, "the founder has withdrawn access")
    if reader in {r.lower() for r in terms.get("council_vetoed", [])}:
        return Decision(False, "this reader is barred by the founder council")

    try:
        expires = _dt.date.fromisoformat(terms["expires"])
    except (KeyError, TypeError, ValueError):
        return Decision(False, "the terms have no valid expiry date, so nothing is shared")
    if today > expires:
        return Decision(False, f"the terms expired on {expires.isoformat()}")

    # Training and resale are refused even if a terms file says otherwise.
    if purpose in NEVER_ALLOWED or terms.get("uses", {}).get(purpose) != "allowed":
        return Decision(False, f"the founder does not allow '{purpose}'")

    for entry in terms.get("audience", []):
        if entry.get("reader", "").lower() == reader:
            fields = list(entry.get("fields", []))
            if not fields:
                return Decision(False, "the founder shares no fields with this reader")
            return Decision(True, "allowed by the founder's terms", fields)
    return Decision(False, "this reader is not in the founder's audience")


def filter_record(record: dict, allowed_fields: list[str]) -> dict:
    """Return a copy of the record with only the claims the reader may see.

    Each claim keeps its id, so every answer can cite the claim it came from.
    Founders' personal details are never included.
    """
    everything = "*" in allowed_fields
    claims = [dict(c) for c in record.get("claims", []) if everything or c.get("field") in allowed_fields]
    return {
        "record_version": record["record_version"],
        "record_id": record["record_id"],
        "company": dict(record["company"]),
        "claims": claims,
        "cite_as": [f'{record["record_id"]}#{c["id"]}' for c in claims],
        "terms_url": record.get("terms_url"),
        "updated": record.get("updated"),
    }
