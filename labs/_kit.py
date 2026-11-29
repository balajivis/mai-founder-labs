"""Shared plumbing for the founder kit. Carried over from the earlier kits, kept small.

Everything here is glass-box: open it. The rest of the kit imports five things.

    client()   an OpenAI client pointed at the class proxy (your .env)
    chat()     one metered, traced call that returns text (the grader uses it)
    turn()     one metered, traced call with tools that returns the whole reply
               (the agent loop uses it)
    meter      the running token tally, with a cost line when you set prices
    trace()    one JSON line per event in traces.jsonl

Not carried over: the staged tutor loop and streaming. Level 5 is your product,
not a guided lesson, so there is nothing to step through.
"""

from __future__ import annotations

import json
import os
import sys
import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from rich.console import Console
from rich.panel import Panel
from rich.rule import Rule

ROOT = Path(__file__).resolve().parent.parent

console = Console()
say = console.print


def rule(title: str) -> None:
    say(Rule(f"[bold]{title}[/bold]", style="yellow"))


def banner(course_line: str, title: str) -> None:
    say(Panel.fit(f"[bold]{course_line}[/bold]\n{title}", border_style="yellow"))


# ── env + client ─────────────────────────────────────────────────────────────

# The proxy picks the class model, so this value is ignored there by design.
# If you later move your product to your own provider, set PRODUCT_MODEL in .env.
# The name lives in the environment, never in the code.
MODEL = "mai"


def client() -> OpenAI:
    """Load .env and return a client on the class proxy. Fails with the fix, not a trace.

    MAI_API_KEY is accepted as an alias, because the Practice page uses that name."""
    global MODEL
    load_dotenv(ROOT / ".env")
    key = (os.environ.get("OPENAI_API_KEY", "") or os.environ.get("MAI_API_KEY", "")).strip()
    if not key or key.startswith("paste-your"):
        say(
            "\n[red]✗ No key found.[/red] Copy .env.example to .env and paste your practice key\n"
            "  into OPENAI_API_KEY. Your practice key is in your welcome email; replace it on the\n"
            "  Practice page at [bold]study.modernaipro.com/practice[/bold].\n"
            "  No key yet? Every script also runs offline: add [bold]--dry[/bold].\n"
        )
        sys.exit(1)
    os.environ["OPENAI_API_KEY"] = key  # the SDK reads this one
    if not os.environ.get("OPENAI_BASE_URL", "").strip():
        os.environ["OPENAI_BASE_URL"] = "https://learn.modernaipro.com/api/llm/v1"
        say("[dim](no OPENAI_BASE_URL in .env, so defaulting to the class proxy)[/dim]")
    MODEL = os.environ.get("PRODUCT_MODEL", "").strip() or "mai"
    return OpenAI()


# ── the session meter ────────────────────────────────────────────────────────

@dataclass
class Meter:
    """Running cost awareness. Every call below feeds it. Print it any time."""
    calls: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    by_label: dict = field(default_factory=dict)

    def add(self, usage, label: str = "call") -> None:
        if not usage:
            return
        self.calls += 1
        p, c = usage.prompt_tokens or 0, usage.completion_tokens or 0
        self.prompt_tokens += p
        self.completion_tokens += c
        row = self.by_label.setdefault(label, [0, 0, 0])   # calls, tokens in, tokens out
        row[0] += 1
        row[1] += p
        row[2] += c

    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens

    def show(self) -> None:
        parts = " · ".join(f"{k} ×{v[0]} ({v[1] + v[2]} tok)" for k, v in self.by_label.items())
        say(f"[dim]meter: {self.calls} calls · {self.total_tokens} tokens · {parts}[/dim]")


meter = Meter()


def dollars(tokens_in: int, tokens_out: int, prices: dict | None) -> float | None:
    """Tokens to dollars, at the prices YOU wrote in product/product.json.

    The kit ships no prices. They change, and they are your provider's to state.
    Until you fill them in this returns None and the reports show tokens only."""
    p = prices or {}
    try:
        pin, pout = float(p.get("in") or 0), float(p.get("out") or 0)
    except (TypeError, ValueError):
        return None
    if pin <= 0 and pout <= 0:
        return None
    return (tokens_in * pin + tokens_out * pout) / 1_000_000


