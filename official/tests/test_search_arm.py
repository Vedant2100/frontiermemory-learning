"""Tests for the search arms (results/preregistration-arms.md, amendment B7). Synthetic corpus only.

    python3 -I official/tests/test_search_arm.py      (from the repository root)
"""

from __future__ import annotations

import importlib.util
import json
import sqlite3
import sys
import tempfile
import types
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
for sub in ("official/fm_local", "official/vm", "official/fm_local/sessions_plugin"):
    sys.path.insert(0, str(REPO / sub))
import arm_logic  # noqa: E402
import build_sessions_index  # noqa: E402
import derive_arm  # noqa: E402
import sessions_logic as L  # noqa: E402


def atif(path: Path, request: str, steps: int) -> None:
    s = [{"step_id": 0, "timestamp": "2026-05-01T10:00:00Z", "source": "user", "message": request}]
    for i in range(1, steps):
        s.append({"step_id": i, "source": "agent", "message": f"step {i} uses the gizmo parser",
                  "tool_calls": [{"tool_call_id": f"c{i}", "function_name": "bash", "arguments": {"cmd": f"ls {i}"}}],
                  "observation": {"results": [{"source_call_id": f"c{i}", "content": "x" * 50}]}})
    s.append({"step_id": steps, "source": "user", "message": "# Verifier result\n\nFAIL"})
    path.write_text(json.dumps({"schema_version": "1", "session_id": path.stem, "agent": {"name": "a"}, "steps": s}))


class SearchArm(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        inputs = cls.tmp / "inputs"
        inputs.mkdir()
        atif(inputs / "t0001.json", "Build the widget exporter", 3)
        atif(inputs / "t0002.json", "Fix the release tier bump", 80)
        cls.index = cls.tmp / "index.sqlite"
        cls.stats = build_sessions_index.build(inputs, cls.index)

    def test_index(self):
        self.assertEqual(self.stats["sessions"], 2)
        self.assertEqual(self.stats["undated"], 0)
        with sqlite3.connect(self.index) as db:
            roles = dict(db.execute("SELECT role, COUNT(*) FROM turns GROUP BY role").fetchall())
            self.assertEqual(roles["user"], 4)
            self.assertEqual(db.execute("SELECT date FROM sessions WHERE session_id='t0001'").fetchone()[0], "2026/05/01")
        with self.assertRaises(SystemExit):
            build_sessions_index.build(self.tmp / "inputs", self.index)

    def test_list_and_paging(self):
        r = L.list_sessions(str(self.index), limit=1)
        self.assertEqual((r["totalSessions"], len(r["sessions"]), r["nextCursor"]), (2, 1, 1))
        self.assertTrue(r["sessions"][0]["preview"].startswith("user: Build the widget"))
        self.assertLessEqual(len(r["sessions"][0]["preview"]), 160)

    def test_search_limits_and_snippet(self):
        r = L.search(str(self.index), "gizmo")
        self.assertEqual(len(r["hits"]), L.POLICY["maxSearchResults"])
        self.assertTrue(r["more"])
        self.assertIn("[gizmo]", r["hits"][0]["snippet"])
        r = L.search(str(self.index), "widget", role="user")
        self.assertEqual({h["sessionId"] for h in r["hits"]}, {"t0001"})
        with self.assertRaises(ValueError):
            L.search(str(self.index), "x" * (L.POLICY["maxQueryChars"] + 1))

    def test_read_window(self):
        r = L.read(str(self.index), "t0002", fromSeq=2, toSeq=4)
        self.assertEqual([t["seq"] for t in r["turns"]], [2, 3, 4])
        r = L.read(str(self.index), "t0002")
        self.assertEqual(len(r["turns"]), L.POLICY["maxReadTurns"])
        self.assertTrue(r["more"])
        with self.assertRaises(ValueError):
            L.read(str(self.index), "nope")

    def test_query_readonly(self):
        r = L.query(str(self.index), "SELECT COUNT(*) AS n FROM sessions")
        self.assertEqual(json.loads(r["text"])["rows"], [{"n": 2}])
        for bad in ("DELETE FROM turns", "PRAGMA writable_schema=1"):
            with self.assertRaises(ValueError):
                L.query(str(self.index), bad)
        with self.assertRaises(sqlite3.OperationalError):
            L.query(str(self.index), "WITH x AS (SELECT 1) DELETE FROM turns")
        r = L.query(str(self.index), "SELECT seq FROM turns")
        self.assertTrue(r["moreRows"])

    def test_plugin_registers_direct_tools(self):
        core = ["terminal"]
        sys.modules["toolsets"] = types.SimpleNamespace(_HERMES_CORE_TOOLS=core)
        log = self.tmp / "log"
        log.mkdir(exist_ok=True)
        import os
        os.environ.update(FM_SESSIONS_INDEX=str(self.index), FM_SESSIONS_LOG=str(log))
        spec = importlib.util.spec_from_file_location("fm_sessions_plugin",
                                                      REPO / "official/fm_local/sessions_plugin/__init__.py")
        plugin = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(plugin)
        got = {}
        ctx = types.SimpleNamespace(register_tool=lambda **kw: got.__setitem__(kw["name"], kw))
        plugin.register(ctx)
        self.assertEqual(set(got), set(L.HANDLERS))
        self.assertEqual(core, ["terminal", *L.HANDLERS])
        out = json.loads(got["sessions_search"]["handler"]({"query": "widget"}))
        self.assertEqual(out["hits"][0]["sessionId"], "t0001")
        self.assertIn("error", json.loads(got["sessions_query"]["handler"]({"sql": "DROP TABLE turns"})))
        m = json.loads((log / "fm-sessions-metrics.json").read_text())
        self.assertTrue(all(m[k] for k in ("registered", "direct", "fts5", "index_found")))
        self.assertEqual((m["calls"]["sessions_query"], m["errors"]["sessions_query"]), (1, 1))
        del sys.modules["toolsets"]

    def test_derived_scripts(self):
        src = (REPO / "official/vm/run-set-v1.sbatch").read_text()
        for arm in ("search", "searchnotes", "control2"):
            out = derive_arm.derive(arm, src, False)
            self.assertIn(f"arm_check.py jobs/$TASKJOB {arm}", out)
            self.assertIn("TASKJOB=fm-tasks-$SET; GENJOB=none", out)
            self.assertEqual("INDEX_SHA_MISMATCH" in out, arm != "control2")
            self.assertEqual("SearchHermes" in out, arm != "control2")
            self.assertEqual('MEM="--memory jobs/$GENJOB"' in out, arm == "searchnotes")
        self.assertIn("ATTEMPTS=1; FILTER=\"-i 'build-word2vec*'\"", derive_arm.derive("search", src, True))

    def test_prompt(self):
        p = arm_logic.SEARCH_PROMPT.format(n=750)
        self.assertTrue(p.startswith("[Memory status: 750 completed prior sessions"))
        for name in L.HANDLERS:
            self.assertIn(name, p)


if __name__ == "__main__":
    unittest.main()
