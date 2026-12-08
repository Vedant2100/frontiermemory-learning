"""fm-sessions: the search arm's tools (results/preregistration-arms.md, amendment B6).

Registers sessions_list, sessions_search, sessions_read and sessions_query, a port of the Hatchery/Tardigrade
multiSessionLog library (sessions_logic.py), over a read-only SQLite index of the corpus.

The pinned Hermes (d923a5eb) hides every plugin tool behind its tool_search bridge; Hatchery's agent calls these tools
directly. register() therefore adds the four names to toolsets._HERMES_CORE_TOOLS, the list Hermes reads to decide
which tools stay in the model-visible array. No other tool's visibility changes.

Environment (set by fm_local.search_hermes): FM_SESSIONS_INDEX = the uploaded index.sqlite; FM_SESSIONS_LOG = a folder
for fm-sessions-metrics.json (per-tool call counts, error counts and result sizes; never queries or results; rewritten
after every call so a killed agent still leaves it).
"""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path

_spec = importlib.util.spec_from_file_location("fm_sessions_logic", Path(__file__).with_name("sessions_logic.py"))
logic = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(logic)

TOOLSET = "fm_sessions"
METRICS: dict = {"registered": False, "direct": False, "fts5": None, "index_found": None, "calls": {}, "errors": {}, "result_chars": {}}


def _write_metrics() -> None:
    log = os.environ.get("FM_SESSIONS_LOG")
    if not log:
        return
    path = Path(log) / "fm-sessions-metrics.json"
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(METRICS, sort_keys=True))
    os.replace(tmp, path)


def _handler(name: str):
    def handle(args: dict, **_) -> str:
        METRICS["calls"][name] = METRICS["calls"].get(name, 0) + 1
        try:
            out = json.dumps(logic.HANDLERS[name](os.environ["FM_SESSIONS_INDEX"], **(args or {})), ensure_ascii=False)
        except Exception as e:
            METRICS["errors"][name] = METRICS["errors"].get(name, 0) + 1
            out = json.dumps({"error": f"{type(e).__name__}: {e}"})
        METRICS["result_chars"][name] = METRICS["result_chars"].get(name, 0) + len(out)
        _write_metrics()
        return out
    return handle


def register(ctx):
    METRICS["fts5"] = logic.fts5_available()
    METRICS["index_found"] = Path(os.environ.get("FM_SESSIONS_INDEX", "")).is_file()
    for name in logic.HANDLERS:
        ctx.register_tool(name=name, toolset=TOOLSET,
                          schema={"name": name, "description": logic.DESCRIPTIONS[name],
                                  "parameters": logic.PARAMETERS[name]},
                          handler=_handler(name), description=logic.DESCRIPTIONS[name])
    import toolsets
    for name in logic.HANDLERS:
        if name not in toolsets._HERMES_CORE_TOOLS:
            toolsets._HERMES_CORE_TOOLS.append(name)
    METRICS["direct"] = all(n in toolsets._HERMES_CORE_TOOLS for n in logic.HANDLERS)
    METRICS["registered"] = True
    _write_metrics()