# ── observability: one JSON line per event ───────────────────────────────────
# The meter answers "what did this session cost?". A trace answers the questions
# you get asked after something goes wrong: what did we send, what came back,
# which call was slow, which one errored. One line per model call, and one line
# per product request.
#
#   file    traces.jsonl in the repo root (MAI_TRACE_FILE moves it)
#   format  JSON Lines: one object per line, append-only, so a crash never
#           corrupts it and `tail -f` shows calls live
#   off     MAI_TRACE=0

SESSION_ID = uuid.uuid4().hex[:8]   # groups the calls of one process run
_PREVIEW = 300                      # chars of text kept per message


def trace_file() -> Path:
    return Path(os.environ.get("MAI_TRACE_FILE", "") or ROOT / "traces.jsonl")


def clip(text: str, n: int = _PREVIEW) -> str:
    text = (text or "").replace("\n", " ").strip()
    return text if len(text) <= n else text[:n] + "…"


def trace(record: dict) -> None:
    """Append one JSON object to the trace file. Never raises: observability
    that can break the app it observes is worse than none."""
    if os.environ.get("MAI_TRACE", "1") == "0":
        return
    try:
        record = {"ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                  "session": SESSION_ID, **record}
        path = trace_file()
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
    except Exception:  # noqa: BLE001 — a full disk must not kill the product
        pass


def _traced(label: str, messages: list[dict], kw: dict, started: float, *,
            output: str = "", usage=None, error: Exception | None = None) -> None:
    """Build the span for one model call and write it."""
    params = {k: v for k, v in kw.items() if k not in ("messages", "tools")}
    if kw.get("tools"):
        params["tools"] = [t["function"]["name"] for t in kw["tools"]]   # names, not whole schemas
    trace({
        "kind": "call",
        "label": label,
        "model": MODEL,
        "latency_ms": round((time.perf_counter() - started) * 1000),
        "ok": error is None,
        "error": f"{type(error).__name__}: {error}" if error else None,
        "prompt_tokens": getattr(usage, "prompt_tokens", None),
        "completion_tokens": getattr(usage, "completion_tokens", None),
        "params": params,
        "messages": [{"role": m.get("role"), "content": clip(m.get("content") or "")}
                     for m in messages],
        "output": clip(output),
    })


def _create(cli, messages: list[dict], label: str, kw: dict):
    """The one place a model call leaves this kit. Waits out one burst-limit 429,
    because an eval run is bursty by nature and the class lane is shared."""
    started = time.perf_counter()
    for attempt in (1, 2):
        try:
            resp = cli.chat.completions.create(model=MODEL, messages=messages, **kw)
            break
        except Exception as e:  # noqa: BLE001
            # a burst 429 is worth one wait; a spent budget is not, it only gets later
            if attempt == 1 and "429" in str(e) and "budget" not in str(e).lower():
                say("[dim](burst limit, waiting 25s. The class lane is shared.)[/dim]")
                time.sleep(25)
                continue
            _traced(label, messages, kw, started, error=e)
            raise
    meter.add(resp.usage, label)
    msg = resp.choices[0].message
    out = msg.content or " ".join(f"{t.function.name}({t.function.arguments})"
                                  for t in (msg.tool_calls or []))
    _traced(label, messages, kw, started, output=out, usage=resp.usage)
    return resp


def chat(cli, messages: list[dict], label: str = "chat", **kw) -> str:
    """One metered, traced call. Returns the text. kw passes through
    (max_tokens, response_format, ...)."""
    resp = _create(cli, messages, label, kw)
    return (resp.choices[0].message.content or "").strip()


def turn(cli, messages: list[dict], tools: list[dict], label: str = "agent", **kw):
    """One metered, traced call with tools. Returns the whole response, because
    an agent loop needs the tool calls and the token counts, not only the text."""
    return _create(cli, messages, label, {"tools": tools, "tool_choice": "auto", **kw})


def ask_yn(prompt: str, default: bool = False) -> bool:
    """Interactive yes/no. Piped input takes the default, and the default is no:
    with nobody at the keyboard, an approval fails closed."""
    if not sys.stdin.isatty():
        return default
    ans = input(f"  {prompt} [{'Y/n' if default else 'y/N'}] > ").strip().lower()
    if not ans:
        return default
    return ans.startswith("y")
