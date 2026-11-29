# -*- coding: utf-8 -*-
"""Lab 0 · Does it work?

Modern AI Pro · Level 5 · AI Founder · run this before class

Four checks, one command, and the fix printed next to anything that fails:

    1  Python and the install    the version, and the packages the kit imports
    2  The product               product/ loads: documents, chunks, tools and their risk tags
    3  The declared set          cases/ loads, and whether it is frozen
    4  Your key                  what .env loaded, then one tiny call

    python labs/lab_0_setup.py             all four
    python labs/lab_0_setup.py --offline   the first three. No key, no network.

Nothing here is a lesson. It exists because the worst moment to find a broken
laptop is the start of Lab 1.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parent.parent
ROWS: list[tuple[str, bool]] = []


def row(name: str, ok: bool, detail: str = "") -> bool:
    ROWS.append((name, ok))
    mark = "\033[32m✓\033[0m" if ok else "\033[31m✗\033[0m"
    print(f"  {mark} {name}" + (f"  ·  {detail}" if detail else ""))
    return ok


def check_python() -> bool:
    v = sys.version_info
    ok = row("Python 3.10 or newer", (v.major, v.minor) >= (3, 10), f"{v.major}.{v.minor}.{v.micro}"
             + ("" if (v.major, v.minor) >= (3, 10) else "  → install a newer Python from python.org"))
    missing = []
    for mod in ("openai", "dotenv", "rich"):
        try:
            __import__(mod)
        except ImportError:
            missing.append(mod)
    return row("packages installed", not missing, "openai · python-dotenv · rich" if not missing else
               f"missing {', '.join(missing)}  → activate the venv, then: pip install -r requirements.txt") and ok


def check_product() -> bool:
    try:
        from _agent import load_product, risk_of
        product = load_product()
    except Exception as e:  # noqa: BLE001 — the message is the diagnosis
        return row("product/ loads", False, f"{type(e).__name__}: {e}")
    idx = product.index
    ok = row("product/ loads", True, f"{product.name} · {len(idx.docs)} documents · {len(idx.chunks)} chunks")
    ok = row("the corpus is not empty", len(idx.docs) > 0, "" if idx.docs else "put .md or .txt files in product/corpus/") and ok
    for t in product.tools:
        tagged = t.get("risk") in ("read", "write", "destructive")
        ok = row(f"tool {t['name']}", tagged, f"risk: {risk_of(t)}" + ("" if tagged else
                 '  → no valid "risk" tag, so the gate treats it as destructive. Tag it on purpose.')) and ok
    return ok


def check_set() -> bool:
    try:
        from lab_2_measure import SetError, Where, load_set, read_frozen, set_hash
    except Exception as e:  # noqa: BLE001
        return row("cases/ loads", False, f"{type(e).__name__}: {e}")
    where = Where()
    try:
        metric, cases, safety = load_set(where)
    except SetError as e:
        return row("cases/ loads", False, str(e))
    ok = row("cases/ loads", True, f"{len(cases)} cases + {len(safety)} safety cases · run number: {metric['run_number']}")
    was = read_frozen(where)
    if was and was["sha256"] == set_hash(where):
        row("the set is frozen", True, f"at {was['sha256'][:12]}")
    else:
        # not a failure before Lab 2: you are meant to write your own cases first
        print("  · the set is not frozen yet. Before the first real run:  python labs/lab_2_measure.py --freeze")
    return ok


def check_key() -> bool:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    key = (os.environ.get("OPENAI_API_KEY", "") or os.environ.get("MAI_API_KEY", "")).strip()
    base = os.environ.get("OPENAI_BASE_URL", "").strip()
    if not key or key.startswith("paste-your"):
        return row("key in .env", False, "no key loaded  → cp .env.example .env, then paste your practice key. "
                   "It is in your welcome email; replace it on the Practice page at study.modernaipro.com/practice")
    kind = "a class key (mai_…)" if key.startswith("mai_") else "not a class key"
    shape = f"{kind}, {len(key)} characters"          # never print the key itself, not even part of it
    if key.startswith("mai_") and not base:
        return row("key and base URL travel together", False,
                   f"{shape}, but OPENAI_BASE_URL is empty  → restore that line from .env.example")
    if not key.startswith("mai_") and "modernaipro.com" in base:
        return row("key and base URL travel together", False,
                   f"{shape}, but OPENAI_BASE_URL points at the class proxy  → use your class key, or remove that line")
    row("key in .env", True, f"{shape} · base {base or '(the SDK default)'}")
    try:
        from openai import OpenAI
        os.environ["OPENAI_API_KEY"] = key
        model = os.environ.get("PRODUCT_MODEL", "").strip() or "mai"
        r = OpenAI().chat.completions.create(model=model, max_tokens=5,
                                             messages=[{"role": "user", "content": "Reply with the single word OK."}])
        return row("one call to the model", True, f"it said {(r.choices[0].message.content or '').strip()!r} · {r.usage.total_tokens} tokens")
    except Exception as e:  # noqa: BLE001 — the message is the diagnosis
        msg = str(e)
        hint = "  → check the key was pasted whole, and that the base URL line is present" if "401" in msg else ""
        return row("one call to the model", False, msg[:140] + hint)


def main() -> int:
    offline = "--offline" in sys.argv
    print("\nFounder kit · setup check\n")
    ok = check_python()
    if ok:
        ok = check_product() and ok
        ok = check_set() and ok
        if offline:
            print("  · key check skipped (--offline)")
        else:
            ok = check_key() and ok
    print()
    if ok:
        print("  \033[32mAll checks pass.\033[0m  Next: python labs/lab_1_spine.py --selftest\n")
        return 0
    failed = [n for n, good in ROWS if not good]
    print(f"  \033[31m{len(failed)} to fix:\033[0m " + " · ".join(failed))
    print("  Each line above says what to do. No key yet? Every lab also runs with --dry.\n")
    return 1


if __name__ == "__main__":
    sys.exit(main())
