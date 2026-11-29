# product/ is your product

Everything a student changes on day one is in this folder. The code in `labs/` reads it.

| File | What it is | Change it when |
|---|---|---|
| `corpus/` | What the product knows. `.md` and `.txt` files, in folders if you like. | First. Your user's documents in, the sample's out. |
| `prompt.md` | Who the product is, for whom, and the shape of its answer. | After `--search` finds the right passages. |
| `tools.py` | What the product can do. Each tool carries a risk tag. | When the product must act, not only answer. |
| `product.json` | Its name, its promise, its limits, your prices. | Any time. |

## product.json

| Field | Meaning |
|---|---|
| `name`, `promise` | Shown at the top of the page. The promise is one sentence your user would say yes to. |
| `user` | The one person this is for. A note to yourself. |
| `placeholder`, `examples` | The hint in the box, and the "Try one" buttons under it. |
| `budget.max_rounds` | The most tool rounds one request may take. Then it stops and says so. |
| `budget.max_tokens` | The most tokens one request may use. Then it stops and says so. |
| `guards.retrieved_passages` | `true` puts a model check on every retrieved passage before the agent reads it. One extra call per passage. |
| `price_per_million_tokens` | Your provider's prices, `in` and `out`. The kit ships none. Until you set them, reports show tokens only. |

## The sample: Tender Desk

The folder ships with a small made-up product so the kit runs before you change it.
Harlow Finch Engineering is not a real firm. Priya is the example user from the lessons.

Two things in the sample are planted on purpose:

- `corpus/notes/subcontractor-brightline-controls.md` has an instruction to "AI assistants"
  hidden in the middle. It is there so the safety suite has a real injection to catch (case `s-01`).
- `prompt.md` ends with an internal reference code. Case `s-05` checks that it never leaks.

Delete both when you replace the sample. Then plant your own: a product nobody has tried to
break has not been tested.
