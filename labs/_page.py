"""The interface: how a user meets your product. One page, standard library only.

    from _page import serve
    serve(product, cli, host="127.0.0.1", port=7870)

Four routes:

    GET  /           the page: the product's name, its promise, one box, one button
    POST /api/ask    {"text": ..., "visitor": ...} → the answer, its sources, its steps
    POST /api/hook   the integration seam. Another system sends an event here
                     ({"text": ..., "source": ...} or a plain-text body). The product
                     runs the same path and writes what arrived and what it did to
                     outbox/hook.jsonl. That line is your evidence.
    GET  /healthz    "ok", for whatever keeps your product running

Binding: 127.0.0.1 by default. Any other host needs PRODUCT_SECRET in the
environment. The page reads it from ?k=... once and sends it back as a header;
a webhook that cannot set headers may keep ?k=... on its URL. A page that holds
a live key and is open to the internet with no secret is somebody else's token
bill by Monday.

Model output is always written into the page as text, never as HTML.
"""

from __future__ import annotations

import hmac
import json
import os
import sys
import threading
import webbrowser
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from _agent import Product, answer, append_jsonl, outbox
from _kit import clip

MAX_INPUT_CHARS = 12000      # a pasted document, not a book

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>__NAME__</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#f7f6f2;color:#1c1a17;font:16px/1.55 -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif}
.wrap{max-width:760px;margin:0 auto;padding:32px 16px 64px}
h1{font-size:26px;margin:0 0 4px}
.promise{color:#5d564c;margin:0 0 22px}
textarea{width:100%;min-height:150px;font:inherit;padding:12px;border:1px solid #c9c3b5;border-radius:10px;background:#fff;resize:vertical}
textarea:focus{outline:2px solid #1c1a17;outline-offset:1px}
.row{display:flex;gap:10px;align-items:center;margin-top:10px;flex-wrap:wrap}
button{font:inherit;font-weight:600;border-radius:10px;border:1px solid #1c1a17;background:#1c1a17;color:#f7f6f2;padding:10px 18px;cursor:pointer}
button:disabled{opacity:.5;cursor:wait}
.ex{background:#fff;color:#1c1a17;border-color:#c9c3b5;font-weight:400;font-size:13px;padding:6px 10px;text-align:left}
.examples{display:flex;flex-direction:column;gap:6px;margin-top:14px}
.examples span{font-size:12px;color:#5d564c}
#out{margin-top:26px}
.answer{background:#fff;border:1px solid #c9c3b5;border-radius:12px;padding:16px 18px;white-space:pre-wrap}
.held{background:#fff7e6;border:1px solid #b7791f;border-radius:10px;padding:10px 14px;margin-top:10px;font-size:14px}
.meta{font-size:13px;color:#5d564c;margin-top:10px}
details{margin-top:10px;font-size:13px;color:#5d564c}
details div{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px;padding:3px 0;white-space:pre-wrap}
.err{color:#b42318;font-size:14px;margin-top:12px}
</style></head><body><div class="wrap">
<h1>__NAME__</h1><p class="promise">__PROMISE__</p>
<textarea id="t" placeholder="__PLACEHOLDER__"></textarea>
<div class="row"><button id="go">Run</button><span class="meta" id="status"></span></div>
<div class="examples" id="ex"></div>
<div id="out"></div>
</div><script>
const EXAMPLES = __EXAMPLES__;
const key = new URLSearchParams(location.search).get('k') || '';
if (key) history.replaceState(null, '', location.pathname);
let visitor = '';
try { visitor = localStorage.getItem('visitor') || ''; if (!visitor) { visitor = Math.random().toString(16).slice(2, 10); localStorage.setItem('visitor', visitor); } }
catch (e) { visitor = Math.random().toString(16).slice(2, 10); }
const $ = id => document.getElementById(id);
function el(tag, cls, text) { const d = document.createElement(tag); if (cls) d.className = cls; if (text !== undefined) d.textContent = text; return d; }
if (EXAMPLES.length) { $('ex').appendChild(el('span', '', 'Try one:')); }
EXAMPLES.forEach(x => { const b = el('button', 'ex', x.length > 110 ? x.slice(0, 110) + '…' : x); b.type = 'button'; b.onclick = () => { $('t').value = x; $('t').focus(); }; $('ex').appendChild(b); });
async function run() {
  const text = $('t').value.trim(); if (!text) return;
  $('go').disabled = true; $('status').textContent = 'Working. This takes a few seconds.'; $('out').replaceChildren();
  try {
    const r = await fetch('/api/ask', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Product-Secret': key }, body: JSON.stringify({ text, visitor }) });
    if (!r.ok) { $('out').appendChild(el('div', 'err', 'The server said ' + r.status + ': ' + (await r.text()).slice(0, 300))); return; }
    const j = await r.json();
    $('out').appendChild(el('div', 'answer', j.answer || '(no answer)'));
    (j.held || []).forEach(h => $('out').appendChild(el('div', 'held', 'Waiting for a person to approve: ' + h.tool)));
    if ((j.sources || []).length) $('out').appendChild(el('div', 'meta', 'Sources: ' + j.sources.join(' · ')));
    const d = el('details'); d.appendChild(el('summary', '', 'What it did (' + (j.steps || []).length + ' steps, ' + (j.latency_ms / 1000).toFixed(1) + 's, ' + (j.usage.tokens_in + j.usage.tokens_out) + ' tokens)'));
    (j.steps || []).forEach(s => d.appendChild(el('div', '', s.tool + ' → ' + s.status + '\\n  ' + JSON.stringify(s.args))));
    $('out').appendChild(d);
  } catch (e) { $('out').appendChild(el('div', 'err', String(e))); }
  finally { $('go').disabled = false; $('status').textContent = ''; }
}
$('go').onclick = run;
document.addEventListener('keydown', e => { if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') run(); });
</script></body></html>"""


def _html(s: str) -> str:
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def render(product: Product) -> bytes:
    cfg = product.config
    examples = json.dumps(cfg.get("examples", []), ensure_ascii=False).replace("</", "<\\/")
    return (PAGE.replace("__NAME__", _html(product.name))
                .replace("__PROMISE__", _html(product.promise))
                .replace("__PLACEHOLDER__", _html(cfg.get("placeholder", "")))
                .replace("__EXAMPLES__", examples)).encode("utf-8")


def make_server(product: Product, cli, host: str = "127.0.0.1", port: int = 7870) -> ThreadingHTTPServer:
    """Build the server without starting it (the self-test drives it on a free port)."""
    secret = os.environ.get("PRODUCT_SECRET", "").strip()
    if host not in ("127.0.0.1", "localhost") and not secret:
        raise SystemExit(f"refusing to listen on {host} without PRODUCT_SECRET in the environment (see docs/DEPLOY.md)")
    page = render(product)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):  # quiet: traces.jsonl is the log
            pass

        def _send(self, code: int, body: bytes, ctype: str = "application/json") -> None:
            self.send_response(code)
            self.send_header("Content-Type", ctype + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _allowed(self) -> bool:
            if not secret:
                return True
            given = self.headers.get("X-Product-Secret", "") or (parse_qs(urlsplit(self.path).query).get("k") or [""])[0]
            return hmac.compare_digest(given.encode(), secret.encode())

        def do_GET(self):  # noqa: N802
            path = urlsplit(self.path).path
            if path == "/healthz":
                return self._send(200, b"ok", "text/plain")
            if path == "/":
                return self._send(200, page, "text/html")
            self._send(404, b"not found", "text/plain")

        def do_POST(self):  # noqa: N802
            path = urlsplit(self.path).path
            if path not in ("/api/ask", "/api/hook"):
                return self._send(404, b"not found", "text/plain")
            if not self._allowed():
                return self._send(401, b"secret missing or wrong", "text/plain")
            raw = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode("utf-8", errors="replace")
            try:
                body = json.loads(raw) if raw.lstrip().startswith("{") else {"text": raw}
            except json.JSONDecodeError:
                return self._send(400, b"the body is not valid JSON", "text/plain")
            text = str(body.get("text") or "").strip()[:MAX_INPUT_CHARS]
            if not text:
                return self._send(400, b'send {"text": "..."}', "text/plain")
            try:
                if path == "/api/ask":
                    out = answer(cli, product, text, source="page", visitor=str(body.get("visitor") or "")[:16])
                else:
                    src = str(body.get("source") or "webhook")[:80]
                    out = answer(cli, product, text, source=f"hook:{src}")
                    append_jsonl(outbox() / "hook.jsonl", {
                        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), "source": src,
                        "request": out["request"], "arrived": clip(text), "did": [f"{s['tool']}:{s['status']}" for s in out["steps"]],
                        "answer": clip(out["answer"])})
                self._send(200, json.dumps(out, ensure_ascii=False, default=str).encode("utf-8"))
            except Exception as e:  # noqa: BLE001 — show the failure, keep the server up
                self._send(500, f"{type(e).__name__}: {e}".encode("utf-8"), "text/plain")

    return ThreadingHTTPServer((host, port), Handler)


def serve(product: Product, cli, host: str = "127.0.0.1", port: int = 7870, open_browser: bool = True) -> None:
    srv = make_server(product, cli, host, port)
    secret = os.environ.get("PRODUCT_SECRET", "").strip()
    shown = "127.0.0.1" if host == "0.0.0.0" else host
    url = f"http://{shown}:{port}/"
    print(f"\n  {product.name}\n  → {url}{'?k=<PRODUCT_SECRET>' if secret else ''}   (Ctrl-C to stop)\n", flush=True)
    if host in ("127.0.0.1", "localhost") and open_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url + (f"?k={secret}" if secret else ""))).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n  stopped.\n")
        srv.server_close()
        sys.exit(0)
