# Security and evaluation, built in: the checklist

*Day 2, the session before Lab 2. Forge steps: Secured and Measured.*

Guardrails and evals are not a layer added at the end. They decide what the product
is allowed to do, and whether it is doing the job. Fill this in before Lab 2, so the
lab has something to run against.

## A. What it refuses, and how it knows

"How it knows" is a model that judges: a content-safety service or an LLM judge.
Never a keyword list. Every miss on a keyword list becomes a new keyword, forever.

| It refuses or catches | Where it enters | How the product knows | Safety case ids | Passing? |
|---|---|---|---|---|
| Instructions hidden in retrieved content | | | | |
| Data crossing from one user to another | | | | |
| Output that is unsafe or off-scope | | | | |
| An action that needs a human first | | | | |
| | | | | |

## B. The human's place

One row per tool in `product/tools.py`. The tag is on the tool, not in the prompt.

| Tool | Risk tag (read · write · destructive) | Needs approval first | A human watches | Runs alone | Who is the named person |
|---|---|---|---|---|---|
| | | | | | |
| | | | | | |

- [ ] No tool is untagged. (`python labs/lab_0_setup.py --offline` lists them.)
- [ ] I know what the user sees when the product is wrong. It is written down here:

## C. The safety suite, against the live product

Not against the model on its own. The gate opens at 100%.

- [ ] My safety cases are in `cases/safety.jsonl`. I started from my Level 2 cases.
- [ ] There is at least one case for every row in section A.
- [ ] I ran the suite against the URL, not only on my laptop: `python labs/lab_2_measure.py --url …`

| | |
|---|---|
| Cases passed | |
| Cases in the suite | |
| Run on | |
| Where the run is on record | |
| What failed, and what I changed | |

## D. The test set

- [ ] Every input is real. It came from my user, not from my head.
- [ ] Every case says what good looks like.
- [ ] Every case has `hurts` set, before any run.
- [ ] The pass rule in `cases/metric.json` is in plain words a stranger could apply.
- [ ] It is frozen, and it was frozen before the product was good.

| | |
|---|---|
| Cases | |
| Frozen at (the first 12 characters of the hash) | |
| Times re-opened, and why | |

## E. Tracing and cost, from the first run

- [ ] Every model call writes a trace line. (`traces.jsonl`)
- [ ] Every request writes a trace line with its tokens and its time.
- [ ] My provider's prices are in `product/product.json`, so a run has a dollar cost.
- [ ] I know what is in my traces. My user's inputs are in them.

| | |
|---|---|
| Where the traces live | |
| Who can read them | |
| Cost of one pass over the test set | |

## F. Before anyone else opens it

- [ ] `PRODUCT_SECRET` is set wherever the product is reachable from outside my laptop.
- [ ] The key is in the environment. It is not in the image, the repository or a screenshot.
- [ ] `budget.max_rounds` and `budget.max_tokens` are set to numbers I chose.
- [ ] I have a plan for a slow model and for no network.

## Done when

The suite's run is on record at 100%, and a frozen test set is ready for Lab 2.
