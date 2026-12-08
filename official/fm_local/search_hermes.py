"""Search arm (results/preregistration-arms.md, amendment B6): the HM task agent (LocalHermes) plus read-only search
over the whole corpus as an event log, after "The bitter lesson for agent memory" (hatchery.build, 2026-12-02).

Load through the official hook: --harness fm_local.search_hermes:SearchHermes --ak index=<index.sqlite>
[--memory <notes>]

  without --memory   arm search: no generated memory; the agent gets sessions_list, sessions_search, sessions_read and
                     sessions_query (sessions_plugin/) over index.sqlite (build_sessions_index.py).
  with --memory      arm searchnotes: the memory loads as in HM, plus the same tools. This is Hatchery's "raw logs + wiki" setup.

Both get SEARCH_PROMPT through Hermes's agent.system_prompt key (the route readfirst and exposure=all use). The index
is uploaded to $HERMES_HOME/sessions/index.sqlite, the plugin to $HERMES_HOME/plugins/fm-sessions. Each trial writes
agent/arm-report.json (digests and counts only) and agent/fm-sessions-metrics.json (tool call counts and result sizes).
"""

from __future__ import annotations

import hashlib
import json
import shutil
import tempfile
from pathlib import Path

import yaml

from frontier_memory.agents.hermes import ACTOR_HOME, MemoryHermesOptions

from fm_local import arm_logic
from fm_local.hermes_local import LocalHermes

PLUGIN = "fm-sessions"
CONFIG_TARGET = f"{ACTOR_HOME}/config.yaml"
INDEX_TARGET = f"{ACTOR_HOME}/sessions/index.sqlite"
PLUGIN_TARGET = f"{ACTOR_HOME}/plugins/{PLUGIN}"
SEARCH_PROMPT = arm_logic.SEARCH_PROMPT


class SearchHermesOptions(MemoryHermesOptions):
    index: str | None = None


def sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


class SearchHermes(LocalHermes):
    options_model = SearchHermesOptions
    options: SearchHermesOptions

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.options.index or not Path(self.options.index).is_file():
            raise ValueError("the search arm needs index=<index.sqlite>")
        self._index = Path(self.options.index)
        import sqlite3
        with sqlite3.connect(f"file:{self._index}?mode=ro", uri=True) as db:
            self._sessions = db.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
        self._prompt = SEARCH_PROMPT.format(n=self._sessions)
        self._report = {"arm": "searchnotes" if self._memory_dir is not None else "search",
                        "memory_sha256": (self._memory_report or {}).get("memory_sha256"),
                        "index_sha256": sha_file(self._index), "index_sessions": self._sessions,
                        "system_prompt_sha256": hashlib.sha256(self._prompt.encode()).hexdigest()}

    @staticmethod
    def name() -> str:
        return "frontier-memory-hermes-search"

    def _actor_config(self, model: str) -> str:
        config = yaml.safe_load(super()._actor_config(model))
        agent = config.setdefault("agent", {})
        if agent.get("system_prompt"):
            raise ValueError("agent.system_prompt is already set; refusing to overwrite it")
        agent["system_prompt"] = self._prompt
        enabled = config.setdefault("plugins", {}).setdefault("enabled", [])
        if PLUGIN not in enabled:
            enabled.append(PLUGIN)
        return yaml.safe_dump(config)

    async def exec_as_agent(self, environment, command, env=None, **kwargs):
        env = {**(env or {}), "FM_SESSIONS_INDEX": INDEX_TARGET, "FM_SESSIONS_LOG": str(self.environment_logs_dir)}
        return await super().exec_as_agent(environment, command, env=env, **kwargs)

    async def run(self, instruction, environment, context):
        upload_file = environment.upload_file
        with tempfile.TemporaryDirectory(prefix="fm-search-") as tmp:
            plugin = Path(tmp) / PLUGIN
            shutil.copytree(Path(__file__).with_name("sessions_plugin"), plugin,
                            ignore=shutil.ignore_patterns("__pycache__"))
            self._report["plugin_sha256"] = {p.name: sha_file(p) for p in sorted(plugin.iterdir())}

            async def search_upload_file(source, target, *a, **kw):
                result = await upload_file(source, target, *a, **kw)
                if str(target) == CONFIG_TARGET:
                    await upload_file(self._index, INDEX_TARGET, *a, **kw)
                    await environment.upload_dir(plugin, PLUGIN_TARGET, *a, **kw)
                return result

            path = self.logs_dir / "arm-report.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            environment.upload_file = search_upload_file
            try:
                return await super().run(instruction, environment, context)
            finally:
                del environment.upload_file
                path.write_text(json.dumps(self._report, indent=1) + "\n")

    def populate_context_post_run(self, context) -> None:
        super().populate_context_post_run(context)
        context.metadata = {**(context.metadata or {}), "fm_arm": self._report}
