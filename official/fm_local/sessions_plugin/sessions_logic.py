"""Read-only search over an event-log SQLite index: a Python port of lib/sessions.ts in
github.com/clavia-labs/agent-memory-benchmarks (pushed 2026-12-03), the `multiSessionLog` library behind the
`sessions` setup of "The bitter lesson for agent memory" (hatchery.build, 2026-12-02).

Same tables, policy limits, FTS5 tokenizer, snippet call, ordering, clipping and tool descriptions. One storage
difference: the TypeScript reads verbatim turns from one SQLite file per session; here `read` takes the same verbatim
turns from the index's `turns` table, which holds identical rows.
"""

from __future__ import annotations

import json
import re
import sqlite3

POLICY = {
    "maxListResults": 50,
    "maxSearchResults": 25,
    "maxReadTurns": 60,
    "maxSqlRows": 100,
    "maxRecordChars": 32_768,
    "maxQueryChars": 8_192,
    "maxSnippetTokens": 32,
}

DESCRIPTIONS = {
    "sessions_list": "List past conversation sessions in chronological order with sessionIndex, sessionId, date, turnCount, "
                     "and a short first-turn preview. Optionally filter by fromDate/toDate (YYYY/MM/DD prefix comparison) or "
                     "paginate with cursor and limit.",
    "sessions_search": "Full-text search across all past session logs using SQLite FTS5 MATCH syntax (porter unicode61 "
                       "tokenizer; supports quoted phrases, AND, OR, NOT, prefix*). Lower scores rank better. Optionally filter "
                       "by sessionIds, fromDate, toDate, or role. Use sessions_read with sessionId and seq to read surrounding "
                       "context.",
    "sessions_read": "Read verbatim turns directly from a single session's SQLite database. Optionally specify fromSeq and toSeq "
                     "(0-based turn indices) to read a window around a search hit.",
    "sessions_query": "Execute one read-only SQLite SELECT over the global synced session index. Available tables: "
                      "sessions(session_id, session_index, date, turn_count, preview) and turns(session_id, session_index, "
                      "date, seq, role, content). Useful for chronological sorting, counting, date-range scans, or LIKE queries.",
}

_INT = {"type": "integer", "minimum": 0}
_POS = {"type": "integer", "minimum": 1}
_STR = {"type": "string"}
PARAMETERS = {
    "sessions_list": {"type": "object", "properties": {"fromDate": _STR, "toDate": _STR, "cursor": _INT, "limit": _POS}},
    "sessions_search": {"type": "object", "required": ["query"], "properties": {
        "query": {"type": "string"}, "sessionIds": {"type": "array", "items": {"type": "string"}},
        "fromDate": _STR, "toDate": _STR, "role": {"type": "string", "enum": ["user", "assistant"]}, "limit": _POS}},
    "sessions_read": {"type": "object", "required": ["sessionId"], "properties": {
        "sessionId": {"type": "string"}, "fromSeq": _INT, "toSeq": _INT, "limit": _POS}},
    "sessions_query": {"type": "object", "required": ["sql"], "properties": {"sql": {"type": "string"}}},
}


def clip(text: str, n: int) -> tuple[str, bool]:
    return (text, False) if len(text) <= n else (text[:n], True)


