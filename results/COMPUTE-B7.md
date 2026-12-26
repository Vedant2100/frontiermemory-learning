# Compute: writing memory ahead of time vs running the task

Counts from the trial summaries (`results/official/summary-<job>.jsonl`; fields `input_tokens`, `output_tokens`, `agent_started`, `agent_finished`), 45 valid trials per arm, one local model (qwen3.8 27B, Q4_K_M) on RTX 3090s. Input tokens are summed over every model request in a trial, so a long context is counted once per request; most of them are cache reads. No dollar or energy figures exist for these runs.

Check: for control, run 1, run 3 and run 4, all 180 summary rows equal the raw `result.json` in tokens (`agent_result.n_input_tokens`, `n_output_tokens`) and agent start and end times. The raw trial folders of control2, search and notes + search are still inside the VM and were not checked this way.

## At test time

| Arm | Passed | Input tokens per trial, mean / median | Output tokens per trial, mean | Agent minutes per trial, mean / median | Agent hours, 45 trials |
|---|---|---|---|---|---|
| No memory (Nov, control) | 6 | 3.43M / 1.26M | 41.5k | 17.1 / 9.6 | 12.8 |
| No memory (Dec, control2) | 3 | 3.40M / 1.21M | 41.6k | 16.8 / 9.8 | 12.6 |
| Notes, run 1 | 7 | 3.45M / 1.82M | 42.8k | 17.4 / 12.7 | 13.0 |
| Notes, run 3 | 4 | 3.08M / 1.14M | 39.7k | 15.4 / 9.0 | 11.6 |
| Notes, run 4 | 8 | 3.49M / 0.99M | 44.7k | 18.5 / 12.6 | 13.9 |
| Search | 10 | 3.42M / 1.26M | 41.1k | 18.1 / 9.2 | 13.6 |
| Notes (run 1) + search | 8 | 3.17M / 1.23M | 41.7k | 17.1 / 11.3 | 12.8 |

Per task, the ratio of an arm's mean input tokens to control2's has a median of 1.11 for search (range 0.40 to 2.07), 1.07 for notes + search, 1.05 for run 1 notes and 0.99 for the November control.

Search tools (`search-tool-calls-b7.jsonl`): used in 21 of 45 search trials (161 calls) and 16 of 45 notes + search trials (134 calls).

## Ahead of time

| What | Wall time | Input tokens (cached) | Output tokens | Source |
|---|---|---|---|---|
| /learn notes, run 1 | 21.8 min | 6.10M (5.98M) | 51.8k | fm-gen-run1 result.json; no subagent calls in its tool counts |
| /learn notes, run 3 | 23.9 min | 4.56M (4.44M) | 60.5k | fm-gen-run3 |
| /learn notes, run 4 | 20.3 min | 2.74M (2.66M) | 51.7k | fm-gen-run4 |
| Coverage writer B-1..B-6 | 54 to 124 min | 8.9M to 13.3M incl. cache reads | 123k to 212k | learnplus sessions, hermes-result.json `usage`; delegation is switched off in this writer (`DISABLED_TOOLSETS` includes "delegation"), so these counts are the whole session |
| Search index (FTS5 over 750 runs, 221 MB) | 14 s wall time on the login node: rebuilt Dec 26 with `official/fm_local/build_sessions_index.py`, byte-identical to the index the arms used (sha256 2de043a4…) | none: the builder imports no model or network code | none | search-arm/index-v3 |

## Reading

- Memory did not change test-time spend. Input-token totals per 45-trial set run from 138M (run 3 notes) to 157M (run 4 notes); the four arms of the latest comparison (control2, run 1 notes, search, notes + search) run from 143M to 155M.
- One /learn session costs about 4% of the input tokens and under 3% of the agent hours of a single 45-trial set, and is reused across every trial.
- The search arm needed only a 14-second index build ahead of time and spent about the same at test time; the agent used search in fewer than half its trials (21 of 45).
