Title: hermes /learn driver: opt-in coverage mode for the memory writer
Branch: Vedant2100/frontiermemory feat/hermes-learn-coverage (stacked on feat/hermes-memory-routing)

One commit adds `--coverage` to the Hermes `/learn` driver. It depends on the robustness and routing PRs, so its own diff is the top commit.

## Why the stock writer misses most of the corpus

We ran FrontierMemory with 15 tasks × 10 conditions × 3 attempts, using a local Qwen 27B writer, on FrontierMemory `9af28c2f`.

- Generated notes barely moved task success: 6/45 with no memory, against 7, 4 and 8/45 with notes from three `/learn` runs.
- 19 of the 57 distinct missed requirements needed information the task didn't give. For 18 of them, the corpus held at least part of it, mostly in late turns where the person who set the task answered questions or asked for changes, or where the verifier gave feedback.
- Across three `/learn` runs, only 1 to 6 of the 19 reached the notes. The writer wrote its own parsers. These kept only the first user message, failed on two of the five log formats, and cut each record to 150 to 500 characters.

## Changes

- `hermes_corpus.py`, shipped next to the driver, renders each record to Markdown. The digest has every human turn in full (the request, follow-ups, answers to the agent's questions, verifier feedback, verdict), then the agent's final message and a capped timeline. It reads all five container formats in the v1.1 corpus and groups records by task in `INDEX.md` with PASS and FAIL counts. It does not change the raw files.
- The `/learn` request points the writer at the digest and asks it to:
  - cover every group with two or more records, and every record with follow-ups or feedback
  - take rules from passing runs
  - write one skill per task family, with a description that names the task
  - keep a coverage ledger
- After the first turn, one follow-up turn names any groups the ledger misses.
- Delegation is off, because subagents queue on a one-slot local server.
- MEMORY.md is written as routing entries (previous PR).

The Harbor agent gets a `coverage` option, which passes `--coverage` and uploads `hermes_corpus.py`. Without the option, the driver behaves exactly as before.

### Measurement

We ran 3 stock and 3 coverage-mode writer sessions, interleaved, on the same 2× RTX 3090 node:

| | Stock `/learn` | Coverage mode |
|---|---|---|
| Notes coverage of the 19 requirements, 0 to 5 (blind labels) | 0.71 (0.50, 1.64, 0.00) | 2.98 (2.26, 3.60, 3.10) |
| Key corpus passages the writer saw, 0 to 5 | 0.89 | 4.33 |
| Skills written | 1 general playbook each | 9, 21 and 9 |
| Minutes | 23 to 129 | 87 to 124 |

The difference is 2.27 (bootstrap 95% interval 1.28 to 3.26, one-sided permutation p = 0.05, the floor for 3 sessions per condition). These scores measure what the notes contain. We haven't yet measured whether task agents pass more tasks with them. The labellers flagged the coverage-mode notes on one requirement (awilix) in all three sessions, because the notes leave version bumps to the maintainer.

## Tests

`tests/test_hermes_coverage.py` uses a synthetic five-format corpus and checks:

- rendering across all five formats
- an answer placeholder is not treated as a human turn
- the ledger check for missed groups
- the coverage run: render, follow-up turn, delegation off, routing
- that the default mode is unchanged

After `uv sync --all-extras --all-groups`, the full suite passes (135 tests).
