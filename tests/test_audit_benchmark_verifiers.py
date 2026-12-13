"""Regression tests for the guardrails; no benchmark assets are needed."""
import importlib.util
import json
from pathlib import Path
from zipfile import ZipFile

import pytest

spec = importlib.util.spec_from_file_location(
    "audit_benchmark_verifiers",
    Path(__file__).resolve().parents[1] / "scripts/audit_benchmark_verifiers.py",
)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


def test_rubric_correction_is_scoped():
    original = json.dumps({"verifiers": [{"id": audit.VERIFIER, "positive": audit.NEW,
                                         "negative": "other than " + audit.OLD},
                                        {"id": "other", "positive": "unchanged"}]}, indent=2)
    fixed = audit.corrected_rubric(original)
    assert fixed == original.replace(audit.OLD, audit.NEW)
    assert json.loads(fixed)["verifiers"][1] == json.loads(original)["verifiers"][1]


def test_rubric_refuses_unrelated_value():
    original = json.dumps({"id": "other", "negative": audit.OLD, "positive": audit.NEW})
    with pytest.raises(ValueError):
        audit.corrected_rubric(original)


def test_rubric_refuses_duplicate_obsolete_literal():
    original = json.dumps({"verifiers": [{"id": audit.VERIFIER, "positive": audit.NEW,
                                         "negative": audit.OLD}],
                           "unrelated": audit.OLD})
    with pytest.raises(ValueError):
        audit.corrected_rubric(original)


def test_reference_correction_preserves_other_zip_members(tmp_path):
    source, dest = tmp_path / "reference.pptx", tmp_path / "corrected.pptx"
    with ZipFile(source, "w") as f:
        f.writestr("ppt/slides/slide1.xml", "<t>" + audit.OLD + "</t>")
        f.writestr("other.xml", "<untouched/>")
    audit.corrected_reference(source, dest)
    with ZipFile(dest) as f:
        assert f.read("ppt/slides/slide1.xml") == ("<t>" + audit.NEW + "</t>").encode()
        assert f.read("other.xml") == b"<untouched/>"
    with ZipFile(source) as f:
        assert audit.OLD.encode() in f.read("ppt/slides/slide1.xml")


def test_rounding_and_ratio_of_sums(tmp_path):
    openpyxl = pytest.importorskip("openpyxl")
    book = openpyxl.Workbook()
    sheet = book.active
    sheet.title = "Avoided_Curtailment_Value"
    sheet.append(["Country", "Region", "Avoided_Curtailment_Value_EUR", "Value_per_MWh_EUR"])
    for i in range(6):
        sheet.append(["Germany", "North", 100 + i, 1 + i])
    sheet.append(["Germany", "South", 999, 1])
    path = tmp_path / "synthetic.xlsx"
    book.save(path)
    stats = audit.eurogrid(path, "Germany", "North", "Country", "Region")
    assert stats["rows"] == 6
    assert stats["numerator"] == "615"
    assert stats["denominator"] == "21"
    assert stats["rounded"] == "29.29"
    assert stats["ratio_of_sums"] != stats["mean_of_ratios"]


def test_dapt_predicates_can_disagree(tmp_path):
    scapy = pytest.importorskip("scapy.all")
    pcap = tmp_path / "synthetic.pcap"
    # Offline synthetic packets only: no traffic is transmitted.
    packets = [scapy.Ether()/scapy.IP(src="192.0.2.1",dst="192.0.2.2")/
               scapy.TCP(dport=port, flags="S") for port in range(10000, 10501)]
    packets += [scapy.Ether()/scapy.IP(src="192.0.2.1",dst="192.0.2.2")/
                scapy.TCP(dport=22, flags="A") for _ in range(5000)]
    scapy.wrpcap(str(pcap), packets)
    stats = audit.dapt(pcap)
    assert stats["max_distinct_syn_only_destination_ports_per_pair"] == 501
    assert stats["stated_pair_threshold_scan"] is True
    assert stats["legacy_reference_scan"] is False
