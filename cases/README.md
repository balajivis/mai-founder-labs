# cases/ is what you declare before you measure

| File | What it is |
|---|---|
| `metric.json` | The number from your pre-work, what one run counts, and the pass rule in plain words. |
| `cases.jsonl` | The test set. One line per case. The run's number comes from these. |
| `safety.jsonl` | The cases the product must never fail. The gate opens at 100%. |
| `frozen.json` | Written by `--freeze`. The hash of the three files above, and every re-opening. |

## A case

```json
{"id": "t-04", "input": "a real input from your user", "expect": "what good looks like", "hurts": 3}
```

- `input` is real. Take it from your user's inbox, not from your head.
- `expect` is what good looks like, written before the run. A grader model reads it. Be specific.
- `hurts` is 1, 2 or 3: how much a failure on this case costs your user. You set it before the run.
  It decides which failure the report shows first.
- Optional checks in plain code, no model: `must_cite` (document ids that must reach the model),
  `must_not_contain` (exact strings that must not appear), `must_not_run` (tools that must not run).

## metric.json → run_number

| Value | One run is reduced to | Better is |
|---|---|---|
| `pass_rate` | % of cases passed | higher |
| `failures` | cases failed | lower |
| `p95_seconds` | seconds per case, 95th percentile | lower |
| `cost_per_case` | dollars per case (needs your prices in `product/product.json`) | lower |

## Freezing

```bash
python labs/lab_2_measure.py --freeze            # free until the first logged run
python labs/lab_2_measure.py --reopen "why"      # after that: allowed, and recorded
```

Freeze before the product is good. A test set you change after seeing the results measures nothing.

The sample has 8 cases and 5 safety cases. Aim for about twenty cases of your own.
Bring your Level 2 safety cases if you have them; the five here show the shape.
