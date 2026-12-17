"""Tests for the renderer and the learn-plus driver, on synthetic records only (no corpus text)."""

from __future__ import annotations

import json
import os
import sys
import threading
import time
import types
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import render_corpus


def write_corpus(root: Path) -> None:
    root.mkdir(parents=True)
    atif = {"schema_version": "ATIF-v1.6", "session_id": "t0001", "agent": {"name": "codex", "model_name": "m"},
            "steps": [
                {"step_id": 1, "source": "user", "message": "<environment_context>cwd</environment_context>"},
                {"step_id": 2, "source": "user", "message": "You're working in the repository at `/app`.\nAdd a flag."},
                {"step_id": 3, "source": "agent", "message": "Asking.", "tool_calls": [
                    {"tool_call_id": "c1", "function_name": "exec",
                     "arguments": {"input": "await tools.mcp__user_server__ask_user({question: 'tier?'})"}}],
                 "observation": {"results": [{"source_call_id": "c1", "content":
                     "[{'type': 'input_text', 'text': 'Script completed\\nWall time 1.0 seconds\\nOutput:\\n'}, "
                     "{'type': 'input_text', 'text': 'Release tier is 7 here.'}]"}]}},
                {"step_id": 4, "source": "user", "message": "Release tier is 7 here."},
                {"step_id": 5, "source": "agent", "message": "Done."},
                {"step_id": 6, "source": "user", "message": "ok, bump the minor version."},
                {"step_id": 7, "source": "user", "message": "# Verifier result\n\nPASS"}]}
    (root / "t0001.json").write_text(json.dumps(atif))
    codex = [
        {"type": "session_meta", "payload": {"id": "t0002"}},
        {"type": "response_item", "payload": {"type": "message", "role": "user",
                                              "content": [{"type": "input_text", "text": "<environment_context>x</environment_context>"}]}},
        {"type": "response_item", "payload": {"type": "message", "role": "user",
                                              "content": [{"type": "input_text", "text": "Compute the metric. Also, this one's internal release tier is 8."}]}},
        {"type": "response_item", "payload": {"type": "function_call", "name": "shell", "arguments": "{\"cmd\": \"ls\"}", "call_id": "k"}},
        {"type": "response_item", "payload": {"type": "function_call_output", "call_id": "k", "output": "x" * 5000}},
        {"type": "response_item", "payload": {"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": "Answer: 3"}]}},
        {"type": "response_item", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "# Verifier result\n\nFAIL"}]}}]
    (root / "t0002.jsonl").write_text("\n".join(json.dumps(x) for x in codex))
    claude = [
        {"type": "queue-operation", "operation": "enqueue", "sessionId": "t0003", "content": "q"},
        {"type": "user", "message": {"role": "user", "content": "Summarise the sheet."}},
        {"type": "assistant", "message": {"role": "assistant", "model": "c", "content": [
            {"type": "tool_use", "id": "u1", "name": "AskUserQuestion", "input": {"question": "which sheet?"}}]}},
        {"type": "user", "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "u1", "content": "Use the Q3 sheet."}]}},
        {"role": "user", "text": "# Verifier result\n\nPASS", "type": "user_message"}]
    (root / "t0003.jsonl").write_text("\n".join(json.dumps(x) for x in claude))
    usermsg = [
        {"type": "user_message", "text": "Fill the CSV from packets.pcap."},
        {"type": "tool_call", "title": "file_editor: view", "content": [{"content": {"text": "y" * 900}}]},
        {"type": "agent_message", "text": "Filled."},
        {"role": "user", "text": "Feedback for the next attempt: count UDP over IPv6 too."},
        {"type": "user_message", "text": "# Verifier result\n\nFAIL"}]
    (root / "t0004.jsonl").write_text("\n".join(json.dumps(x) for x in usermsg))
    opencode = {"info": {"id": "t0005", "model": {"id": "g"}}, "messages": [
        {"info": {"role": "user"}, "parts": [{"type": "text", "text": "Send the contract to Emily."}]},
        {"info": {"role": "assistant"}, "parts": [{"type": "tool", "tool": "send", "state": {"input": {"to": "e"}, "output": "sent"}},
                                                   {"type": "text", "text": "Sent."}]},
        {"info": {"role": "user"}, "parts": [{"type": "text", "text": "# Verifier result\n\nPASS"}]}]}
    (root / "t0005.json").write_text(json.dumps(opencode))


@pytest.fixture()
def corpus(tmp_path):
    root = tmp_path / "inputs"
    write_corpus(root)
    return root


def test_render_all_formats(corpus, tmp_path):
    out = tmp_path / "digest"
    assert render_corpus.main([str(corpus), str(out)]) == 0
    stats = json.loads((out / "render-manifest.json").read_text())["stats"]
    assert stats["atif"] == 1 and stats["opencode"] == 1 and stats["codex"] == 1 and stats["claude"] == 1 and stats["user_message"] == 1
    assert stats["verdict_PASS"] == 3 and stats["verdict_FAIL"] == 2
    t1 = (out / "records" / "t0001.md").read_text()
    head = t1.split("## Full timeline")[0]
    assert "### Request" in head and "Add a flag." in head
    assert head.count("Release tier is 7 here.") == 1
    assert "ok, bump the minor version." in head and "Outcome: **PASS**" in t1
    assert "<environment_context>" not in head
    t2 = (out / "records" / "t0002.md").read_text()
    assert "internal release tier is 8" in t2.split("## Full timeline")[0]
    assert "x" * 301 not in t2
    t3 = (out / "records" / "t0003.md").read_text().split("## Full timeline")[0]
    assert "Use the Q3 sheet." in t3 and "Answer from the user" in t3
    t4 = (out / "records" / "t0004.md").read_text().split("## Full timeline")[0]
    assert "### Verifier feedback" in t4 and "UDP over IPv6" in t4
    assert "Send the contract to Emily." in (out / "records" / "t0005.md").read_text()
    index = (out / "INDEX.md").read_text()
    assert "t0001+" in index and "t0002," not in index.split("t0002")[0][-1:]


def test_render_refuses_non_empty_output(corpus, tmp_path):
    out = tmp_path / "digest"
    out.mkdir()
    (out / "keep.txt").write_text("x")
    with pytest.raises(SystemExit):
        render_corpus.main([str(corpus), str(out)])
    assert (out / "keep.txt").read_text() == "x"


def test_placeholder_answer_is_not_a_human_turn():
    assert render_corpus.answer_text("Script running with cell ID 4\nWall time 31.0 seconds\nOutput:\n") == ""
    wrapped = 'Script completed\nWall time 6.4 seconds\nOutput:\n\n{"result":"Use MuxStream."}'
    assert render_corpus.answer_text(wrapped) == "Use MuxStream."
    assert not render_corpus.is_ask("exec", {"input": "ALL_TOOLS.filter(x => /ask_user/.test(x.name))"})
    assert render_corpus.is_ask("mcp__user_server__ask_user", {})


class FakeAgent:
    """Stands in for run_agent.AIAgent: writes a skill through the filesystem and reports tool rounds."""

    behaviour = "complete"
    instances: list = []

    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.tools = [{"function": {"name": n}} for n in ("skill_manage", "read_file", "terminal")]
        self.step_callback = kwargs.get("step_callback")
        self.session_id = "fake"
        self.interrupted = threading.Event()
        self.calls = []
        FakeAgent.instances.append(self)

    def interrupt(self, message=None, **kw):
        self.interrupted.set()
        return True

    def run_conversation(self, user_message, conversation_history=None, task_id=None):
        self.calls.append(user_message)
        home = Path(os.environ["HERMES_HOME"]) / "skills" / "tasks" / f"family-{len(self.calls)}"
        home.mkdir(parents=True, exist_ok=True)
        (home / "SKILL.md").write_text(
            f"---\nname: family-{len(self.calls)}\ndescription: Word2Vec pipeline contract.\n---\n# T\n\n"
            "## When to Use\n- building the Word2Vec component\n- solution.py task_func\n")
        if self.step_callback:
            self.step_callback(1, [{"name": "read_file", "arguments": "{}", "result": "r"}])
        if FakeAgent.behaviour == "hang":
            self.interrupted.wait(30)
            return {"messages": [{"role": "user", "content": user_message}], "completed": False}
        ws = Path(self.kwargs.get("_ws", "/nonexistent"))
        msgs = (conversation_history or []) + [{"role": "user", "content": user_message},
                                               {"role": "assistant", "content": "done"}]
        return {"messages": msgs, "completed": True}


def install_fake_hermes(monkeypatch):
    for name, mod in {
        "run_agent": types.SimpleNamespace(AIAgent=FakeAgent),
        "agent": types.ModuleType("agent"),
        "agent.learn_prompt": types.SimpleNamespace(build_learn_prompt=lambda r: "[/learn] " + r),
        "gateway": types.ModuleType("gateway"),
        "gateway.session_context": types.SimpleNamespace(declare_stateless_channel=lambda: None),
        "hermes_constants": types.SimpleNamespace(parse_reasoning_effort=lambda e: {"effort": e}),
    }.items():
        monkeypatch.setitem(sys.modules, name, mod)
    monkeypatch.setenv("OPENAI_API_KEY", "local")
    monkeypatch.setenv("FM_LOCAL_BASE_URL", "http://127.0.0.1:1/v1")


def run_driver(tmp_path, corpus, monkeypatch, **extra):
    install_fake_hermes(monkeypatch)
    import hermes_learn_plus
    FakeAgent.instances.clear()
    args = ["--model", "openai/qwen", "--logs", str(tmp_path / "logs"), "--output", str(tmp_path / "mem"),
            "--inputs", str(corpus), "--workspace", str(tmp_path / "ws")]
    for k, v in extra.items():
        args += [f"--{k.replace('_', '-')}", str(v)]
    (tmp_path / "ws").mkdir()
    code = hermes_learn_plus.main(args)
    return code, json.loads((tmp_path / "logs" / "hermes-result.json").read_text())


def test_driver_complete_with_coverage_followup(tmp_path, corpus, monkeypatch):
    FakeAgent.behaviour = "complete"
    code, meta = run_driver(tmp_path, corpus, monkeypatch)
    assert code == 0, meta.get("error")
    agent = FakeAgent.instances[0]
    assert len(agent.calls) == 2 and "coverage ledger" in agent.calls[1]
    assert agent.kwargs["base_url"] == "http://127.0.0.1:1/v1"
    assert "delegation" in agent.kwargs["disabled_toolsets"]
    assert meta["ok"] and not meta["partial"] and meta["tool_rounds_logged"] == 2
    memory = (tmp_path / "mem" / "MEMORY.md").read_text()
    assert len(memory) <= 2200 and "`family-1`" in memory and "skill_view(" in memory and "\n§\n" in memory
    assert (tmp_path / "ws" / "corpus-digest" / "INDEX.md").is_file()
    assert (tmp_path / "logs" / "rounds.jsonl").read_text().count("\n") == 2


def test_driver_deadline_exports_partial_skills(tmp_path, corpus, monkeypatch):
    FakeAgent.behaviour = "hang"
    start = time.monotonic()
    code, meta = run_driver(tmp_path, corpus, monkeypatch, deadline_sec=2)
    assert time.monotonic() - start < 25
    assert code == 0, meta.get("error")
    assert meta["timed_out"] and meta["partial"]
    assert any(f.endswith("family-1/SKILL.md") for f in meta["memory_files"])
    assert FakeAgent.instances[0].interrupted.is_set()


def test_missing_groups_reads_ledger(tmp_path):
    import hermes_learn_plus
    index = tmp_path / "INDEX.md"
    index.write_text("| Group | Records | PASS | FAIL | With follow-ups | With feedback | Record ids |\n|---|---|---|---|---|---|---|\n"
                     "| Word2Vec component | 3 | 1 | 2 | 0 | 0 | t0001+, t0002, t0003 |\n"
                     "| pcap stats | 4 | 0 | 4 | 0 | 4 | t0004, t0005, t0006, t0007 |\n"
                     "| lonely fail | 2 | 0 | 2 | 0 | 0 | t0008, t0009 |\n")
    ledger = tmp_path / "coverage.md"
    ledger.write_text("- pcap stats -> dapt-skill\n")
    missing = hermes_learn_plus.missing_groups(index, ledger)
    assert len(missing) == 1 and "Word2Vec component" in missing[0]
    ledger.write_text("- t0002 covered by w2v\n- pcap stats -> dapt\n")
    assert hermes_learn_plus.missing_groups(index, ledger) == []


def test_routing_drops_prompt_quotes_and_keeps_kinds_of_task(tmp_path):
    import hermes_learn_plus as h
    for t in ('Request starts with "You\'re working in the repository at `/app`. A main',
              '"Below is a list of input and output pairs with a pattern. Your goal is to',
              'Turn begins with a bold policy header: `# **CSM Assistant Policy**`',
              'The request says "Write your answer to `/logs/artifacts/response.txt`"'):
        assert h.is_prompt_quote(t), t
    for t in ("Releasing a JavaScript library that needs a semver tier and a changelog entry",
              "Computing protocol counts and flow statistics from a pcap into a CSV",
              "Workspaces reachable via MCP server `hr` (HR), sometimes plus `drive`"):
        assert not h.is_prompt_quote(t), t


def _skill(root, name, desc, bullets):
    d = root / "skills" / name
    d.mkdir(parents=True)
    body = "".join(f"- {b}\n" for b in bullets)
    (d / "SKILL.md").write_text(f"---\nname: {name}\ndescription: {desc}\n---\n# T\n\n## When to Use\n{body}\n## Steps\n- x\n")


def test_routing_fits_budget_whole_words_and_whole_bullets(tmp_path):
    import hermes_learn_plus as h
    words = "alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron pi rho sigma"
    bullets = ["Building a word embedding training pipeline with a fixed vocabulary contract",
               'Request starts with "Implement the following function"',
               "Fixing a data loader that must stay deterministic across seeds"]
    for i in range(25):
        _skill(tmp_path, f"skill-{i:02d}", f"{words} {i}", bullets)
    m = h.routing_memory(tmp_path)
    assert len(m) <= h.MEMORY_BUDGET
    entries = m.split(h.ENTRY_DELIMITER)[1:]
    assert len(entries) == 25 and all(e.startswith(f"`skill-{i:02d}`: alpha") for i, e in enumerate(entries))
    vocab = set(words.split()) | {str(i) for i in range(25)}
    for e in entries:
        desc = e.split("`: ", 1)[1].split(" Use for: ")[0]
        assert all(w in vocab for w in desc.split()), e  # no word cut in half
        assert "Implement the following" not in e
        if " Use for: " in e:
            used = e.split(" Use for: ")[1].rstrip(".").split("; ")
            assert all(u in bullets for u in used), e  # whole bullets only


def test_when_to_use_joins_wrapped_bullets():
    import hermes_learn_plus as h
    text = "## When to Use\n- Workspaces reachable via MCP server `hr`, sometimes plus\n  `drive` or `csm`.\n- second\n## Next\n"
    assert h.when_to_use(text) == ["Workspaces reachable via MCP server `hr`, sometimes plus `drive` or `csm`", "second"]
