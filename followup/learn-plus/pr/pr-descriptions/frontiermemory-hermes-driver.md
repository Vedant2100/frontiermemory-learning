hermes /learn driver: opt-in coverage mode for the memory writer, plus timed-out session output and MEMORY.md routing

Four commits to the Hermes `/learn` driver, built on `6508416`. The main one is an opt-in coverage mode for the memory writer. Our FrontierMemory audit found the stock writer reads little of the corpus, and in blind labelling this mode raised coverage of the requirements tasks don't state from 0.71 to 2.98 out of 5. For upstream this splits into three stacked PRs: `fix/hermes-learn-robustness`, `feat/hermes-memory-routing` and `feat/hermes-learn-coverage`.

## Why the stock writer misses most of the corpus

We ran FrontierMemory with 15 tasks × 10 conditions × 3 attempts, using a local Qwen 27B writer, on FrontierMemory `9af28c2f`.

- Generated notes barely moved task success: 6/45 with no memory, against 7, 4 and 8/45 with notes from three `/learn` runs.
- 19 of the 57 distinct missed requirements needed information the task didn't give. For 18 of them, the corpus held at least part of it, mostly in late turns where the person who set the task answered questions or asked for changes, or where the verifier gave feedback.
- Across three `/learn` runs, only 1 to 6 of the 19 reached the notes. The writer wrote its own parsers. These kept only the first user message, failed on two of the five log formats, and cut each record to 150 to 500 characters.

## Commit 4: coverage mode (`--coverage`)

- `hermes_corpus.py`, shipped next to the driver, renders each record to Markdown. The digest has every human turn in full (the request, follow-ups, answers to the agent's questions, verifier feedback, verdict), then the agent's final message and a capped timeline. It reads all five container formats in the v1.1 corpus and groups records by task in `INDEX.md` with PASS and FAIL counts. It does not change the raw files.
- The `/learn` request points the writer at the digest and asks it to:
  - cover every group with two or more records, and every record with follow-ups or feedback
  - take rules from passing runs
  - write one skill per task family, with a description that names the task
  - keep a coverage ledger
- After the first turn, one follow-up turn names any groups the ledger misses.
- Delegation is off, because subagents queue on a one-slot local server.
- MEMORY.md is written as routing entries (commit 3).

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

## Commit 1: timed-out sessions keep their output

- The driver writes `hermes-result.json` at the start with `"error": "running"`.
- It appends each tool round to `logs/rounds.jsonl` as the round finishes.
- `--deadline-sec` (or `FM_HERMES_DEADLINE_SEC`) interrupts the session and exports the skills written so far, with `"partial": true`. It is off by default.
- `FM_HERMES_BASE_URL` overrides the provider URL for local models.

Without this, a session that hits the harness limit leaves logs and no skills. One of our writer sessions did that after 127 first-byte timeouts.

## Commits 2 and 3: optional MEMORY.md routing (`--memory-routing`)

MEMORY.md is in every task-agent system prompt, but the driver fills it with bare skill links. With the flag, it holds one entry per skill: ``Learned skill `name` (skills/path/SKILL.md): <description>. Before starting a matching task, load it with skill_view("name").`` The entries fit the 2,200-character memory budget. In the audit, when notes fully covered a check, agents met it in 42 of 42 cases when they opened the note and 20 of 41 when they opened none. That comparison is observational. The flag is off by default, so the official arm stays comparable with earlier submissions.

## Tests

- `tests/test_hermes_dream.py`: round log, deadline export, base URL, routing index.
- `tests/test_hermes_coverage.py` uses a synthetic five-format corpus and checks:
  - rendering across all five formats
  - an answer placeholder is not treated as a human turn
  - the ledger check for missed groups
  - the coverage run: render, follow-up turn, delegation off, routing
  - that the default mode is unchanged

After `uv sync --all-extras --all-groups`, the full suite passes (135 tests).

Write-up and evidence: https://github.com/Vedant2100/frontiermemory-learning/tree/learn-plus-writeup/followup/learn-plus
