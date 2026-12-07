Title: hermes /learn driver: optional MEMORY.md routing to learned skills
Branch: Vedant2100/frontiermemory feat/hermes-memory-routing (stacked on fix/hermes-learn-robustness)

Three commits to `src/frontier_memory/hermes_dream.py`. This depends on the robustness PR, and its diff is the two commits above that one.

## Problem

The task agent gets MEMORY.md in every system prompt, and the driver fills it with a bare list of skill links. The skill index cuts descriptions to 60 characters, and Hermes tells the agent to load a skill only when it lacks the knowledge.

In our audit of FrontierMemory (15 tasks × 10 conditions × 3 attempts, local Qwen 27B writer), there were 164 misses on requirements the task didn't give, in the arms that used generated notes. In 9 of them the notes weren't advertised, and in another 9 they were saved but never opened. When the notes fully covered a check, agents met it in 42 of 42 cases when they opened the relevant file and 20 of 41 when they opened no memory file. With one note set held fixed, fully covered checks were met 50% of the time with notes only on disk, 83% with the skill index, and 100% with read-first or pasted notes. Agents chose whether to open notes, and most of the gap comes from two tasks, so this is observational.

## Changes

With `--memory-routing` (or `FM_HERMES_MEMORY_ROUTING=1`), `routing_index` writes one entry per skill: ``Learned skill `name` (skills/path/SKILL.md): <description>. Before starting a matching task, load it with skill_view("name").`` Entries are joined with Hermes's `§` memory delimiter, and the index always fits Hermes's 2,200-character default memory budget. Descriptions shrink first, then entries switch to a compact `skill_view("name") before a task like: <description>` form, then to names only. A real coverage-mode session wrote 16 skills. Before the third commit its index came to 3,663 characters; with it, 1,769.

The flag is off by default, and without it MEMORY.md is written exactly as before. Routing changes what the task agent sees, so leaving it off keeps the official benchmark arm comparable with earlier submissions.

## Tests

New tests check that the routing index has one `skill_view` entry per skill and stays within the budget for 1 to 400 skills. After `uv sync --all-extras --all-groups`, the full suite passes (135 tests).
