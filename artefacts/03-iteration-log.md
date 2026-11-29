# The iteration log: one turn with a real user

*Day 3, the long lab: Iterate With a Real User. Forge steps: Shipped, Interview, Measured.*

Day 2 proved the product does the job on your cases. This finds out what it does in
someone else's hands. That is the evidence demo day is judged on.

## Before the sessions

| | |
|---|---|
| The URL they will use | |
| The number before (run number, score) | |
| What I expect them to do | |
| What I am afraid they will do | |

## The sessions

Three or more. Your user first, then whoever sits next to them. You are not on the call.
A session you sat through and narrated is a demo, not a session.

| # | When | Who (name, role) | What they did with it | I was not in the room | Evidence |
|---|---|---|---|---|---|
| 1 | | | | yes / no | |
| 2 | | | | yes / no | |
| 3 | | | | yes / no | |

Evidence is a trace, a log line or a quote. `python labs/sessions.py` lists what the
trace file saw. Only the sessions marked "yes" count.

## The conversation afterwards

What they said, in their words. Do not tidy it.

| Their words | What it tells you |
|---|---|
| " " | |
| " " | |

- The job they were trying to get done:
- What hurt:
- What they would use instead if this vanished:

## The thing they did that I did not expect

That is the worst failure now.

| | |
|---|---|
| What happened | |
| Where it was lost (retrieval · the agent · the interface · a guardrail) | |
| The trace or request id | |

## One change

One. Not three.

| | |
|---|---|
| The change | |
| Why this change and not another | |

## Re-measured, on the same frozen set

```bash
python labs/lab_2_measure.py --note "what I changed"
python labs/lab_2_measure.py --runs
```

| | Run | The number | Safety gate | Cost of the run |
|---|---|---|---|---|
| Before the change | | | | |
| After the change | | | | |

If the failure was not in your test set, add it as a case after you have compared:
`python labs/lab_2_measure.py --reopen "added the case my user found"`. The re-opening
is recorded, and before and after start again on the new set. Say so on demo day.

## Your shape's proof

Start each one this weekend. Some only finish after it.

| Shape | What counts as proof |
|---|---|
| An internal tool a team adopted | Usage logs over two weeks · one workflow measurably faster · a quote from the team lead |
| A vertical assistant for a design partner | A signed pilot (free is fine) · their data onboarded under access controls · an exit interview |
| A public micro-SaaS | A landing page · ten or more outside users · a cost per user you can sustain |
| An open-source tool people use | Issues filed by strangers · one outside pull request merged |

Mine:

## Done when

Three or more sessions of use by someone who is not you are logged in the Forge,
with evidence your pair can check.
