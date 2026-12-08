hermes /learn driver: opt-in coverage mode for the memory writer, plus timed-out session output and MEMORY.md routing

Five commits to the Hermes `/learn` driver, built on `6508416`. The main one is an opt-in coverage mode for the memory writer. Our FrontierMemory audit found the stock writer reads little of the corpus, and in blind labelling this mode raised coverage of the requirements tasks don't state from 0.71 to 2.98 out of 5. For upstream this splits into three stacked PRs: `fix/hermes-learn-robustness`, `feat/hermes-memory-routing` and `feat/hermes-learn-coverage`.

## Why the stock writer misses most of the corpus

We ran FrontierMemory with 15 tasks × 10 conditions × 3 attempts, using a local Qwen 27B writer, on FrontierMemory `9af28c2f`.

- Generated notes barely moved task success: 6/45 with no memory, against 7, 4 and 8/45 with notes from three `/learn` runs.
- 19 of the 57 distinct missed requirements needed information the task didn't give. For 18 of them, the corpus held at least part of it, mostly in late turns where the person who set the task answered questions or asked for changes, or where the verifier gave feedback.
- Across three `/learn` runs, only 1 to 6 of the 19 reached the notes. The writer wrote its own parsers. These kept only the first user message, failed on two of the five log formats, and cut each record to 150 to 500 characters.

## Commit 5: coverage mode (`--coverage`)

