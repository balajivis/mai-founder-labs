# -*- coding: utf-8 -*-
"""Who used the product? Read the request lines out of the trace file.

    python labs/sessions.py                     reads traces.jsonl in this repo
    python labs/sessions.py path/to/traces.jsonl    a copy from the box your product runs on

One row per visitor per day: when, who, how they reached it, how many requests,
and what they asked first. Eval runs and self-tests are left out.

This is evidence for the iteration log and for the Shipped receipt, and it has
a limit. A visitor id is a random string kept in one browser. The file cannot
know who the person was, or whether you were in the room. You and your pair
decide that. It only shows that the product was used, when, and for what.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rich.markup import escape   # noqa: E402
from rich.table import Table     # noqa: E402

from _kit import say, trace_file  # noqa: E402

NOT_USE = ("eval", "selftest")    # sources that are you testing, not someone using


def sessions(path: Path) -> list[dict]:
    """Group request lines by (day, visitor or source). Pure: the self-check below feeds it a list."""
    groups: dict[tuple, dict] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        if r.get("kind") != "request" or r.get("source") in NOT_USE or r.get("visitor") == "eval":
            continue
        who = r.get("visitor") or r.get("source") or "unknown"
        g = groups.setdefault((r["ts"][:10], who), {"day": r["ts"][:10], "who": who, "via": r.get("source", ""),
                                                    "first_at": r["ts"][11:16], "requests": 0, "tokens": 0,
                                                    "held": 0, "first_input": r.get("input", "")})
        g["requests"] += 1
        g["tokens"] += (r.get("tokens_in") or 0) + (r.get("tokens_out") or 0)
        g["held"] += sum(1 for s in r.get("steps", []) if s.endswith(":held"))
    return list(groups.values())


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else trace_file()
    if not path.exists():
        say(f"No trace file at {path}. Nobody has used the product from this folder yet.")
        return 0
    rows = sessions(path)
    if not rows:
        say("The trace file has no requests from the page, the webhook or the terminal yet.")
        return 0
    t = Table(title=f"sessions in {path.name}  (times are UTC)", title_justify="left")
    for col in ("day", "at", "visitor", "via", "asks", "held", "tokens", "first ask"):
        t.add_column(col)
    for g in rows:
        t.add_row(g["day"], g["first_at"], g["who"], g["via"], str(g["requests"]), str(g["held"]), f"{g['tokens']:,}",
                  escape(g["first_input"][:70]))
    say(t)
    say("[dim]A row is a session of use. Whether it was someone who is not you, without you in the room, "
        "is for you and your pair to say.[/dim]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
