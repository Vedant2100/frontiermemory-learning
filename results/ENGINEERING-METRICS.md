# Engineering metrics from the recorded runs

Collected 2026-12-29 from what the runs already recorded. No new runs.

Sources:
- `results/official/summary-fm-tasks-*.jsonl`: every arm, including the three December arms.
- `results/official/search-tool-calls-b7.jsonl`: the two search arms.
- Raw trial files for the ten older arms, in the private extract: `result.json` and `agent/trajectory.json`.

The December arms' raw trial files are still on the node that is down. Rows built from raw files therefore cover the ten older arms only, and say so.

Counts are per arm. Where a figure spans arms, it is a range over the arms, not a sum.

## Highlights

1. **Most tokens go to tries that fail.**
   - In every arm, 83% to 99% of input tokens were spent on failed tries.
   - Failed tries ran a median of 23 to 44.5 agent steps. Passed tries ran 9 to 20.5.
   - Passed tries may simply be the easier tasks, so this does not show that stopping early would save a pass. It does show where the bill goes.
2. **The 150M tokens per set are almost all re-reads.**
   - 97.8% to 98.1% of input tokens were cache reads.
   - The median model call sent about 52k tokens of context.
   - Output was 1.2% to 1.4% of input.
3. **The agent mostly did not use its memory.**
   - Search tools were used in 21 of 45 tries (search arm) and 16 of 45 (notes + search). That was mostly on the business-analysis tasks (Brightpath, Eurogrid, AutomationBench) and word2vec, and never on the two changelog coding tasks (cattrs, cookie-store).
   - Tries that searched passed about as often as tries that did not: 5/21 vs 5/24 in the search arm, 3/16 vs 5/29 in notes + search.
   - Notes were opened (`skill_view` at least once) in 14 of 45 tries for run 1, 12 for run 3 and 23 for run 4. In the read-first arm, whose prompt told the agent to read the notes first, 26 of 45 opened one.
4. **One task's three tries differ a lot.**
   - Max/min input tokens across the 3 tries of a task: median 1.8x, 90th percentile 4.4x (195 task-arm groups).
   - This variation is why arm totals move by about 10M tokens by chance (see the spend slide).

## Table

| Metric | Value | Scope |
|---|---|---|
| Input tokens that were cache reads | 97.8% to 98.1% per arm | 10 older arms (raw) |
| Context per model call, median | about 52k tokens | 10 older arms (raw) |
| Output / input tokens | 1.2% to 1.4% per arm | all 13 arms |
| Input tokens spent on failed tries | 83% to 99% per arm (no memory Dec 92%, notes run 1 98%, search 89%, notes + search 96%) | all 13 arms |
| Agent steps per try, median | passed 9 to 20.5, failed 23 to 44.5, per arm | 10 older arms (raw) |
| Longest try | 207 steps (no pass among tries of 150+ steps) | 10 older arms (raw) |
| Terminal commands exiting non-zero | 10% (719 of 7,049) | 10 older arms (raw) |
| Tool mix, no-memory arm | terminal 29%, task app calls 29%, file edits 22%, file reads 11%, file search 3% | control (raw) |
| Token spread across 3 tries of one task | median 1.8x, p90 4.4x | all 13 arms |
| Search tool used | 21/45 (search), 16/45 (notes + search) | December arms |
| Search calls when used | median 8 (max 14) and 7.5 (max 19) | December arms |
| Search calls by tool | search 83, read 66, SQL 12 (search arm); read 58, search 57, SQL 19 (notes + search) | December arms |
| Search tool errors | 1 of 161, 2 of 134 | December arms |
| Tries that opened a note | run 1 14/45, run 3 12/45, run 4 23/45, read-first 26/45, placebo 3/45, no memory 1/45 (Hermes's bundled skills) | 10 older arms (raw) |
| Setup and grading overhead per try, median | environment 13 to 19 s, agent setup 41 to 108 s (blend highest), verifier 31 to 34 s | 10 older arms (raw) |
| Agent wall time per try, median | passed 3.9 to 9.2 min, failed 9.7 to 19.3 min, per arm | all 13 arms |
| Trials ending in an exception | 0 in every arm | all 13 arms |

"Task app calls" are Hermes's batched `tool_call` to a task's own tools (mail, CRM, process polling). They come almost entirely from the eight business tasks.

## Not recorded, or not usable here

- Serving logs (`~/fm-extract-20261116/search-arm/serving-*`) cover smoke and preflight sessions on Dec 8 to 11, not the counted December arms, so they are not attributed to arms. In those logs no request was truncated, the median context was 87k tokens (max 197k, against a 262k limit), and generation ran at a median of 54 tokens/s.
- GPU utilisation, energy and dollar cost were not recorded per trial.
- Step counts, cache share and tool mix for the three December arms will come with the raw files once the node is back.