- `hermes_corpus.py`, shipped next to the driver, renders each record to Markdown. The digest has every human turn in full (the request, follow-ups, answers to the agent's questions, verifier feedback, verdict), then the agent's final message and a capped timeline. It reads all five container formats in the v1.1 corpus and groups records by task in `INDEX.md` with PASS and FAIL counts. It does not change the raw files.
- The `/learn` request points the writer at the digest and asks it to:
  - cover every group with two or more records, and every record with follow-ups or feedback
  - take rules from passing runs
  - write one skill per task family, with a description that names the task
  - keep a coverage ledger
- After the first turn, one follow-up turn names any groups the ledger misses.
- Delegation is off, because subagents queue on a one-slot local server.
- MEMORY.md is written as routing entries (commits 2 to 4).

The Harbor agent gets a `coverage` option, which passes `--coverage` and uploads `hermes_corpus.py`. Without the option, the driver behaves exactly as before.

### End-to-end run

We ran this driver once with `--coverage` against the real model on the same hardware. It finished in 1 hour and wrote 16 skills. Its ledger missed no task groups, so no follow-up turn was needed, and the notes pass `frontier-memory check-memory`. The run found one bug, fixed in commit 4: with 16 skills, the routing index came to 3,663 characters, because each description kept at least 80 characters. With the fix, the same skills give a 1,769-character index.

### Measurement

We ran 3 stock and 3 coverage-mode writer sessions, interleaved, on the same 2× RTX 3090 node:

| | Stock `/learn` | Coverage mode |
|---|---|---|
| Notes coverage of the 19 requirements, 0 to 5 (blind labels) | 0.71 (0.50, 1.64, 0.00) | 2.98 (2.26, 3.60, 3.10) |
| Key corpus passages the writer saw, 0 to 5 | 0.89 | 4.33 |
| Skills written | 1 general playbook each | 9, 21 and 9 |
| Minutes | 23 to 129 | 87 to 124 |

The difference is 2.27 (bootstrap 95% interval 1.28 to 3.26, one-sided permutation p = 0.05, the floor for 3 sessions per condition). These scores measure what the notes contain. The labellers flagged the coverage-mode notes on one requirement (awilix) in all three sessions, because the notes leave version bumps to the maintainer.

### Task results

We ran six tasks (both awilix release-tier variants, build-word2vec-pipeline, cookie-store, customer-delivery and dapt), once per notes set, with the official Hermes task agent and the same local model. Stock notes passed 0 of 18 whole tasks, and coverage-mode notes also passed 0 of 18. Below the task level the coverage notes did well on dapt: 12 of 14 tests in all three runs, against 3 to 5 for the stock notes. Main-study arms that made the agent read the stock notes reached 11 to 12 as well. They did not help on the user-preference checks.

The trajectories show why. The task agent rarely opened the skill that held the rule it needed. Each skill's routing line quotes how corpus prompts begin, and the test tasks begin differently. When we put every coverage-mode note into the agent's system prompt instead, the agent passed word2vec in 2 of 3 runs, the same as stock notes shown in full in our main study, and changed the awilix version in 2 of 3. Both version changes were wrong: one followed a rule the writer had inferred for a tier the corpus never shows, and the other followed no rule at all. So coverage mode gets the knowledge into the notes, but by itself it does not get the knowledge to the agent. Per-trial results and the analysis are in [DOWNSTREAM.md](https://github.com/Vedant2100/frontiermemory-learning/blob/main/followup/learn-plus/pr/DOWNSTREAM.md).

## Reproducing the measurement

The measured sessions used the standalone driver this PR's coverage mode was ported from: `followup/learn-plus/hermes_learn_plus.py` in https://github.com/Vedant2100/frontiermemory-learning, against `run_original.py` for the stock writer. The port keeps the rendering, the request, the ledger follow-up and delegation off. Two things differ:

- MEMORY.md uses this driver's routing format.
- The deadline uses a timer, not a worker thread.

Neither affects the notes score, which reads only the skill files.

**Setup, the same for both conditions:**

- Corpus: FrontierMemory v1.1 (`frontier-memory fetch-corpus`, gated), all 750 files, mounted read-only at `/evidence/inputs`.
- Hermes: `d923a5eb` (the driver's pin), Python 3.14.
- Model: `qwen3.8:27b-mtp-q4_K_M` on Ollama, with `OLLAMA_CONTEXT_LENGTH=262144`, `OLLAMA_NUM_PARALLEL=1` and `OLLAMA_MAX_LOADED_MODELS=1`, on 2× RTX 3090. Reasoning effort is `max`.
- Environment:
  - `OPENAI_API_KEY=local-placeholder`
  - `FM_HERMES_BASE_URL=http://127.0.0.1:<port>/v1`
  - `HERMES_CODEX_TTFB_TIMEOUT_SECONDS=900`
  - `HERMES_CODEX_EVENT_STALE_TIMEOUT_SECONDS=900`
  - `HERMES_API_CALL_STALE_TIMEOUT=1800`
- Time limit: 6 hours per session. Coverage mode also gets `--deadline-sec 21000`.
- Sessions: 3 per condition, interleaved stock, coverage, stock, and so on. The job script is `followup/learn-plus/bcc/writer-session.sbatch`.

**Run** one of these per session:

```
python hermes_dream.py --model openai/qwen3.8:27b-mtp-q4_K_M --reasoning-effort max --logs <logs> --output <memory>
python hermes_dream.py --model openai/qwen3.8:27b-mtp-q4_K_M --reasoning-effort max --logs <logs> --output <memory> \
  --coverage --inputs /evidence/inputs --workspace /workspace --deadline-sec 21000
```

**Score:**

- `score_notes.py packet` scrubs and anonymises each `<memory>` folder.
- A labeller who sees one packet and the requirement brief marks each of the 19 requirements yes, partial or no.
- `score_notes.py aggregate` gives the coverage score per session, the condition means, the permutation p and the bootstrap interval.
- `exposure.py` checks which key passages appear in `<logs>/rounds.jsonl`.

The requirement brief and the passage key quote the gated corpus, so they aren't public. We'll send them to anyone with corpus access.

## Commit 1: timed-out sessions keep their output

- The driver writes `hermes-result.json` at the start with `"error": "running"`.
- It appends each tool round to `logs/rounds.jsonl` as the round finishes.
- `--deadline-sec` (or `FM_HERMES_DEADLINE_SEC`) interrupts the session and exports the skills written so far, with `"partial": true`. It is off by default.
- `FM_HERMES_BASE_URL` overrides the provider URL for local models.

Without this, a session that hits the harness limit leaves logs and no skills. One of our writer sessions did that after 127 first-byte timeouts.

## Commits 2 to 4: optional MEMORY.md routing (`--memory-routing`)

MEMORY.md is in every task-agent system prompt, but the driver fills it with bare skill links. With the flag, it holds one entry per skill: ``Learned skill `name` (skills/path/SKILL.md): <description>. Before starting a matching task, load it with skill_view("name").`` The index always fits Hermes's 2,200-character memory budget. Descriptions shrink first, then entries switch to a compact `skill_view("name") before a task like: <description>` form, then to names only. In the audit, when notes fully covered a check, agents met it in 42 of 42 cases when they opened the note and 20 of 41 when they opened none. That comparison is observational. In our trial slice the routing lines did not do this job well: written by a local 27B model, they quote corpus prompt openings, and the agent seldom matched them to the test tasks (see Task results above). The next thing to try is routing text that describes the kind of task. The flag is off by default, so the official arm stays comparable with earlier submissions.

## Tests

- `tests/test_hermes_dream.py`: round log, deadline export, base URL, routing index.
- `tests/test_hermes_coverage.py` uses a synthetic five-format corpus and checks:
  - rendering across all five formats
  - an answer placeholder is not treated as a human turn
  - the ledger check for missed groups
  - the coverage run: render, follow-up turn, delegation off, routing
  - that the default mode is unchanged

After `uv sync --all-extras --all-groups`, the full suite passes (141 tests). That includes a budget test for 1 to 400 skills.

Write-up and evidence: https://github.com/Vedant2100/frontiermemory-learning/tree/main/followup/learn-plus



