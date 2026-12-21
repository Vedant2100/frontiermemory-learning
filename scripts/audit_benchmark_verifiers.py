#!/usr/bin/env python3
"""Local-only verifier audit and Eurogrid rounding correction.

Requires openpyxl for Eurogrid and scapy for DAPT. Does not redistribute
benchmark assets, modify published datasets, or run a model.
"""
import argparse
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import tempfile
from zipfile import ZipFile

VERIFIER = "ver_435820a7a3e44262aae51a14ec7ca4d7"
OLD = "243,275.56"
NEW = "243,275.57"


def normalize(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower())


def decimal(s):
    return Decimal(str(s))


def eurogrid(workbook, country, region, country_column, region_column):
    from openpyxl import load_workbook
    w = load_workbook(workbook, data_only=True, read_only=True)
    try:
        rows = w["Avoided_Curtailment_Value"].values
        headers = [normalize(x) for x in next(rows)]
        indices = [headers.index(normalize(x)) for x in
                   (country_column, region_column, "Avoided_Curtailment_Value_EUR", "Value_per_MWh_EUR")]
        a, b, c, d = indices
        pairs = [(decimal(r[c]), decimal(r[d])) for r in rows
                 if normalize(r[a]) == normalize(country) and normalize(r[b]) == normalize(region)]
        if len(pairs) != 6:
            raise ValueError(f"Expected six annual records; got {len(pairs)}")
        numerator = sum(x for x, _ in pairs)
        denominator = sum(y for _, y in pairs)
        value = numerator / denominator
        mean = sum(x / y for x, y in pairs) / len(pairs)
        return {"rows": len(pairs), "numerator": str(numerator), "denominator": str(denominator),
                "ratio_of_sums": str(value), "rounded": str(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
                "mean_of_ratios": str(mean)}
    finally:
        w.close()


def corrected_rubric(original):
    """Find the one verifier by its actual ID; refuse unexpected layouts."""
    def find(node):
        if isinstance(node, dict):
            if VERIFIER in node:
                yield node[VERIFIER]
            if any(isinstance(v, str) and v == VERIFIER for v in node.values()):
                yield node
            for k, v in node.items():
                if k != VERIFIER:
                    yield from find(v)
        elif isinstance(node, list):
            for v in node:
                yield from find(v)
    obj = json.loads(original)
    matches = list(find(obj))
    if len(matches) != 1:
        raise ValueError(f"Expected one target verifier, found {len(matches)}")
    block = json.dumps(matches[0], ensure_ascii=False)
    if block.count(OLD) != 1 or NEW not in block:
        raise ValueError("Expected one obsolete negative value and a correct positive value")
    # Preserve formatting; refuse if the obsolete literal occurs elsewhere.
    if original.count(OLD) != 1:
        raise ValueError("Obsolete literal occurs outside the target verifier")
    return original.replace(OLD, NEW, 1)


def corrected_reference(source, dest):
    if source.suffix.lower() == ".pptx":
        count = 0
        with ZipFile(source) as zin, ZipFile(dest, "w") as zout:
            for entry in zin.infolist():
                data = zin.read(entry.filename)
                if entry.filename.startswith("ppt/slides/slide") and entry.filename.endswith(".xml"):
                    count += data.count(OLD.encode())
                    data = data.replace(OLD.encode(), NEW.encode())
                zout.writestr(entry, data)
        if count != 1:
            raise ValueError(f"Expected one exact unsplit slide literal, found {count}; edit manually")
    else:
        content = source.read_text()
        if content.count(OLD) != 1:
            raise ValueError("Expected one exact reference literal; edit manually")
        dest.write_text(content.replace(OLD, NEW, 1))


def eurogrid_patch(task, workbook, reference, output, country_column, region_column):
    stats = eurogrid(workbook, "Germany", "North", country_column, region_column)
    if stats["rounded"] != "243275.57":
        raise ValueError("Workbook does not reproduce the audited result")
    if output.exists():
        raise FileExistsError(output)
    relative = reference.resolve().relative_to(task.resolve())
    rubric = task / "tests/grading_config.json"
    fixed = corrected_rubric(rubric.read_text())
    output.parent.mkdir(parents=True, exist_ok=True)
    # Stage all changes on a copy; publish only after every precondition passes.
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        staging = Path(tmp) / "task"
        shutil.copytree(task, staging)
        (staging / "tests/grading_config.json").write_text(fixed)
        corrected_reference(reference, staging / relative)
        staging.rename(output)
    return stats


def dapt(pcap):
    """Measure the original reference predicate and the stated target-pair criterion."""
    from scapy.all import PcapReader, IP, TCP
    ports = defaultdict(Counter)
    syn_counts = Counter()
    target_ports = defaultdict(set)
    packets = 0
    with PcapReader(str(pcap)) as reader:
        for pkt in reader:
            packets += 1
            if IP not in pkt or TCP not in pkt:
                continue
            ip, tcp = pkt[IP], pkt[TCP]
            ports[ip.src][int(tcp.dport)] += 1
            flags = int(tcp.flags)
            if flags & 2 and not flags & 16:
                syn_counts[ip.src] += 1
                target_ports[(ip.src, ip.dst)].add(int(tcp.dport))
    source_summaries = []
    for src, counts in ports.items():
        n = sum(counts.values())
        entropy = -sum((k / n) * math.log2(k / n) for k in counts.values())
        ratio = syn_counts[src] / n
        source_summaries.append((n >= 50 and entropy > 6 and ratio > .7 and len(counts) > 100,
                                 n, entropy, ratio, len(counts)))
    maximum = max((len(s) for s in target_ports.values()), default=0)
    return {"sha256": hashlib.file_digest(pcap.open("rb"), "sha256").hexdigest(),
            "packets": packets, "ipv4_tcp": sum(sum(c.values()) for c in ports.values()),
            "legacy_reference_scan": any(s[0] for s in source_summaries),
            "max_distinct_syn_only_destination_ports_per_pair": maximum,
            "stated_pair_threshold_scan": maximum > 500,
            "note": "This compares predicates, not a universally valid intrusion detector. Revalidate every new capture."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    e = sub.add_parser("eurogrid")
    e.add_argument("workbook", type=Path)
    e.add_argument("--country-column", default="Country")
    e.add_argument("--region-column", default="Region")
    e.add_argument("--task", type=Path)
    e.add_argument("--reference", type=Path, help="Explicit gold slide or text reference inside task")
    e.add_argument("--output", type=Path, help="New corrected task directory; never overwrites input")
    d = sub.add_parser("dapt")
    d.add_argument("pcap", type=Path)
    a = p.parse_args()
    if a.command == "dapt":
        result = dapt(a.pcap)
    elif any((a.task, a.reference, a.output)):
        if not all((a.task, a.reference, a.output)):
            p.error("--task, --reference and --output must be supplied together")
        result = eurogrid_patch(a.task, a.workbook, a.reference, a.output, a.country_column, a.region_column)
    else:
        result = eurogrid(a.workbook, "Germany", "North", a.country_column, a.region_column)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
