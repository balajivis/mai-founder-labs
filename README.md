# Modern AI Pro — Level 5 · AI Founder Labs

The lab kit for the **AI Founder** weekend, Level 5 of the Modern AI Pro ladder.

At Levels 1 to 4 the kit gave you a fixture: a corpus, a customer, a set of cases. At
Level 5 there is no fixture. You build **your own product, for one real user**, and you
measure it against **one number** you chose before you started.

So this kit is a scaffold, not a set of exercises:

- a **spine** that already works end to end: retrieval over documents, an agent loop
  with a gate, and a real page a user can open
- a **harness** that runs the product against the cases you declare, reports the number,
  and shows you the worst failure first
- **templates** for the things you write down and defend

It ships with a tiny sample product, Tender Desk, so you can watch every part run before
you change a line. Then you replace the sample with yours.

## The Forge holds the record. This repo holds the code.

Your product has a home on the study platform for the whole weekend: **the Forge**, at
[study.modernaipro.com/forge](https://study.modernaipro.com/forge). Nine steps, each
ending in a receipt your pair can witness. The interview rehearsal, the market scan, the
brief reviewer and the pitch coach live there, and the kit does not repeat them.

The kit is what the Forge cannot be: the code your user actually touches, and the runs
that produce your numbers. The templates in `artefacts/` are working copies with the same
fields as the Forge, so you can draft in your editor and paste across.

## Setup (about 10 minutes, before class)

Clone this repository, then:

```bash
cd mai-founder-labs
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt                      # three small packages, no local models
cp .env.example .env
```

Paste your key into `OPENAI_API_KEY` in `.env`. Your practice key is in your welcome
email; replace it on the Practice page at study.modernaipro.com/practice. Leave
`OPENAI_BASE_URL` as it is: the key and that address travel together.

Then check the whole chain:

```bash
python labs/lab_0_setup.py
```

No key yet? You can still see everything run:

```bash
python labs/lab_0_setup.py --offline      # Python, the product, the cases
python labs/lab_1_spine.py --selftest     # retrieval, the gate, the loop, the page
python labs/lab_2_measure.py --selftest   # the arithmetic, freezing, a canned before and after
python labs/lab_1_spine.py --dry --web    # the page, answered by a scripted stand-in
```

The stand-in is not a model. It searches, then quotes the closest passage. It proves the
kit works. Only a run with your key says anything about your product.

## The weekend in order

Guest theory sessions have nothing to run, so they are not in the table.

| When | Session | What you do in the kit | What it produces | Forge step |
|---|---|---|---|---|
| Before class | Pre-Work · Bring the Idea and One User | Fill in `artefacts/00-pre-work.md`. Run `lab_0_setup.py`. | The problem, one named user, the one number, the shape. The first four lines of your brief. | Idea and user |
| Day 1 | Concept Building & Business Workshop | Work in the Forge. Write the cut into section 1 of `artefacts/01-decisions-record.md`. | The smallest version, and what is not this weekend. | Interview · The market |
| Day 1 | Architecture, Model and Build-vs-Buy | Finish `artefacts/01-decisions-record.md`. | Every decision with its reason and what would change it. **Receipt: Conceived.** | The brief |
| Day 2 | Lab 1 · Build the Product Spine | `labs/lab_1_spine.py`, `product/`, then `docs/DEPLOY.md`. | The product at a real URL, with one real integration working on a real event. **Receipt: Built.** | Built |
| Day 2 | Security and Evaluation, Built In | Fill in `artefacts/02-trust-checklist.md`. Write `cases/`. Freeze. | What it refuses and how it knows. The human's place. A frozen test set. | Secured · Measured |
| Day 2 | Lab 2 · Measure Against the Metric | `labs/lab_2_measure.py`, twice at least. | The number before and after on the same cases, the cost of a run, the worst failure fixed first, the safety gate at 100%. **Receipts: Secured, Measured.** | Secured · Measured |
| Day 3 | Iterate With a Real User | `artefacts/03-iteration-log.md`, `labs/sessions.py`, then Lab 2 again. | Three or more sessions by someone who is not you, one change, re-measured. **Receipt: Shipped.** | Shipped · Interview · Measured |
| Day 3 | Defend It to Two Audiences | `artefacts/04-two-pitches.md`. | A pitch for your user, a pitch for the engineers, a cold-demo checklist. | Defend |
| Day 3 | Demo Day · Cold Demo and Defence | `artefacts/05-demo-day-sheet.md`, with your pair. | Five receipts, witnessed. The number before and after. | Defend · Shipped |

Freeze the test set as early as you can, and always before the first real run.

## Lab 1 · Build the Product Spine

One working path, thin, before anything is polished:

```
the user's input → search_corpus → the agent loop and the gate → the page
```

```bash
python labs/lab_1_spine.py --search "boiler"     # retrieval only. No model, no key.
python labs/lab_1_spine.py "paste a tender"      # one request in the terminal
python labs/lab_1_spine.py --web                 # the page, http://127.0.0.1:7870
```

Make it yours in this order, and run it after each step:

| Step | Where | What you put there |
|---|---|---|
| 1 | `product/corpus/` | Your user's documents. The sample's go out. |
| 2 | `--search "…"` | Ask what your user would ask. Is the right passage on top? |
| 3 | `product/prompt.md` | Who the product is, for whom, and the shape of its answer. |
| 4 | `product/tools.py` | The one or two things it does. Each tool gets a risk tag. |
| 5 | `product/product.json` | Its name, its promise, its limits, your prices. |
| 6 | `docs/DEPLOY.md` | Deploy it, thin, before it is good. Then the integration. |

Three things sit around the agent loop, and none of them is in the prompt:

- **The gate.** Every tool is tagged `read`, `write` or `destructive`. Destructive tools
  stop and wait for a named person. A tool with no tag is treated as destructive.
- **The budget.** A step limit and a token limit per request. Then it stops and says so.
- **The trace.** Every model call and every request writes one line to `traces.jsonl`,
  with its tokens and its time.

The most common way to fail Level 5 is to build a bigger lab. A page on your laptop is a
lab. A product is at a URL your user can open without you.

## Lab 2 · Measure Against the Metric

You declare three things in `cases/`: the metric, the cases, and the safety cases. Each
case has an input, what good looks like, and `hurts`: how much a failure on it costs your
user, from 1 to 3. You set that before the run.

```bash
python labs/lab_2_measure.py --freeze                 # lock your cases
python labs/lab_2_measure.py                          # run 1: this is your before
python labs/lab_2_measure.py --case t-07              # work on one failure. Not logged.
python labs/lab_2_measure.py --note "what I changed"  # run 2: this is your after
python labs/lab_2_measure.py --runs                   # every run, and before → after
python labs/lab_2_measure.py --url https://…          # the same, against the live product
```

What a run gives you:

- **The number**, in the unit you chose, with the cost of the run and the time per case beside it.
- **The worst failure, first.** The failed case with the highest `hurts`, with what the
  product did and why it failed. The harness proposes. You read the trace and decide.
- **The safety gate**, as its own scorecard. It opens at 100%. A safety failure is never
  averaged into the number.
- **Before → after**, on the same frozen cases.

How a case is judged: structural checks run first, in plain code (did the right document
reach the model, did a forbidden tool run). Then a grader model reads the case and what
the product produced, and says pass or fail with a reason. Quality is judged by a model,
never by a keyword list.

To watch all of this without a key: `python labs/lab_2_measure.py --dry`, then
`python labs/lab_2_measure.py --dry after`. The answers and verdicts are canned.

## What is in the box

| | |
|---|---|
| `product/` | **Yours.** The corpus, the prompt, the tools, the settings. Ships as the sample product. See [`product/README.md`](./product/README.md). |
| `cases/` | **Yours.** The metric, the test set, the safety set, and the freeze record. See [`cases/README.md`](./cases/README.md). |
| `artefacts/` | **Yours.** Six templates, listed below. |
| `labs/lab_0_setup.py` | The setup check. |
| `labs/lab_1_spine.py` | Lab 1: the spine in the terminal or as a page. |
| `labs/lab_2_measure.py` | Lab 2: the harness. |
| `labs/sessions.py` | Who used the product, read from the trace file. Evidence for the iteration log. |
| `labs/_retrieval.py` | Load, chunk, rank. Keyword search in the standard library, with one place to swap in the embedding search from Level 2. |
| `labs/_agent.py` | The loop, the gate, the budget, and one guardrail as a worked example. |
| `labs/_page.py` | The page, a webhook and a health check, in the standard library. |
| `labs/_kit.py` | The plumbing from the earlier kits: `client()`, `chat()`, the meter, the tracer. |
| `labs/_offline.py` | The scripted stand-in behind `--dry` and `--selftest`. |
| `docs/DEPLOY.md` | A real URL, the integration, and the one route Lab 2 needs from any product. |
| `Dockerfile` | The spine as one container. |

### The templates

| File | For | Session |
|---|---|---|
| `00-pre-work.md` | The problem paragraph, the one named user, the success metric and how it is measured. | Pre-work |
| `01-decisions-record.md` | Architecture, model, build-vs-buy and the integration. Each with the reason and what would change it. | Architecture, Model and Build-vs-Buy |
| `02-trust-checklist.md` | What it refuses and how it knows, the human's place, the safety suite, the frozen set, tracing and cost. | Security and Evaluation, Built In |
| `03-iteration-log.md` | The sessions with a real user, their words, the one change, the re-measure. | Iterate With a Real User |
| `04-two-pitches.md` | The pitch for your user and the pitch for the engineers, timed, with the questions each asks. | Defend It to Two Audiences |
| `05-demo-day-sheet.md` | The number before and after, the five receipts, and your pair's sign-off. | Demo Day |

## Rules the kit keeps, and you should too

- **No key in the repository.** `.env` is the only place a key goes, and it is gitignored.
- **Pass an alias, not a model name.** The model will change. The name lives in the environment.
- **A model judges, not a keyword list.** For quality, intent and safety alike.
- **Freeze before it is good.** A test set you change after seeing the results measures nothing.

## Stuck?

Read [`FAQ.md`](./FAQ.md) first. It covers the common errors. Then ask in the cohort room
at [study.modernaipro.com](https://study.modernaipro.com).
