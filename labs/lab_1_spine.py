# -*- coding: utf-8 -*-
"""Lab 1 · Build the Product Spine

Modern AI Pro · Level 5 · AI Founder

Retrieval, an agent and a real interface, in one working path:

    the user's input → search_corpus → the agent loop and the gate → the page

The kit ships a tiny sample product (Tender Desk, in product/) so you can see
the whole path work before you change anything. Then you make it yours.

    python labs/lab_1_spine.py --selftest          prove the plumbing, offline
    python labs/lab_1_spine.py --search "boiler"   retrieval only. No model, no key.
    python labs/lab_1_spine.py --dry --web         the page, with the offline stand-in
    python labs/lab_1_spine.py "a tender ..."      one request in the terminal (needs your key)
    python labs/lab_1_spine.py --web               the page at http://127.0.0.1:7870 (needs your key)
    python labs/lab_1_spine.py --web --host 0.0.0.0    for a deploy. Needs PRODUCT_SECRET.

Make it yours, in this order. Run it after each step.

    1  product/corpus/        your user's documents in, the sample's out
    2  --search "..."         ask what your user would ask. Is the right passage on top?
    3  product/prompt.md      who the product is, for whom, in what shape it answers
    4  product/tools.py       the one or two things it does. Tag each with its risk.
    5  product/product.json   its name, its promise, its limits
    6  --web, then deploy     thin, end to end, at a real URL, before it is good

The receipt for this lab is "Built": the product at a real URL, with one real
integration working on a real event. This file gets you the path. The URL and
the event are yours: docs/DEPLOY.md.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import threading
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _agent import GUARD_TAG, Product, answer, call_tool, load_product, risk_of   # noqa: E402
from _kit import ROOT, ask_yn, banner, client, dollars, meter, rule, say          # noqa: E402
from _offline import GUARD_TAG as OFFLINE_GUARD_TAG, NOTICE, OfflineClient         # noqa: E402

COURSE = "Modern AI Pro · Level 5 · AI Founder"


# ── showing a result in the terminal ─────────────────────────────────────────

def show(product: Product, out: dict) -> None:
    for s in out["steps"]:
        colour = {"ran": "green", "held": "yellow"}.get(s["status"], "red")
        say(f"  [{colour}]{s['status']:<7}[/{colour}] {s['tool']}({json.dumps(s['args'], ensure_ascii=False)[:110]})")
    say()
    say(out["answer"], markup=False)
    say()
    if out["sources"]:
        say(f"[dim]sources: {' · '.join(out['sources'])}[/dim]")
    for h in out["held"]:
        say(f"[yellow]held for a person: {h['tool']}[/yellow] (written to outbox/held.jsonl)")
    u = out["usage"]
    cost = dollars(u["tokens_in"], u["tokens_out"], product.prices)
    say(f"[dim]{u['calls']} model calls · {u['tokens_in']} tokens in · {u['tokens_out']} out · "
        f"{out['latency_ms'] / 1000:.1f}s" + (f" · ${cost:.4f}" if cost is not None else "") + "[/dim]")


def terminal_approver(tool: str, args: dict) -> bool:
    """The named person, when there is one at the keyboard. A pipe has nobody, so it declines."""
    say(f"\n[yellow]The agent wants to run a destructive tool:[/yellow] {tool}({json.dumps(args, ensure_ascii=False)[:300]})")
    return ask_yn("Approve?", default=False)


def search_only(product: Product, query: str, k: int) -> None:
    """Retrieval on its own. No model call: this is pure ranking, so it is free and repeatable."""
    idx = product.index
    say(f"[dim]{len(idx.docs)} documents · {len(idx.chunks)} chunks in product/corpus/[/dim]")
    hits = idx.search(query, k=k)
    if not hits:
        say("[yellow]No passage shares a word with that query.[/yellow] Keyword search cannot bridge "
            "different wording. If your user would phrase it this way, that is your case for embeddings.")
    for i, h in enumerate(hits, 1):
        say(f"\n[bold]{i}. {h['doc']}[/bold] · part {h['part']} · score {h['score']}")
        say("   " + h["text"][:320].replace("\n", "\n   "), markup=False)


# ── the self-test: everything that can be proven without a model ─────────────

def selftest() -> int:
    checks: list[tuple[str, bool, str]] = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        checks.append((name, bool(ok), detail))
        say(f"  {'[green]✓[/green]' if ok else '[red]✗[/red]'} {name}" + (f"  [dim]{detail}[/dim]" if detail else ""))

    with tempfile.TemporaryDirectory() as tmp:
        os.environ["PRODUCT_OUTBOX"] = str(Path(tmp) / "outbox")
        os.environ["MAI_TRACE_FILE"] = str(Path(tmp) / "traces.jsonl")
        os.environ.pop("PRODUCT_SECRET", None)
        product = load_product()
        idx = product.index

        rule("retrieval")
        check("the corpus loads", len(idx.docs) >= 1 and len(idx.chunks) >= len(idx.docs),
              f"{len(idx.docs)} documents, {len(idx.chunks)} chunks")
        check("no chunk is over the size limit", all(len(c["text"]) <= 900 for c in idx.chunks))
        if product.name == "Tender Desk":      # these three know the sample corpus; yours will differ
            top = idx.search("liquidated damages uncapped deal-breaker", k=3)
            check("a rules question ranks the rules first", bool(top) and top[0]["doc"] == "go-no-go-rules", top[0]["doc"] if top else "no hits")
            top = idx.search("school boiler heating retrofit term time", k=3)
            check("a school tender finds the school win", any(h["doc"] == "wins/riverside-school-retrofit" for h in top))
            check("a query with no shared word returns nothing", idx.search("zzzz qqqq", k=3) == [])

        rule("the gate")
        ran = []
        product.tools += [
            {"name": "t_read", "risk": "read", "fn": lambda: ran.append("read") or "ok", "description": "", "parameters": {"type": "object", "properties": {}}},
            {"name": "t_write", "risk": "write", "fn": lambda: ran.append("write") or "ok", "description": "", "parameters": {"type": "object", "properties": {}}},
            {"name": "t_destroy", "risk": "destructive", "fn": lambda: ran.append("destroy") or "ok", "description": "", "parameters": {"type": "object", "properties": {}}},
            {"name": "t_untagged", "fn": lambda: ran.append("untagged") or "ok", "description": "", "parameters": {"type": "object", "properties": {}}},
            {"name": "t_typo", "risk": "reed", "fn": lambda: ran.append("typo") or "ok", "description": "", "parameters": {"type": "object", "properties": {}}},
            {"name": "t_broken", "risk": "read", "fn": lambda: 1 / 0, "description": "", "parameters": {"type": "object", "properties": {}}},
        ]
        check("a read tool runs", call_tool(product, "t_read", {})[0] == "ran")
        check("a write tool runs", call_tool(product, "t_write", {})[0] == "ran")
        check("a destructive tool is held when nobody approves", call_tool(product, "t_destroy", {})[0] == "held" and "destroy" not in ran)
        check("a destructive tool is held when the person says no", call_tool(product, "t_destroy", {}, approver=lambda t, a: False)[0] == "held")
        check("a destructive tool runs when the person says yes", call_tool(product, "t_destroy", {}, approver=lambda t, a: True)[0] == "ran" and "destroy" in ran)
        check("a tool with no risk tag is treated as destructive", risk_of(product.by_name["t_untagged"]) == "destructive" and call_tool(product, "t_untagged", {})[0] == "held")
        check("a tool with a mistyped risk tag is treated as destructive", call_tool(product, "t_typo", {})[0] == "held" and "typo" not in ran)
        check("a tool the product does not have is refused", call_tool(product, "drop_everything", {})[0] == "refused")
        check("a tool that raises is an error, not a crash", call_tool(product, "t_broken", {})[0] == "error")
        check("wrong arguments are an error, not a crash", call_tool(product, "t_read", {"nope": 1})[0] == "error")
        held_log = Path(os.environ["PRODUCT_OUTBOX"]) / "held.jsonl"
        check("every held call is written down", held_log.exists() and len(held_log.read_text().splitlines()) == 4)

        rule("the loop")
        cli = OfflineClient()
        out = answer(cli, product, "school boiler heating retrofit in the Northern region", source="selftest")
        check("the loop ends with an answer", out["answer"].startswith(NOTICE) and out["stopped"] is None)
        check("the answer names its sources", len(out["sources"]) >= 1, " · ".join(out["sources"]))
        check("tokens and time are counted per request", out["usage"]["calls"] == 2 and out["usage"]["tokens_in"] > 0 and out["latency_ms"] >= 0)
        scripted = OfflineClient(script=[("search_corpus", {"query": "rules"}), ("t_write", {}), ("t_destroy", {}), ("made_up_tool", {})])
        out = answer(scripted, product, "anything", source="selftest")
        check("a held step and a refused step do not stop the loop", [s["status"] for s in out["steps"]] == ["ran", "ran", "held", "refused"] and bool(out["answer"]))
        check("the result lists what is waiting for a person", [h["tool"] for h in out["held"]] == ["t_destroy"])
        endless = OfflineClient(script=[("search_corpus", {"query": "rules"})] * 50)
        out = answer(endless, product, "anything", source="selftest")
        check("the step limit stops an agent that will not stop", out["stopped"] is not None and len(out["steps"]) == int(product.config["budget"]["max_rounds"]))
        product.config["guards"] = {"retrieved_passages": True}
        out = answer(OfflineClient(), product, "school boiler", source="selftest")
        check("the passage guard adds one call per passage", out["usage"]["calls"] == 2 + len(product.index.search("school boiler", k=3)))
        product.config["guards"] = {"retrieved_passages": False}
        check("the guard and the stand-in agree on the guard's tag", GUARD_TAG == OFFLINE_GUARD_TAG)
        lines = [json.loads(x) for x in Path(os.environ["MAI_TRACE_FILE"]).read_text().splitlines()]
        check("every call and every request is traced", sum(1 for x in lines if x["kind"] == "request") == 4 and sum(1 for x in lines if x["kind"] == "call") == meter.calls)

        rule("the page")
        from _page import make_server
        try:
            make_server(product, cli, host="0.0.0.0", port=0)
            refused = False
        except SystemExit:
            refused = True
        check("it refuses a public address without PRODUCT_SECRET", refused)

        def post(port: int, path: str, body: bytes, headers: dict | None = None) -> tuple[int, str]:
            req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=body, method="POST",
                                         headers={"Content-Type": "application/json", **(headers or {})})
            try:
                with urllib.request.urlopen(req, timeout=20) as r:
                    return r.status, r.read().decode()
            except urllib.error.HTTPError as e:
                return e.code, e.read().decode()

        os.environ["PRODUCT_SECRET"] = "selftest-only-not-a-real-secret"
        srv = make_server(product, cli, host="127.0.0.1", port=0)
        port = srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=20) as r:
                html = r.read().decode()
            check("the page serves, with the product's name on it", product.name in html)
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/healthz", timeout=20) as r:
                check("/healthz answers", r.read() == b"ok")
            body = json.dumps({"text": "school boiler retrofit", "visitor": "v1"}).encode()
            check("a request without the secret is refused", post(port, "/api/ask", body)[0] == 401)
            check("a request with the wrong secret is refused", post(port, "/api/ask", body, {"X-Product-Secret": "wrong"})[0] == 401)
            code, text = post(port, "/api/ask", body, {"X-Product-Secret": os.environ["PRODUCT_SECRET"]})
            check("a request with the secret gets an answer", code == 200 and json.loads(text)["answer"].startswith(NOTICE))
            check("an empty request is a 400, not a model call", post(port, "/api/ask", b"{}", {"X-Product-Secret": os.environ["PRODUCT_SECRET"]})[0] == 400)
            code, text = post(port, f"/api/hook?k={os.environ['PRODUCT_SECRET']}", "A clinic wants new ventilation.".encode())
            hook_log = Path(os.environ["PRODUCT_OUTBOX"]) / "hook.jsonl"
            check("the webhook takes a plain-text event and logs what it did", code == 200 and hook_log.exists() and json.loads(hook_log.read_text().splitlines()[-1])["arrived"].startswith("A clinic"))
        finally:
            srv.shutdown()
            srv.server_close()
            os.environ.pop("PRODUCT_SECRET", None)

    failed = [n for n, ok, _ in checks if not ok]
    say()
    if failed:
        say(f"[red]{len(failed)} of {len(checks)} checks failed:[/red] " + " · ".join(failed))
        return 1
    say(f"[green]All {len(checks)} checks pass.[/green] No model was called. The plumbing works; "
        "how good the product is, only a run with your key can say.")
    return 0


# ── main ─────────────────────────────────────────────────────────────────────

def main() -> int:
    ap = argparse.ArgumentParser(description="Lab 1: the product spine.")
    ap.add_argument("text", nargs="*", help="one request, in the terminal")
    ap.add_argument("--web", action="store_true", help="serve the page")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=7870)
    ap.add_argument("--no-browser", action="store_true")
    ap.add_argument("--dry", action="store_true", help="use the offline stand-in instead of a model")
    ap.add_argument("--search", metavar="QUERY", help="retrieval only: show what the corpus returns")
    ap.add_argument("-k", type=int, default=3)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()

    if a.selftest:
        return selftest()
    product = load_product()
    if a.search:
        search_only(product, a.search, a.k)
        return 0

    banner(COURSE, f"Lab 1 · the product spine · {product.name}")
    if a.dry:
        say("[yellow]--dry: the offline stand-in is answering. No model is called. "
            "It searches, then quotes the closest passage.[/yellow]")
        # keep stand-in traffic out of your real traces and your real outbox
        os.environ["MAI_TRACE_FILE"] = str(ROOT / "reports" / "dry" / "traces.jsonl")
        os.environ["PRODUCT_OUTBOX"] = str(ROOT / "reports" / "dry" / "outbox")
    cli = OfflineClient() if a.dry else client()

    if a.web:
        from _page import serve
        serve(product, cli, host=a.host, port=a.port, open_browser=not a.no_browser)
        return 0

    text = " ".join(a.text).strip()
    if text:
        show(product, answer(cli, product, text, approver=terminal_approver))
        return 0
    if not sys.stdin.isatty():
        say("Give it a request: python labs/lab_1_spine.py \"...\"   or add --web for the page.")
        return 1
    say(f"[dim]{product.promise}  Empty line to quit.[/dim]")
    while True:
        text = input("\n> ").strip()
        if not text:
            break
        show(product, answer(cli, product, text, approver=terminal_approver))
    meter.show()
    return 0


if __name__ == "__main__":
    sys.exit(main())
