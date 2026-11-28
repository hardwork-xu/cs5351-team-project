"""Synthetic responses exercise collection; they are NOT human study results."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest

PROJECT = Path(__file__).resolve().parents[1]
PACKET = PROJECT / "evaluation/human_review"
TOOL = PROJECT / "tools/collect_human_review.py"


def completed(alias="synthetic-a"):
    text = (PACKET / "response-template.md").read_text(encoding="utf-8")
    text = text.replace("Reviewer alias: ___", f"Reviewer alias: {alias}")
    text = text.replace("Completed on (date and time zone): ___", "Completed on (date and time zone): 2026-11-13 UTC+08:00")
    text = text.replace("seen before completion? ___", "seen before completion? no")
    text = text.replace("(links, or write none): ___", "(links, or write none): none")
    return text.replace("| | |", "| required | Synthetic fixture: applicable constraint. |")


def run(tmp_path, first=None, second=None, packet=PACKET):
    a, b = tmp_path / "a.md", tmp_path / "b.md"
    a.write_text(completed() if first is None else first, encoding="utf-8")
    b.write_text(completed("synthetic-b") if second is None else second, encoding="utf-8")
    out = tmp_path / "result"
    proc = subprocess.run([sys.executable, str(TOOL), "--packet", str(packet),
                           "--reviewer-a", str(a), "--reviewer-b", str(b),
                           "--output", str(out)], capture_output=True, text=True)
    return proc, out, a, b


def test_agreement_maps_all_33_blocks_and_preserves_originals(tmp_path):
    proc, out, a, b = run(tmp_path)
    assert proc.returncode == 0, proc.stderr
    summary = json.loads((out / "review-summary.json").read_text())
    assert summary["judgments_per_reviewer"] == 33
    assert summary["agreement_count"] == 33
    assert summary["agreement_ratio"] == 1.0
    assert summary["disagreements"] == []
    assert summary["annotation_review_status"] == "unverified_supplied_labels"
    assert summary["independence_verified"] is False
    for tag, original in (("a", a), ("b", b)):
        assert (out / f"reviewer-{tag}.md").read_bytes() == original.read_bytes()
        assert summary["reviewers"][tag]["original_sha256"] == hashlib.sha256(original.read_bytes()).hexdigest()
    labels = json.loads((out / "labels.json").read_text())
    manifest = json.loads((PACKET / "manifest.json").read_text())
    assert set(labels) == {case["id"] for case in manifest["cases"]}
    for case in manifest["cases"]:
        assert labels[case["id"]]["required_rule_ids"] == [b["rule_id"] for b in case["blocks"]]
        assert labels[case["id"]]["irrelevant_rule_ids"] == []


def test_disagreement_never_publishes_labels(tmp_path):
    second = completed("synthetic-b").replace("| B01 | required |", "| B01 | irrelevant |", 1)
    proc, out, _, _ = run(tmp_path, second=second)
    assert proc.returncode == 1, proc.stderr
    summary = json.loads((out / "review-summary.json").read_text())
    assert summary["agreement_count"] == 32
    assert summary["status"] == "disagreement_pending"
    assert summary["disagreements"][0]["block"] == "B01"
    assert summary["disagreements"][0]["reviewer_a"]["label"] == "required"
    assert summary["disagreements"][0]["reviewer_b"]["label"] == "irrelevant"
    assert not (out / "labels.json").exists()


@pytest.mark.parametrize("label", ["useful", "uncertain", "irrelevant"])
def test_four_labels_are_preserved_without_invented_required_values(tmp_path, label):
    a = completed().replace("| required |", f"| {label} |")
    b = completed("synthetic-b").replace("| required |", f"| {label} |")
    proc, out, _, _ = run(tmp_path, a, b)
    assert proc.returncode == 0, proc.stderr
    summary = json.loads((out / "review-summary.json").read_text())
    assert summary["reviewers"]["a"]["label_counts"][label] == 33
    labels = json.loads((out / "labels.json").read_text())
    assert sum(len(x["required_rule_ids"]) for x in labels.values()) == 0
    assert sum(len(x["irrelevant_rule_ids"]) for x in labels.values()) == (33 if label == "irrelevant" else 0)


@pytest.mark.parametrize("mutate", [
    lambda t: (PACKET / "response-template.md").read_text(encoding="utf-8"),
    lambda t: t.replace("Reviewer alias: synthetic-a", "Reviewer alias: ___"),
    lambda t: t.replace("seen before completion? no", "seen before completion? yes"),
    lambda t: t.replace("seen before completion? no", "seen before completion? maybe"),
    lambda t: t.replace("UTC+08:00", ""),
    lambda t: t.replace("2026-11-13", "2026-02-30"),
    lambda t: t.replace("(links, or write none): none", "(links, or write none): ___"),
    lambda t: t.replace("| B01 | required |", "| B01 | unknown |", 1),
    lambda t: t.replace("| B01 | required |", "| B99 | required |", 1),
    lambda t: t.replace("Synthetic fixture: applicable constraint.", "___", 1),
    lambda t: t.replace("| B02 |", "| B01 |", 1),
    lambda t: t.replace("## jg01-fix-promql-escape", "## unexpected-case"),
    lambda t: t.replace("## jg03-refactor-span-options", "## jg01-fix-promql-escape"),
    lambda t: t.replace("Reviewer alias:", "Reviewer alias: duplicate\nReviewer alias:"),
    lambda t: t.replace("Packet SHA-256: `", "Packet SHA-256: `0", 1),
    lambda t: t.replace("| B01 | required | Synthetic fixture: applicable constraint. |\n", "", 1),
    lambda t: t.replace("Synthetic fixture: applicable constraint.", "bad | extra cell", 1),
])
def test_invalid_form_publishes_nothing(tmp_path, mutate):
    proc, out, _, _ = run(tmp_path, first=mutate(completed()))
    assert proc.returncode == 2, proc.stdout + proc.stderr
    assert not out.exists()


def test_same_alias_is_refused_case_insensitively(tmp_path):
    proc, out, _, _ = run(tmp_path, second=completed("SYNTHETIC-A"))
    assert proc.returncode == 2
    assert not out.exists()


def test_crlf_responses_and_escaped_reason_separator(tmp_path):
    first = completed().replace("applicable constraint.", r"reason a \| reason b")
    proc, out, _, _ = run(tmp_path, first=first.replace("\n", "\r\n"))
    assert proc.returncode == 0, proc.stderr
    assert (out / "reviewer-a.md").read_bytes().count(b"\r") > 0


def test_existing_output_is_untouched(tmp_path):
    out = tmp_path / "result"
    out.mkdir()
    sentinel = out / "keep.txt"
    sentinel.write_bytes(b"keep")
    proc, _, _, _ = run(tmp_path)
    assert proc.returncode == 2
    assert list(out.iterdir()) == [sentinel]
    assert sentinel.read_bytes() == b"keep"


def test_tampered_packet_mapping_is_not_trusted(tmp_path):
    packet = tmp_path / "packet"
    packet.mkdir()
    for name in ("manifest.json", "cases.md", "response-template.md"):
        (packet / name).write_bytes((PACKET / name).read_bytes())
    manifest = json.loads((packet / "manifest.json").read_text())
    manifest["cases"][0]["blocks"][0]["rule_id"] = "0" * 64
    (packet / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    proc, out, _, _ = run(tmp_path, packet=packet)
    assert proc.returncode == 2
    assert not out.exists()


@pytest.mark.parametrize("location", ["packet", "reviewer-a", "output"])
def test_parent_traversal_rejected(tmp_path, location):
    a = tmp_path / "a.md"
    b = tmp_path / "b.md"
    a.write_text(completed(), encoding="utf-8")
    b.write_text(completed("synthetic-b"), encoding="utf-8")
    paths = {"packet": PACKET, "reviewer-a": a, "reviewer-b": b, "output": tmp_path / "result"}
    paths[location] = tmp_path / "unused" / ".." / paths[location].name
    args = [arg for key, value in paths.items() for arg in (f"--{key}", str(value))]
    proc = subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True)
    assert proc.returncode == 2
    assert "parent traversal" in proc.stderr
    assert not (tmp_path / "result").exists()


def test_symlink_input_refused(tmp_path):
    target = tmp_path / "actual.md"
    target.write_text(completed(), encoding="utf-8")
    link = tmp_path / "linked.md"
    try:
        link.symlink_to(target)
    except (OSError, NotImplementedError):
        pytest.skip("file symlinks unavailable")
    proc = subprocess.run([sys.executable, str(TOOL), "--reviewer-a", str(link),
                           "--reviewer-b", str(target), "--output", str(tmp_path / "result")],
                          capture_output=True, text=True)
    assert proc.returncode == 2
    assert not (tmp_path / "result").exists()


def test_exported_synthetic_labels_are_accepted_by_real_evaluator(tmp_path):
    """Integration only: these generated labels are not a human evaluation."""
    proc, out, _, _ = run(tmp_path)
    assert proc.returncode == 0, proc.stderr
    result = tmp_path / "evaluation"
    proc = subprocess.run([
        sys.executable, "-m", "evaluation.run", "--cases",
        str(PROJECT / "evaluation/real_cases/real_cases.cases.json"),
        "--labels", str(out / "labels.json"), "--output", str(result),
    ], cwd=PROJECT, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert (result / "metrics.json").exists()


def test_failed_publication_removes_only_new_output(tmp_path, monkeypatch):
    from tools.collect_human_review import collect_reviews

    a, b = tmp_path / "a.md", tmp_path / "b.md"
    a.write_text(completed(), encoding="utf-8")
    b.write_text(completed("synthetic-b"), encoding="utf-8")
    original_a = a.read_bytes()
    output = tmp_path / "result"
    original_open = Path.open

    def fail_second_output(path, *args, **kwargs):
        if path == output / "reviewer-b.md":
            raise OSError("simulated disk failure")
        return original_open(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", fail_second_output)
    with pytest.raises(OSError, match="simulated disk failure"):
        collect_reviews(PACKET, a, b, output)
    assert not output.exists()
    assert a.read_bytes() == original_a
    assert b.exists()


def test_oversized_input_refused_without_publication(tmp_path):
    from tools.collect_human_review import MAX_INPUT_BYTES, ReviewError, collect_reviews

    a, b = tmp_path / "a.md", tmp_path / "b.md"
    a.write_bytes(b"x" * (MAX_INPUT_BYTES + 1))
    b.write_text(completed("synthetic-b"), encoding="utf-8")
    out = tmp_path / "result"
    with pytest.raises(ReviewError, match="2 MiB"):
        collect_reviews(PACKET, a, b, out)
    assert not out.exists()
