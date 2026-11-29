# The decisions record

*Day 1, second session: Architecture, Model and Build-vs-Buy. Forge step: The brief.*

On demo day an engineer will ask why that model, why that integration, why you built
retrieval instead of buying it. Write the answers now, while they are fresh.

Every decision has three parts: what you chose, why, and what would change it.
A decision with no "what would change it" is a habit, not a decision.

## 1. The cut

| | |
|---|---|
| The smallest version (what v0 does, in one or two sentences) | |
| Not this weekend (every good idea you are leaving out on purpose) | |

## 2. The architecture: the spine

Three parts, end to end, and nothing more by demo day.

| Part | What you chose | Why | What would change the decision |
|---|---|---|---|
| Retrieval: what it knows | | | |
| Agent: what it does | | | |
| Interface: how a user meets it | | | |

## 3. The model

| | |
|---|---|
| The model you would run this product on | |
| Why that one: cost | |
| Why that one: latency | |
| Why that one: context size | |
| Why that one: where the data goes (residency) | |
| The public benchmark closest to your user's work, and what it says | |
| What would change the decision | |

A benchmark rates the model. Your test set rates the product.

During the class the kit calls the class proxy, which serves one model. This section is
about the product you would run after the class. The code passes an alias; the name
lives in the environment (`PRODUCT_MODEL`), so changing your mind is a one-line change.

## 4. Build, buy or borrow

Decide every row. Borrow means open source, or a free tier you do not own.
Buying the boring parts is how a weekend ships.

| Part | Build, buy or borrow | Why | What would change the decision |
|---|---|---|---|
| Retrieval | | | |
| Agent orchestration | | | |
| Interface | | | |
| Guardrails | | | |
| Tracing and evals | | | |
| Hosting | | | |

The kit gives you a small version of the first five to start from. Using it is a
"borrow". Say so, and say when you would replace it.

## 5. One real integration

The line between a lab and a product. Pick the one that puts the product where your
user already works.

| | |
|---|---|
| Kind | a webhook · MCP · a system of record |
| Which one, exactly | |
| The real event you will show it working on | |
| Why this one | |
| What would change the decision | |

## 6. Cost, before you build

| | |
|---|---|
| Expected cost per request | |
| Requests per user per week | |
| Cost per user per month, today | |
| The same at ten times the volume | |
| What the user would pay, or what it saves them | |

A feature that costs more than the user pays is not a feature.

## Done when

The one-page brief in the Forge is complete, and you have run its reviewer:
"product, or a bigger lab?" Answer its questions before Lab 1.
