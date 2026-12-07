#!/usr/bin/env python3
"""Writer exposure E: which key corpus passages reached the writer's context during a session.

Reads <logs>/rounds.jsonl (every tool round: name, arguments, result), normalises the tool results the same
way as the key, and marks a requirement exposed when the first 60 normalised characters of any verified key
passage appear in them. The key (private, built from the failure-analysis tracer quotes) maps requirement
keys to passages. Output: per-requirement exposure, the cluster-weighted E_c (0 to 5), rounds and tool counts.
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
from collections import Counter
from pathlib import Path

from score_notes import CLUSTERS, REPORTED_ONLY

WINDOW = 60


def norm(s: str) -> str:
    s = s.replace("\\n", " ").replace('\\"', '"').replace("\\'", "'")
    s = re.sub(r"^\s*\d+\|", "", s, flags=re.M)
    return re.sub(r"\s+", " ", s).casefold().strip()


def tool_text(rounds_path: Path) -> tuple[str, int, Counter]:
    chunks, tools, n = [], Counter(), 0
    for line in rounds_path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.strip():
            continue
        n += 1
        rnd = json.loads(line).get("round") or []
        for call in rnd if isinstance(rnd, list) else [rnd]:
            if isinstance(call, dict):
                tools[str(call.get("name") or call.get("tool") or "?")] += 1
                chunks.append(json.dumps(call.get("result", call), ensure_ascii=False, default=str))
            else:
                chunks.append(str(call))
    return norm("\n".join(chunks)), n, tools


def score(key: dict, text: str) -> dict:
    exposed = {k: any(p["q"][:WINDOW] in text for p in passages) if passages else None for k, passages in key.items()}
    e_c = sum(statistics.mean(float(bool(exposed.get(k))) for k in ks) for ks in CLUSTERS.values())
    return {"E_c": e_c, "exposed": exposed, "reported_only": {k: exposed.get(k) for k in REPORTED_ONLY}}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--key", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("sessions", nargs="+", help="NAME=path/to/rounds.jsonl")
    a = ap.parse_args(argv)
    key = json.loads(a.key.read_text())
    out = {}
    for spec in a.sessions:
        name, path = spec.split("=", 1)
        text, rounds, tools = tool_text(Path(path))
        out[name] = {**score(key, text), "rounds": rounds, "tools": dict(tools)}
    groups = {}
    for name, r in out.items():
        groups.setdefault(name.split("-")[0], []).append(r["E_c"])
    summary = {g: {"n": len(v), "mean": statistics.mean(v), "values": v} for g, v in groups.items()}
    a.out.write_text(json.dumps({"sessions": out, "by_condition": summary}, indent=1))
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
