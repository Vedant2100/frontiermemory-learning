hermes /learn driver: keep a timed-out session's output, take a base URL, optional MEMORY.md routing

Three commits to `src/frontier_memory/hermes_dream.py`, built on `6508416`. The first is a fix for runs that time out. The other two add an opt-in MEMORY.md format. For upstream they split into two PRs: `fix/hermes-learn-robustness` (commit 1) and `feat/hermes-memory-routing` (commits 2 and 3, stacked on commit 1).

## Background: what our FrontierMemory audit found

We ran this driver with 15 tasks × 10 conditions × 3 attempts, using a local Qwen 27B writer. The audit ran FrontierMemory `9af28c2f`.

- 164 misses were on requirements the task didn't give, in the arms that used generated notes. In 9 of them the notes weren't advertised, and in another 9 the notes were saved but never opened.
- When the notes fully covered a check, agents met it in 42 of 42 cases when they opened the relevant file and 18 of 18 when the notes were pasted into the prompt. They met it in 20 of 41 cases when they opened no memory file. Agents chose whether to open notes, so this is observational.
- We held one note set fixed and changed only how it was delivered. Fully covered checks were met 50% of the time with notes only on disk, 83% with the skill index, and 100% with read-first or pasted notes. Most of that gap comes from two tasks.
- One writer session hit the 6-hour limit after 127 first-byte timeouts. It left logs and no skills.

## Commit 1: round log, deadline and base URL

- The driver writes `hermes-result.json` at the start with `"error": "running"`, so an interrupted session still leaves a record.
- It passes `step_callback` to `AIAgent` and appends each tool round to `logs/rounds.jsonl` as the round finishes.
- `--deadline-sec` (or `FM_HERMES_DEADLINE_SEC`) starts a timer. When the timer fires, it calls `agent.interrupt(..., hard_cancel=True)`, and the driver exports the skills written so far with `"partial": true` in the result. The default is 0, which turns the deadline off.
- `FM_HERMES_BASE_URL` overrides the hard-coded OpenAI and Anthropic URLs in `provider_route`, so a local model runs without patching the driver.

Today the driver writes the result, the trajectory and the skills only after the turn returns. A session that hits the harness time limit therefore leaves logs and no skills.

## Commits 2 and 3: optional MEMORY.md routing

The task agent gets MEMORY.md in every system prompt. The driver fills it with a bare list of skill links. The skill index cuts descriptions to 60 characters, and the agent is told to load a skill only when it lacks the knowledge.

With `--memory-routing` (or `FM_HERMES_MEMORY_ROUTING=1`), `routing_index` writes one entry per skill instead: ``Learned skill `name` (skills/path/SKILL.md): <description>. Before starting a matching task, load it with skill_view("name").`` Entries are joined with Hermes's `§` memory delimiter, and descriptions are shortened so the index fits the 2,200-character default memory budget. In three of our sessions with 9 to 21 skills, the index came to 2,188 to 2,196 characters.

Without the flag, MEMORY.md is written exactly as before. The default leaves the official benchmark arm unchanged, because routing changes what the task agent sees.

## Tests

`tests/test_hermes_dream.py` is new. It uses fake Hermes modules and has four tests:

- rounds are logged as they happen
- a hanging session is interrupted at the deadline, and the skills written so far are exported
- `FM_HERMES_BASE_URL` overrides the provider URL
- the routing index has one `skill_view` entry per skill and stays within budget

After `uv sync --all-extras --all-groups`, the full suite passes: 128 tests on commit 1 alone and 129 on all three.

Write-up and evidence: https://github.com/Vedant2100/frontiermemory-learning/tree/learn-plus-writeup/followup/learn-plus
