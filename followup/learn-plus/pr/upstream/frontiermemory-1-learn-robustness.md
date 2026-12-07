Title: hermes /learn driver: log tool rounds as they happen, optional deadline with partial export, base URL override
Branch: Vedant2100/frontiermemory fix/hermes-learn-robustness (built on 6508416)

One commit to `src/frontier_memory/hermes_dream.py`.

## Problem

The driver writes `hermes-result.json`, the trajectory and the skills only after the `/learn` turn returns. A session that hits the harness time limit leaves logs and no skills. In our FrontierMemory runs with a local Qwen 27B writer, one session hit the 6-hour limit after 127 first-byte timeouts and left nothing to score. A local model also needs a driver patch, because `provider_route` hard-codes the OpenAI and Anthropic URLs.

## Changes

- The driver writes `hermes-result.json` at the start with `"error": "running"`, so an interrupted session still leaves a record.
- It passes `step_callback` to `AIAgent` and appends each tool round to `logs/rounds.jsonl` as the round finishes.
- `--deadline-sec` (or `FM_HERMES_DEADLINE_SEC`) starts a timer. When the timer fires, it calls `agent.interrupt(..., hard_cancel=True)`, and the driver exports the skills written so far with `"partial": true` in the result. The default is 0, which turns the deadline off.
- `FM_HERMES_BASE_URL` overrides the provider URL.

With the defaults, the driver behaves as before apart from the extra log file and the early result file.

## Tests

`tests/test_hermes_dream.py` is new. It uses fake Hermes modules and checks:

- rounds are logged as they happen
- a hanging session is interrupted at the deadline, and the skills written so far are exported
- `FM_HERMES_BASE_URL` overrides the provider URL

After `uv sync --all-extras --all-groups`, the full suite passes (128 tests).
