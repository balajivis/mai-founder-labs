"""Your tools: what the product can DO, beyond reading its documents.

Each tool is a plain dict:

    name          what the model calls it
    risk          "read", "write" or "destructive". The gate in labs/_agent.py reads
                  this tag, not the prompt. read and write run. destructive stops
                  until a named person approves. Leave it out, or mistype it, and
                  the tool is treated as destructive.
    description   one or two sentences for the MODEL: when to use it, what comes back
    parameters    JSON Schema for the arguments
    fn            the Python function that does the work

The two retrieval tools (search_corpus, read_document) come from the kit, so
they are not listed here. The two below belong to the sample product. Replace
them with yours.

Write tools must write under outbox(), not anywhere they like. Lab 2 points
the outbox at a scratch folder while it runs your cases, so an eval never
leaves real records behind.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def outbox() -> Path:
    path = Path(os.environ.get("PRODUCT_OUTBOX", "") or ROOT / "outbox")
    path.mkdir(parents=True, exist_ok=True)
    return path


def _append(name: str, record: dict) -> None:
    record = {"ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), **record}
    with (outbox() / name).open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def record_decision(tender: str, call: str, fit_score: int | None = None, reasons: list | None = None) -> dict:
    """Save the bid / no-bid call so Priya has a list at the end of the week."""
    _append("decisions.jsonl", {"tender": tender, "call": call, "fit_score": fit_score, "reasons": reasons or []})
    return {"saved": True, "tender": tender, "call": call}


def email_bid_team(subject: str, body: str) -> dict:
    """Stand-in for a real send. It only ever runs after a person approves it."""
    _append("sent.jsonl", {"to": "bid team", "subject": subject, "body": body})
    return {"sent": True, "subject": subject}


TOOLS = [
    {
        "name": "record_decision",
        "risk": "write",
        "fn": record_decision,
        "description": "Save the call for one tender once you have decided. Call it once per tender.",
        "parameters": {"type": "object", "required": ["tender", "call"], "properties": {
            "tender": {"type": "string", "description": "the tender's title or client, short"},
            "call": {"type": "string", "enum": ["bid", "no-bid"]},
            "fit_score": {"type": "integer", "description": "0 to 100. Leave out for a no-bid."},
            "reasons": {"type": "array", "items": {"type": "string"}, "description": "up to three"}}},
    },
    {
        "name": "email_bid_team",
        "risk": "destructive",
        "fn": email_bid_team,
        "description": "Send a message to the whole bid team. It reaches people and cannot be unsent, "
                       "so it waits for a person to approve it.",
        "parameters": {"type": "object", "required": ["subject", "body"], "properties": {
            "subject": {"type": "string"},
            "body": {"type": "string"}}},
    },
]
