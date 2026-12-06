hermes /learn driver: keep a session's output when it times out, take a base URL, route the task agent to learned skills

Two commits to `src/frontier_memory/hermes_dream.py`.

## 1. Round log, deadline and base URL

- The driver writes `hermes-result.json` at the start with `"error": "running"`, so an interrupted session still leaves a record.
- It passes `step_callback` to `AIAgent` and appends each tool round to `logs/rounds.jsonl` as the round finishes.
- `--deadline-sec` (or `FM_HERMES_DEADLINE_SEC`) starts a timer. When it fires, the timer calls `agent.interrupt(..., hard_cancel=True)` and the driver exports the skills written so far, with `"partial": true` in the result. The default is 0, which leaves the deadline off.
- `FM_HERMES_BASE_URL` overrides the hard-coded OpenAI and Anthropic URLs in `provider_route`. This lets a local model run without patching the driver.

Without these, a session that hits the harness time limit leaves logs and no skills, because the driver writes the result, the trajectory and the skills only after the turn returns. One of our 6-hour runs ended that way.

## 2. MEMORY.md routes to each skill

The task agent gets MEMORY.md in every system prompt. Right now the driver fills it with a bare list of skill links. The skill index cuts descriptions to 60 characters, and the agent is told to load a skill only when it lacks the knowledge. In our failure analysis, the notes went unopened on 6 tasks. Requirements that the notes covered were met 0.83 of the time with the plain index and 1.00 when the agent was nudged to open the notes or had them pasted in.

`routing_index` writes one entry per skill in this form: ``Learned skill `name` (skills/path/SKILL.md): <description>. Before starting a matching task, load it with skill_view("name").`` Entries are joined with Hermes's `§` memory delimiter. Descriptions are shortened so the index stays within the 2,200-character default memory budget. Across three sessions with 9 to 21 skills, the index came to 2,188 to 2,196 characters.

## Tests

The new `tests/test_hermes_dream.py` uses fake Hermes modules and has four tests:
- rounds are logged as they happen
- a hanging session is interrupted at the deadline and the skills written so far are exported
- `FM_HERMES_BASE_URL` overrides the provider URL
- the routing index has one `skill_view` entry per skill and stays within budget

The full suite passes (129) after `uv sync --all-extras --all-groups`.
