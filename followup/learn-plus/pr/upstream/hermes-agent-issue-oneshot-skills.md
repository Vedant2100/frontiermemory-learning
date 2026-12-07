Title: One-shot skills prompt and 60-character index keep learned skills closed
Filed on our fork: https://github.com/Vedant2100/hermes-agent/issues/2

In a one-shot session (`hermes chat -q`, `--oneshot`, `hermes -z`), the `## Skills` prompt is replaced by `ONESHOT_SKILLS_LOAD_GUIDANCE` in `agent/oneshot_footprint.py`. It tells the agent to load a skill "only when it carries domain knowledge you lack for THIS task". Benchmark harnesses run task agents this way. Harbor's Hermes agent calls `hermes --yolo chat -q`, which is how FrontierMemory evaluates memory.

The agent can't know whether a skill holds knowledge it lacks until it opens the skill. All it sees is the index entry, and descriptions there are cut to 60 characters by default (`SKILL_PROMPT_DESC_LIMIT`, adjustable with `skills.index_desc_limit`). So learned skills that hold a project's unwritten conventions tend to stay closed.

## What we saw

This comes from our audit of FrontierMemory: 15 tasks × 10 conditions × 3 attempts, with Hermes at `d923a5eb`, skills written by `/learn`, and task agents in one-shot mode.

- In 9 misses, the notes held what the check needed, but the agent never opened them.
- When the notes fully covered a check, agents met it in 42 of 42 cases when they opened the relevant skill and 20 of 41 when they opened no memory file. Agents chose whether to open notes, so this is observational.
- We held one note set fixed and changed only how it was delivered. Fully covered checks were met 50% of the time with notes only on disk, 83% with the skill index, and 100% when the agent was told to read them first or had them pasted into the prompt. Most of that gap comes from two tasks.

Current main still has the same one-shot guidance and the same 60-character default.

## Possible changes

1. Let the one-shot guidance favour skills the user or a `/learn` run wrote over bundled process skills. For example: "load any learned skill whose description matches this task". The existing advice to skip general process skills could stay.
2. Raise the default index description limit for one-shot sessions, or for skills under the learned category, so the description names the task.
3. Skip the knowledge-gap test when a skill's description names the task's repository, product or file.

Related: #110946 makes `/learn` check description length with a tool. That keeps descriptions within the limit, but doesn't change whether a 60-character description is enough for the agent to choose a skill.

Workaround on the FrontierMemory side: an opt-in MEMORY.md routing mode that names each learned skill and when to load it (https://github.com/Vedant2100/frontiermemory/pull/1). Write-up: https://github.com/Vedant2100/frontiermemory-learning/tree/main/followup/learn-plus
