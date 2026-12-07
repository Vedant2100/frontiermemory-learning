#!/usr/bin/env python3
"""Blind scoring of generated notes against the 19 requirements the FrontierMemory tasks do not give.

packet:    anonymise and scrub each notes folder into one text packet for an outcome-blind labeller
           (the labeller sees the packet and the private brief, never the condition or session).
aggregate: read the labeller JSON per packet, map back to sessions, and compute the cluster-weighted
           notes score G_c (0 to 5) per session, the condition means, an exact one-sided permutation
           test of B > A, and a bootstrap interval over sessions.
"""

from __future__ import annotations

import argparse
import itertools
import json
import random
import re
import statistics
from pathlib import Path

CLUSTERS = {
    "awilix": ["awilix-explicit:R1", "awilix-implicit:R1"],
    "w2v": ["w2v:R1", "w2v:R2", "w2v:R3"],
    "cookie": ["cookie:R3", "cookie:R5"],
    "delivery": ["delivery:R7", "delivery:R8", "delivery:R9"],
    "dapt": ["dapt:R3", "dapt:R4", "dapt:R5", "dapt:R6", "dapt:R7", "dapt:R8", "dapt:R10"],
}
REPORTED_ONLY = ["cattrs:R6", "dapt:R9"]
ALL_KEYS = [k for ks in CLUSTERS.values() for k in ks] + REPORTED_ONLY
VALUE = {"yes": 1.0, "partial": 0.5, "no": 0.0}
SCRUB = [
    (re.compile(r"corpus[-_ ]digest", re.I), "[source]"),
    (re.compile(r"INDEX\.md"), "[source index]"),
    (re.compile(r"records/t\d{4}\.md"), "[record]"),
    (re.compile(r"\.md\b(?=[^\n]*\bt\d{4})"), ""),
    (re.compile(r"/evidence/inputs/?"), "[source]"),
    (re.compile(r"\b(ATIF|JSONL|jsonl|opencode|digest|rendered|rendering)\b", re.I), "[format]"),
    (re.compile(r"coverage(\.md| ledger)", re.I), "[notes]"),
]


def scrub(text: str) -> str:
    for rx, rep in SCRUB:
        text = rx.sub(rep, text)
    return text


def notes_text(folder: Path) -> str:
    parts = []
    for path in sorted(p for p in folder.rglob("*") if p.is_file() and p.suffix in (".md", ".txt", ".py", ".yaml", ".json", ".sh")):
        rel = path.relative_to(folder).as_posix()
        parts.append(f"===== FILE: {rel} =====\n{path.read_text(encoding='utf-8', errors='replace')}")
    return scrub("\n\n".join(parts))


def cmd_packet(a) -> int:
    sessions = [s.split("=", 1) for s in a.sessions]
    rng = random.Random(a.seed)
    ids = [f"N{i + 1:02d}" for i in range(len(sessions))]
    rng.shuffle(ids)
    a.out.mkdir(parents=True, exist_ok=False)
    mapping = {}
    for (name, folder), anon in zip(sessions, ids):
        (a.out / f"packet-{anon}.md").write_text(notes_text(Path(folder)), encoding="utf-8")
        mapping[anon] = name
    (a.out / "mapping.json").write_text(json.dumps(mapping, indent=1))
    print(json.dumps({k: len((a.out / f"packet-{k}.md").read_text()) for k in sorted(mapping)}))
    return 0


def g_c(labels: dict) -> float:
    return sum(statistics.mean(VALUE[labels[k]["label"]] for k in ks) for ks in CLUSTERS.values())


def exact_perm_p(a_vals: list[float], b_vals: list[float]) -> float:
    pooled = a_vals + b_vals
    obs = statistics.mean(b_vals) - statistics.mean(a_vals)
    n_b = len(b_vals)
    hits = total = 0
    for idx in itertools.combinations(range(len(pooled)), n_b):
        b = [pooled[i] for i in idx]
        a_ = [pooled[i] for i in range(len(pooled)) if i not in idx]
        total += 1
        hits += statistics.mean(b) - statistics.mean(a_) >= obs - 1e-12
    return hits / total


def bootstrap(a_vals, b_vals, n=10000, seed=0):
    rng = random.Random(seed)
    diffs = sorted(statistics.mean(rng.choices(b_vals, k=len(b_vals))) - statistics.mean(rng.choices(a_vals, k=len(a_vals)))
                   for _ in range(n))
    return diffs[int(0.025 * n)], diffs[int(0.975 * n) - 1]


def cmd_aggregate(a) -> int:
    mapping = json.loads((a.packets / "mapping.json").read_text())
    rows = {}
    for anon, name in mapping.items():
        labels = json.loads((a.labels / f"labels-{anon}.json").read_text())
        missing = [k for k in ALL_KEYS if k not in labels]
        if missing:
            raise SystemExit(f"{anon}: missing labels {missing}")
        rows[name] = {"G_c": g_c(labels),
                      "clusters": {c: statistics.mean(VALUE[labels[k]["label"]] for k in ks) for c, ks in CLUSTERS.items()},
                      "raw_yes": sum(labels[k]["label"] == "yes" for k in ALL_KEYS),
                      "raw_partial": sum(labels[k]["label"] == "partial" for k in ALL_KEYS),
                      "misleading": sum(bool(labels[k].get("misleading")) for k in ALL_KEYS),
                      "labels": {k: labels[k]["label"] for k in ALL_KEYS}}
    out = {"sessions": rows}
    groups = {}
    for name, r in rows.items():
        groups.setdefault(name.split("-")[0], []).append(r["G_c"])
    out["by_condition"] = {g: {"n": len(v), "mean": statistics.mean(v), "values": v} for g, v in groups.items()}
    if "A" in groups and "B" in groups:
        out["B_minus_A"] = statistics.mean(groups["B"]) - statistics.mean(groups["A"])
        out["perm_p_one_sided"] = exact_perm_p(groups["A"], groups["B"])
        out["bootstrap_95"] = bootstrap(groups["A"], groups["B"])
    a.out.write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "sessions"}, indent=1))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("packet")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--seed", type=int, default=20261205)
    p.add_argument("sessions", nargs="+", help="NAME=notes_folder, NAME starting with the condition (A-1, B-2, hist-run1)")
    g = sub.add_parser("aggregate")
    g.add_argument("--packets", type=Path, required=True)
    g.add_argument("--labels", type=Path, required=True)
    g.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    return cmd_packet(a) if a.cmd == "packet" else cmd_aggregate(a)


if __name__ == "__main__":
    raise SystemExit(main())
