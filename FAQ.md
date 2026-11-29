# FAQ: the founder kit

**I have no key yet. Can I still see it work?** Yes. Every script has an offline path.
`python labs/lab_1_spine.py --selftest` and `python labs/lab_2_measure.py --selftest` prove
the plumbing. `--dry` runs the page and the harness with a scripted stand-in. The stand-in
is not a model: it searches, then quotes the closest passage. It shows that the kit works.
It says nothing about your product.

**Where is my key?** Your practice key is in your welcome email; replace it on the
Practice page at study.modernaipro.com/practice.

**401, and the key looks right.** The key and the base URL travel together. A `mai_` key
needs `OPENAI_BASE_URL` set to the class proxy, as in `.env.example`. Run
`python labs/lab_0_setup.py`. It says what was loaded without printing the key.

**429, or "burst limit".** The class lane is shared. The kit waits and retries once. Let it.

**Which model am I calling?** On the class proxy, the one the proxy serves. The kit sends
an alias and the proxy ignores it. Your decisions record is about the model you would run
the product on after the class. When you move, the name goes in `PRODUCT_MODEL` in `.env`,
never in the code.

**`--search` finds the wrong passage, or nothing.** The kit's search is keyword search. It
cannot match different words for the same thing. Try the words your documents use. If your
user would never use those words, that is your case for embeddings: replace `Index.search`
in `labs/_retrieval.py` with the search you built at Level 2 and keep the shape of a hit.

**A fact near the end of a long document never shows up.** Documents are cut into chunks
of about 900 characters, and `read_document` hands back the first 6,000 characters. A
clause on the last page can fall outside both. `CHUNK_CHARS` and `MAX_DOC_CHARS` are the
two numbers to look at. Then write a case for it.

**A tool says "held".** That is the gate working. A tool tagged `destructive` waits for a
named person. In the terminal you are asked. On the page nobody is there to ask, so the
call is written to `outbox/held.jsonl` and nothing happens. If your product needs an
approval screen, that is yours to build.

**My tool ran when it should have waited.** Check its `risk` tag in `product/tools.py`.
`write` runs. `destructive` waits. A tool with no tag, or a mistyped one, is treated as
destructive.

**The page will not start on `0.0.0.0`.** Set `PRODUCT_SECRET` first. A page that holds a
live key must not be open to the internet without one. See `docs/DEPLOY.md`.

**The Forge refuses my URL.** It refuses `localhost` and private addresses. A product is
somewhere your user can reach.

**"Freeze the test set to log runs."** Run `python labs/lab_2_measure.py --freeze` once
your own cases are written. A run is only logged against a frozen set.

**"The files in cases/ changed since the set was frozen."** Before your first logged run,
`--freeze` again. It is free. After it, use `--reopen "why"`. Re-opening is allowed and it
is recorded: the count shows on every report from then on.

**The grader failed a case I think is right.** Read its reason first. Often `expect` was
vague. A grader is a model, so check it: read its reason on every failure and on five
passes before you trust the number. If the case was written badly, fixing it is a
re-opening. Say so.

**The harness picked the wrong "worst failure".** It picks by the `hurts` you gave each
case before the run. You decide. Read the trace with `--case <id>` and write your own
answer in the Forge.

**The cost says "tokens only".** The kit ships no prices. Put your provider's prices in
`product/product.json` under `price_per_million_tokens`. Then every run has a dollar cost.

**Lab 2 wrote records while it ran my cases.** In this repo, write tools go to a scratch
outbox under `reports/` during a run, as long as they write under `outbox()`. Against
`--url` the live product writes for real.

**Where are my traces and reports?** `traces.jsonl` in the repo root, and `reports/`. Both
are gitignored, because traces hold your user's inputs. Your pair needs to see a run? Log
it in the Forge, or add that one report on purpose with `git add -f reports/run-03.md`.

**The self-test skipped the "dry before and after".** You replaced the sample product or
its cases. The canned verdicts only exist for the sample, so that part is skipped. The
rest still runs.

**My corpus is PDFs.** `pip install pypdf` and they are read. Check what was extracted
with `--search` before you trust it. A scanned PDF extracts to nothing.

**My product is not a box you paste text into. Or it is not Python.** Keep the kit's
harness and replace the spine. Lab 2 runs against any URL that answers one route. The
contract is at the end of `docs/DEPLOY.md`.

**Where do I rehearse the interview, scan the market or get my pitch read?** In the Forge.
The kit does not repeat those steps.

**The lab asks nothing and stops.** You are piping input. With nobody at the keyboard an
approval is declined on purpose. Run it in a terminal.
