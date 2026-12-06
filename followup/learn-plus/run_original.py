#!/usr/bin/env python3
"""Condition A: the official FrontierMemory Hermes /learn driver, unchanged, with the two additions the
study's own adapter made (model calls to the local server in FM_LOCAL_BASE_URL) and one measurement hook
applied to every condition: each tool round is appended to <logs>/rounds.jsonl as it completes, so a
timed-out session still leaves a record of what the writer read. The hook reads; it changes no message,
tool or setting.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hermes_dream


def _log_dir(argv: list[str]) -> Path:
    return Path(argv[argv.index("--logs") + 1]) if "--logs" in argv else Path("/logs/agent")


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    logs = _log_dir(argv)
    logs.mkdir(parents=True, exist_ok=True)
    rounds_path = logs / "rounds.jsonl"

    def step(api_call_count, prev_round):
        if prev_round:
            with rounds_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps({"t": time.time(), "api_call": api_call_count, "round": prev_round},
                                    ensure_ascii=False, default=str) + "\n")

    official_route = hermes_dream.provider_route
    hermes_dream.provider_route = lambda model: {**official_route(model), "base_url": os.environ["FM_LOCAL_BASE_URL"]}
    import run_agent
    official_agent = run_agent.AIAgent

    class LoggedAgent(official_agent):
        def __init__(self, *args, **kwargs):
            kwargs.setdefault("step_callback", step)
            super().__init__(*args, **kwargs)

    run_agent.AIAgent = LoggedAgent
    return hermes_dream.main(argv)


if __name__ == "__main__":
    raise SystemExit(main())
