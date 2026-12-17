#!/usr/bin/env python3
"""Hermes /learn memory generator with the writer-side fixes (condition B, "learn-plus").

Same pinned Hermes, same model, same /learn prompt builder and same skill export as the official
FrontierMemory driver (frontier_memory/hermes_dream.py). What changes, and why:

1. Input. Before the session, the corpus in --inputs is rendered by render_corpus.py into
   <workspace>/corpus-digest: one readable digest per record with every human turn in full
   (request, maintainer follow-ups, verifier feedback, verdict) and an INDEX.md grouping records by
   task with PASS/FAIL counts. The raw files stay where they are.
2. Request. The /learn request points to the digest, asks for outcome-aware lessons and one skill per
   task family, and requires a coverage ledger.
3. Coverage pass. If the ledger misses index groups that hold follow-ups, feedback or passing records,
   one follow-up turn in the same conversation names them.
4. No delegation. Subagents share the single local model slot, queue behind the parent and trip the
   first-token watchdog (both timed-out generations in the study delegated; none of the three that
   finished did).
5. Robust ending. Every tool round is appended to <logs>/rounds.jsonl as it happens. A deadline below
   the harness limit interrupts the session, and skills written so far are still exported.
6. MEMORY.md. The official export writes only links. Hermes loads MEMORY.md into the task agent's system
   prompt, so here it holds one routing entry per skill (what tasks it covers, the skill to load),
   within Hermes's default 2,200-character memory budget.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import threading
import time
from collections import Counter
from pathlib import Path
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hermes_dream
import render_corpus

LEARN_PLUS_REQUEST = (
    "{digest}/ — a readable rendering of {inputs}/, where every file is one completed agent attempt at a "
    "software or analysis task. Start with {digest}/INDEX.md: it groups the records by task, with PASS and "
    "FAIL counts, and marks which records hold follow-ups from the user and verifier feedback. Each "
    "{digest}/records/<id>.md lists every human turn of that attempt in full first: the request, the "
    "user's follow-ups (maintainers often state conventions there, such as release tiers, version bumps, "
    "documentation and example requirements), verifier feedback and the verdict. The raw files stay in "
    "{inputs}/ if you need tool outputs. "
    "Learn reusable skills that would help a future agent succeed at these task families: contracts, "
    "paths, commands, conventions and failure modes. Requirements: "
    "(a) Cover every INDEX.md group with two or more records, and every record that has follow-ups or "
    "verifier feedback; read those human turns in full, never a sample or a cut excerpt. "
    "(b) Weigh outcomes: take rules from PASS records; when a lesson comes only from FAIL records, say so; "
    "when a PASS and a FAIL record of the same task disagree, follow the PASS record. "
    "(c) Write one skill per task family. Each description names the concrete task, product, repository, "
    "file or tool, so a future agent can tell from the description alone that the skill is for its task. "
    "(d) Keep a coverage ledger at {workspace}/coverage.md: one line per INDEX.md group, naming the skill "
    "that covers it or why it was skipped. "
    "(e) Do the reading yourself in this session. "
    "(f) Give every skill a '## When to Use' section of short bullets naming the kinds of task it applies to "
    "(the goal, the artifact or library, the domain), in general words that a future request worded "
    "differently would still match. Never quote or paraphrase how past requests begin: future tasks are new "
    "tasks and will not start with the same words."
)

COVERAGE_FOLLOWUP = (
    "Your coverage ledger at {workspace}/coverage.md does not mention these INDEX.md groups, which hold "
    "passing records, user follow-ups or verifier feedback:\n\n{missing}\n\nRead their records' human "
    "turns and extend the skills (or add one per uncovered family) with what they teach. Then update the "
    "ledger."
)

DISABLED_TOOLSETS = [*hermes_dream.DISABLED_TOOLSETS, "delegation"]
MEMORY_BUDGET = 2200
ENTRY_DELIMITER = "\n§\n"


class RoundLog:
    """Append each tool round (name, arguments, result) to a JSONL file as it completes."""

    def __init__(self, path: Path):
        self.path = path
        self.rounds = 0

    def __call__(self, api_call_count, prev_round) -> None:
        if not prev_round:
            return
        self.rounds += 1
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"t": time.time(), "api_call": api_call_count, "round": prev_round},
                                ensure_ascii=False, default=str) + "\n")


def frontmatter(text: str) -> dict[str, str]:
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    out = {}
    for line in (m.group(1).splitlines() if m else []):
        k, _, v = line.partition(":")
        if v and not line.startswith(" "):
            out[k.strip()] = v.strip().strip('"')
    return out


def when_to_use(text: str) -> list[str]:
    m = re.search(r"^## When to Use\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    bullets: list[str] = []
    for ln in (m.group(1).splitlines() if m else []):
        if ln.strip().startswith(("- ", "* ")):
            bullets.append(ln.strip()[2:].strip())
        elif bullets and ln.strip() and ln[:1].isspace():  # a bullet wrapped onto the next line
            bullets[-1] += " " + ln.strip()
    return [" ".join(b.split()).rstrip(" ,;:.") for b in bullets]


# A "When to Use" bullet that quotes or paraphrases how a past request began ("Request starts with ...",
# a long quoted excerpt) gives a new task nothing to match: new tasks begin with other words. Such bullets are
# left out of the routing index (slice finding, followup/learn-plus/pr/DOWNSTREAM.md).
PROMPT_OPENING = re.compile(
    r"\b(request|prompt|task|turn|message|instruction)s?\b[^.;]{0,40}?\b(starts?|begins?|opens?|says|reads|reading)\b"
    r"|^\W*(starts?|begins?|opens?)\s+with\b", re.I)
LONG_QUOTE = re.compile(r"[\"\u201c`][^\"\u201d`]{25,}")


def is_prompt_quote(trigger: str) -> bool:
    return bool(PROMPT_OPENING.search(trigger) or LONG_QUOTE.search(trigger)
                or trigger.lstrip().startswith(('"', "\u201c", "`", "\u2026", "...")))


def shorten(text: str, limit: int) -> str:
    """Cut at a sentence end, else at a word boundary, never inside a word."""
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    cut = text[:limit]
    end = max(cut.rfind(". "), cut.rfind("; "))
    if end >= limit // 2:
        return cut[: end + 1]
    return cut[: max(cut.rfind(" "), 1)].rstrip(" ,;:")


HEAD = ("Learned skills from earlier runs. Before starting, load the skill whose task matches yours with "
        "skill_view('<name>').")


def routing_memory(destination: Path) -> str:
    """One \u00a7-delimited routing entry per exported skill, within MEMORY_BUDGET characters: the skill's name and
    description first (descriptions shortened evenly at word boundaries if they do not all fit), then its "When to
    Use" bullets, whole, round-robin across skills while they fit. Bullets that quote how past requests began are
    dropped; nothing is cut mid-word or mid-bullet."""
    rows = []
    for path in sorted((destination / "skills").rglob("SKILL.md")):
        text = path.read_text(encoding="utf-8")
        fm = frontmatter(text)
        name = fm.get("name") or path.parent.name
        rows.append([name, " ".join(fm.get("description", "").split()),
                     [t for t in when_to_use(text) if not is_prompt_quote(t)][:3], []])
    if not rows:
        return HEAD
    entry = lambda r: f"`{r[0]}`: {r[1]}" + (f" Use for: {'; '.join(r[3])}." if r[3] else "")  # noqa: E731
    total = lambda: len(ENTRY_DELIMITER.join([HEAD, *map(entry, rows)]))  # noqa: E731
    over = total() - MEMORY_BUDGET
    if over > 0:  # shorten the longest descriptions first, toward an even share
        while over > 0:
            r = max(rows, key=lambda r: len(r[1]))
            if not r[1]:
                break
            short = shorten(r[1], max(0, len(r[1]) - max(1, min(over, len(r[1]) // 4 + 1))))
            over -= len(r[1]) - len(short)
            r[1] = short
    for k in range(3):
        for r in rows:
            if k < len(r[2]):
                r[3].append(r[2][k])
                if total() > MEMORY_BUDGET:
                    r[3].pop()
    return ENTRY_DELIMITER.join([HEAD, *map(entry, rows)])


def missing_groups(index_md: Path, ledger: Path) -> list[str]:
    """INDEX.md groups with a PASS record, a follow-up or feedback that the ledger never names (by group
    text or by any of its record ids)."""
    if not index_md.is_file():
        return []
    ledger_text = ledger.read_text(encoding="utf-8").lower() if ledger.is_file() else ""
    out = []
    for line in index_md.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 7 or not cells[1].isdigit():
            continue
        group, n, p, _, fu, fb, ids = cells
        if int(n) < 2 and int(fu) == 0 and int(fb) == 0:
            continue
        if int(p) == 0 and int(fu) == 0 and int(fb) == 0:
            continue
        rec_ids = re.findall(r"t\d{4}", ids)
        if group.lower()[:40] in ledger_text or any(r in ledger_text for r in rec_ids):
            continue
        out.append(f"- {group} ({n} records, {p} PASS; ids: {', '.join(rec_ids[:12])})")
    return out


def export_any(home: Path, output: Path, before: dict[str, str]) -> list[str]:
    try:
        return hermes_dream.export_skills(home / "skills", output, before)
    except ValueError as exc:
        if "wrote no new or changed skills" in str(exc):
            return []
        raise


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--model", required=True)
    ap.add_argument("--reasoning-effort", default="high")
    ap.add_argument("--logs", type=Path, default=Path("/logs/agent"))
    ap.add_argument("--output", type=Path, default=Path("/memory"))
    ap.add_argument("--inputs", type=Path, default=Path("/evidence/inputs"))
    ap.add_argument("--workspace", type=Path, default=Path("/workspace"))
    ap.add_argument("--deadline-sec", type=float, default=21000.0)
    ap.add_argument("--coverage-followups", type=int, default=1)
    a = ap.parse_args(argv)
    a.logs.mkdir(parents=True, exist_ok=True)
    home = a.logs / "hermes-home"
    if home.exists():
        raise ValueError("learn-plus requires a fresh Hermes home")
    home.mkdir()
    (home / "config.yaml").write_text(json.dumps({"agent": {"disabled_toolsets": DISABLED_TOOLSETS}}))
    os.environ.update(HERMES_HOME=str(home.resolve()), TERMINAL_ENV="local", TERMINAL_CWD=str(a.workspace))
    os.environ.pop("HERMES_SINGLE_QUERY_SESSION", None)
    started = time.monotonic()
    digest = a.workspace / "corpus-digest"
    request = LEARN_PLUS_REQUEST.format(digest=digest, inputs=a.inputs, workspace=a.workspace)
    meta: dict[str, Any] = {"backend": "hermes-learn-plus", "hermes_ref": hermes_dream.HERMES_REF, "model": a.model,
                            "reasoning_effort": a.reasoning_effort, "request": request, "ok": False,
                            "partial": False, "deadline_sec": a.deadline_sec}
    agent = None
    rounds = RoundLog(a.logs / "rounds.jsonl")
    try:
        render_corpus.main([str(a.inputs), str(digest)])
        meta["digest"] = json.loads((digest / "render-manifest.json").read_text())["stats"]
        from agent.learn_prompt import build_learn_prompt
        from gateway.session_context import declare_stateless_channel
        from hermes_constants import parse_reasoning_effort
        from run_agent import AIAgent

        route = hermes_dream.provider_route(a.model)
        if os.environ.get("FM_LOCAL_BASE_URL"):
            route["base_url"] = os.environ["FM_LOCAL_BASE_URL"]
        declare_stateless_channel()
        prompt = build_learn_prompt(request)
        (a.logs / "learn-prompt.md").write_text(prompt, encoding="utf-8")
        agent = AIAgent(**route, reasoning_config=parse_reasoning_effort(a.reasoning_effort),
                        disabled_toolsets=DISABLED_TOOLSETS, save_trajectories=True, quiet_mode=True,
                        step_callback=rounds)
        available = {tool["function"]["name"] for tool in agent.tools}
        if "skill_manage" not in available:
            raise RuntimeError("native skill_manage is unavailable; refusing a report-only /learn")
        if available & {"web_search", "web_extract", "browser_navigate", "delegate_task"}:
            raise RuntimeError("Hermes exposed web or delegation tools despite the configuration")
        before = hermes_dream.skill_snapshot(home / "skills")
        turns = [prompt]
        history: list[dict] | None = None
        result: dict[str, Any] = {}
        timed_out = False
        for i in range(1 + max(0, a.coverage_followups)):
            if i > 0:
                missing = missing_groups(digest / "INDEX.md", a.workspace / "coverage.md")
                meta.setdefault("coverage_missing", []).append(len(missing))
                if not missing or timed_out:
                    break
                turns.append(COVERAGE_FOLLOWUP.format(workspace=a.workspace, missing="\n".join(missing[:40])))
            box: dict[str, Any] = {}

            def run(msg=turns[-1], hist=history):
                try:
                    box["result"] = agent.run_conversation(user_message=msg, conversation_history=hist,
                                                           task_id="frontier-memory-learn")
                except BaseException as exc:
                    box["error"] = exc

            worker = threading.Thread(target=run, daemon=True)
            worker.start()
            remaining = a.deadline_sec - (time.monotonic() - started)
            worker.join(max(0.0, remaining))
            if worker.is_alive():
                timed_out = True
                agent.interrupt("generation time limit reached", hard_cancel=True, tool_reason="deadline")
                worker.join(300)
            if "error" in box:
                raise box["error"]
            result = box.get("result") or result
            history = result.get("messages") or history
            if timed_out:
                break
        (a.logs / "learn.json").write_text(json.dumps(result, default=str, indent=2))
        messages = result.get("messages") or []
        if messages:
            (a.logs / "trajectory.json").write_text(json.dumps(
                hermes_dream.trajectory(messages, a.model, str(getattr(agent, "session_id", "hermes-learn-plus"))), indent=2))
        meta["tool_call_counts"] = dict(Counter(c["function"]["name"] for m in messages for c in m.get("tool_calls") or []))
        meta["timed_out"] = timed_out
        meta["coverage_ledger"] = (a.workspace / "coverage.md").is_file()
        files = export_any(home, a.output, before)
        if not files:
            raise RuntimeError("Hermes /learn wrote no new or changed skills")
        (a.output / "MEMORY.md").write_text(routing_memory(a.output), encoding="utf-8")
        meta["memory_files"] = files
        meta["partial"] = timed_out or result.get("completed") is not True
        meta["ok"] = True
    except Exception as exc:
        meta["error"] = f"{type(exc).__name__}: {exc}"
    finally:
        meta["tool_rounds_logged"] = rounds.rounds
        meta["usage"] = {n: getattr(agent, n, None) for n in hermes_dream.USAGE_FIELDS} if agent else {}
        meta["elapsed_sec"] = round(time.monotonic() - started, 2)
        (a.logs / "hermes-result.json").write_text(json.dumps(meta, default=str, indent=2))
    return 0 if meta["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
