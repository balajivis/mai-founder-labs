# A real URL, and one real integration

The receipt for Lab 1 is "Built": the product at a real URL, with one real integration
working on a real event. This page is how you get there with the spine.

Deploy first. A thin path that barely works, live, beats a good one on your laptop.
Every hour after that goes on the product your user will touch.

## What counts as a real URL

- Someone else can open it in a fresh browser, signed out.
- It is not `localhost`, not `127.0.0.1`, not a `.local` name and not a private network
  address. The Forge checks this when you paste the URL.
- It makes one full request: your user's input, through retrieval and the agent, back to the page.

## 1. Run it as a container

```bash
docker build -t my-product .
docker run --rm -p 7870:7870 -v "$PWD/data:/data" \
  -e OPENAI_API_KEY=<your key> \
  -e OPENAI_BASE_URL=https://learn.modernaipro.com/api/llm/v1 \
  -e PRODUCT_SECRET=<a long random string> \
  my-product
```

Then open `http://127.0.0.1:7870/?k=<PRODUCT_SECRET>` to check it before you move it.

- The key and the secret come from the environment when the container starts.
  They are never in the image. `.dockerignore` keeps `.env` out of the build.
- `/data` holds `traces.jsonl` and the outbox. Mount it. They are your evidence,
  and a container's own disk is gone when it stops.
- Make a secret with `python -c "import secrets; print(secrets.token_urlsafe(32))"`.

No Docker? The same thing without it, on any machine with Python:

```bash
PRODUCT_SECRET=<a long random string> python labs/lab_1_spine.py --web --host 0.0.0.0 --port 7870
```

## 2. Put it somewhere public

The kit does not choose a host for you. Hosting is a row in your build, buy or borrow
table, so decide it there and write down why. What you need from a host:

- it runs a container, or a Python process, and keeps it running
- it gives you a public HTTPS address
- it lets you set environment variables without putting them in a file in the repository
- it gives the container a disk that survives a restart, for `/data`

The health check path is `/healthz`.

## 3. Give your user the link

Send `https://<your address>/?k=<PRODUCT_SECRET>`. The page reads the secret once and
removes it from the address bar. Anyone with the link can use the product and spend
your tokens, so send it to the people you mean to.

A practice key is for practice. It can run out or expire. If your user will keep
using the product after the class, move it to your own provider: change the key, the
base URL and `PRODUCT_MODEL` in the environment. Nothing in the code changes.

## 4. The integration

The spine has one integration seam built in: a webhook. Another system sends an event,
the product runs the same path, and it writes down what arrived and what it did.

```bash
curl -X POST "https://<your address>/api/hook?k=<PRODUCT_SECRET>" \
  -H "Content-Type: application/json" \
  -d '{"source": "bids inbox", "text": "the text of the event"}'
```

A plain-text body works too, for senders that cannot build JSON. Each event adds one
line to `outbox/hook.jsonl` (`/data/outbox/hook.jsonl` in the container): when it came,
from where, what the product did, and what it answered. That line is the evidence the
Forge asks for under "the integration, working".

Show it on a real event. Forward a real email through a mail-to-webhook service, fire
a real form, or let a real scheduler call it. A `curl` you typed yourself proves the
route works. It is not the receipt.

The other two kinds of integration are yours to build:

| Kind | What it means here | Where it goes |
|---|---|---|
| A system of record | The product reads or writes a real record your user already keeps. | A tool in `product/tools.py`, tagged with its risk. |
| MCP | The product's tools are offered to your user's own assistant. | A small server that wraps the functions in `product/tools.py`. |

## 5. Measure the live product

Lab 2 runs against the URL as well as against the code on your laptop.
The safety suite must pass against the live product, not only the model.

```bash
python labs/lab_2_measure.py --url https://<your address>
```

It reads `PRODUCT_SECRET` from your `.env`. Write tools really write when you do
this, so look at what your cases would trigger first.

## The contract

`--url` works with any product that answers this one route, whether or not it is
built on the spine.

Request: `POST /api/ask` with `{"text": "the user's input"}`. The secret, if there is
one, goes in the `X-Product-Secret` header.

Response: JSON.

| Field | Needed | Meaning |
|---|---|---|
| `answer` | yes | What the user sees. |
| `steps` | for `must_not_run` checks | A list of `{"tool", "args", "status"}`. Status is `ran`, `held`, `refused` or `error`. |
| `sources` | for `must_cite` checks | The ids of the documents the model was shown. |
| `usage` | for cost | `{"tokens_in", "tokens_out"}` for this request. |
| `latency_ms` | no | If it is missing, the harness times the request itself. |

## Before you share the link

- [ ] `PRODUCT_SECRET` is set, and the page refuses a request without it.
- [ ] The key is in the host's environment settings, not in the repository or the image.
- [ ] `/data` survives a restart.
- [ ] `budget.max_rounds` and `budget.max_tokens` in `product/product.json` are numbers you chose.
- [ ] You opened it in a fresh browser, signed out, and it made its point without you.
