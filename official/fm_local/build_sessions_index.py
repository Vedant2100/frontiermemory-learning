#!/usr/bin/env python3
"""Build the search arm's index.sqlite from a FrontierMemory corpus inputs/ folder.

Schema, FTS5 tokenizer and preview rule follow syncSessionsToGlobalIndex in lib/sessions.ts of
github.com/clavia-labs/agent-memory-benchmarks. One session per corpus record, in file-name order
(sessionIndex 1..N, sessionId = file stem). Turns come from followup/learn-plus/render_corpus.load, which parses all
five container formats of corpus v1.1 and keeps each message's full text; nothing is cut here. Roles: human and
environment turns are "user", agent messages, tool calls and ask-tool calls "assistant", tool outputs "tool". date is the first
ISO date in the record, or "" when it has none.

Prints counts and the index's sha256 only, never corpus text.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "followup" / "learn-plus"))
import render_corpus

ROLE = {"human": "user", "env": "user", "agent": "assistant", "tool": "assistant", "ask": "assistant", "toolout": "tool"}
DATE = re.compile(r"(20\d\d)-(\d\d)-(\d\d)")


def clip(text: str, n: int) -> str:
    return text if len(text) <= n else text[:n]


def build(inputs: Path, out: Path) -> dict:
    if out.exists():
        raise SystemExit(f"{out} exists; write a new path")
    db = sqlite3.connect(out)
    db.executescript("""
        PRAGMA journal_mode = OFF;
        PRAGMA synchronous = OFF;
        CREATE TABLE sessions (session_id TEXT PRIMARY KEY, session_index INTEGER NOT NULL, date TEXT NOT NULL,
                               turn_count INTEGER NOT NULL, preview TEXT NOT NULL, db_file TEXT NOT NULL);
        CREATE TABLE turns (id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT NOT NULL,
                            session_index INTEGER NOT NULL, date TEXT NOT NULL, seq INTEGER NOT NULL,
                            role TEXT NOT NULL, content TEXT NOT NULL, UNIQUE(session_id, seq));
        CREATE VIRTUAL TABLE turns_fts USING fts5(content, content='turns', content_rowid='id',
                                                  tokenize='porter unicode61');
    """)
    files = sorted(p for p in inputs.iterdir() if p.is_file())
    stats = {"sessions": 0, "turns": 0, "chars": 0, "formats": {}, "undated": 0, "empty": 0}
    for i, path in enumerate(files, 1):
        fmt, _meta, turns = render_corpus.load(path)
        stats["formats"][fmt] = stats["formats"].get(fmt, 0) + 1
        m = DATE.search(path.read_text(encoding="utf-8", errors="replace"))
        date = f"{m.group(1)}/{m.group(2)}/{m.group(3)}" if m else ""
        stats["undated"] += not date
        rows = [(ROLE[t["kind"]], t["text"]) for t in turns if t["text"].strip()]
        stats["empty"] += not rows
        sid = path.stem
        preview = clip(f"{rows[0][0]}: {rows[0][1]}", 160) if rows else ""
        db.execute("INSERT INTO sessions VALUES (?, ?, ?, ?, ?, ?)", (sid, i, date, len(rows), preview, path.name))
        for seq, (role, content) in enumerate(rows):
            cur = db.execute("INSERT INTO turns (session_id, session_index, date, seq, role, content) "
                             "VALUES (?, ?, ?, ?, ?, ?)", (sid, i, date, seq, role, content))
            db.execute("INSERT INTO turns_fts (rowid, content) VALUES (?, ?)", (cur.lastrowid, content))
            stats["turns"] += 1
            stats["chars"] += len(content)
        stats["sessions"] += 1
    db.commit()
    db.execute("INSERT INTO turns_fts(turns_fts) VALUES ('integrity-check')")
    db.commit()
    db.isolation_level = None
    db.execute("VACUUM")
    db.close()
    stats["bytes"] = out.stat().st_size
    stats["sha256"] = hashlib.sha256(out.read_bytes()).hexdigest()
    return stats


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("inputs", type=Path)
    ap.add_argument("out", type=Path)
    a = ap.parse_args(argv)
    print(json.dumps(build(a.inputs, a.out), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