def connect(index: str) -> sqlite3.Connection:
    db = sqlite3.connect(f"file:{index}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    return db


def fts5_available() -> bool:
    try:
        sqlite3.connect(":memory:").execute("CREATE VIRTUAL TABLE t USING fts5(x, tokenize='porter unicode61')")
        return True
    except sqlite3.Error:
        return False


def list_sessions(index: str, fromDate=None, toDate=None, cursor=None, limit=None, **_):
    where, params = [], []
    if fromDate:
        where.append("date >= ?")
        params.append(fromDate)
    if toDate:
        where.append("date <= ?")
        params.append(f"{toDate}￿")
    clause = f"WHERE {' AND '.join(where)}" if where else ""
    with connect(index) as db:
        total = db.execute(f"SELECT COUNT(*) FROM sessions {clause}", params).fetchone()[0]
        cursor = cursor or 0
        limit = min(limit or POLICY["maxListResults"], POLICY["maxListResults"])
        rows = db.execute(f"SELECT session_index, session_id, date, turn_count, preview FROM sessions {clause} "
                          "ORDER BY session_index LIMIT ? OFFSET ?", [*params, limit, cursor]).fetchall()
    return {"totalSessions": total,
            "sessions": [{"sessionIndex": r[0], "sessionId": r[1], "date": r[2], "turnCount": r[3], "preview": r[4]}
                         for r in rows],
            "nextCursor": cursor + len(rows) if cursor + len(rows) < total else None, "policy": POLICY}


def search(index: str, query: str, sessionIds=None, fromDate=None, toDate=None, role=None, limit=None, **_):
    if len(query) > POLICY["maxQueryChars"]:
        raise ValueError(f"Query exceeds maxQueryChars {POLICY['maxQueryChars']}")
    where, params = ["turns_fts MATCH ?"], [query]
    if sessionIds:
        where.append(f"t.session_id IN ({', '.join('?' for _ in sessionIds)})")
        params.extend(sessionIds)
    if fromDate:
        where.append("t.date >= ?")
        params.append(fromDate)
    if toDate:
        where.append("t.date <= ?")
        params.append(f"{toDate}￿")
    if role:
        where.append("t.role = ?")
        params.append(role)
    limit = min(limit or POLICY["maxSearchResults"], POLICY["maxSearchResults"])
    sql = ("SELECT t.session_id, t.session_index, t.date, t.seq, t.role, bm25(turns_fts) AS score, "
           f"snippet(turns_fts, 0, '[', ']', '...', {POLICY['maxSnippetTokens']}) AS snippet "
           "FROM turns_fts JOIN turns t ON t.id = turns_fts.rowid "
           f"WHERE {' AND '.join(where)} ORDER BY score LIMIT ?")
    with connect(index) as db:
        rows = db.execute(sql, [*params, limit + 1]).fetchall()
    hits = []
    for r in rows[:limit]:
        text, cut = clip(r[6] or "", POLICY["maxRecordChars"])
        score = r[5] if isinstance(r[5], (int, float)) and r[5] == r[5] and abs(r[5]) != float("inf") else 0
        hits.append({"sessionId": r[0], "sessionIndex": r[1], "date": r[2], "seq": r[3], "role": r[4], "score": score,
                     "snippet": text, "truncated": cut})
    return {"hits": hits, "more": len(rows) > limit, "policy": POLICY}


def read(index: str, sessionId: str, fromSeq=None, toSeq=None, limit=None, **_):
    with connect(index) as db:
        meta = db.execute("SELECT session_id, session_index, date, turn_count FROM sessions WHERE session_id = ?",
                          [sessionId]).fetchone()
        if meta is None:
            raise ValueError(f"Unknown sessionId: {sessionId}")
        lo = fromSeq or 0
        hi = meta[3] if toSeq is None else toSeq
        limit = min(limit or POLICY["maxReadTurns"], POLICY["maxReadTurns"])
        rows = db.execute("SELECT seq, role, content FROM turns WHERE session_id = ? AND seq >= ? AND seq <= ? "
                          "ORDER BY seq LIMIT ?", [sessionId, lo, hi, limit + 1]).fetchall()
    remaining, turns = POLICY["maxRecordChars"], []
    for r in rows[:limit]:
        text, cut = clip(r[2], max(256, remaining))
        remaining = max(0, remaining - len(text))
        turns.append({"seq": r[0], "role": r[1], "content": text, "truncated": cut})
    return {"sessionId": meta[0], "sessionIndex": meta[1], "date": meta[2], "turnCount": meta[3], "turns": turns,
            "more": len(rows) > limit, "policy": POLICY}


_READONLY = re.compile(r"^(SELECT|WITH)\b", re.I)


def query(index: str, sql: str, **_):
    text = sql.strip()
    if len(text) > POLICY["maxQueryChars"]:
        raise ValueError(f"SQL exceeds maxQueryChars {POLICY['maxQueryChars']}")
    if not _READONLY.match(text):
        raise ValueError("Only read-only SELECT or WITH queries are allowed")
    with connect(index) as db:
        cur = db.execute(text)
        cols = [d[0] for d in cur.description or []]
        rows = cur.fetchmany(POLICY["maxSqlRows"] + 1)
    more = len(rows) > POLICY["maxSqlRows"]
    rows = [dict(zip(cols, r)) for r in rows[:POLICY["maxSqlRows"]]]
    out, cut = clip(json.dumps({"columns": cols if rows else [], "rows": rows}, ensure_ascii=False, default=str),
                    POLICY["maxRecordChars"])
    return {"text": out, "truncated": cut, "moreRows": more, "policy": POLICY}


HANDLERS = {"sessions_list": list_sessions, "sessions_search": search, "sessions_read": read, "sessions_query": query}
