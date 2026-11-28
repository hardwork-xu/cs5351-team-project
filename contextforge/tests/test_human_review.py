"""Independent checks for source fidelity, blank forms, and safe preparation."""

import copy
import hashlib
import json
import re
import runpy
from pathlib import Path

import pytest

from contextforge.readers import read_rules


PROJECT = Path(__file__).resolve().parents[1]
CORPUS = PROJECT / "evaluation" / "real_cases"
PACKET = PROJECT / "evaluation" / "human_review"
TOOL = runpy.run_path(str(PROJECT / "tools" / "prepare_human_review.py"))
IDS = ("jg01-fix-promql-escape", "jg03-refactor-span-options", "uv01-fix-wheel-tags")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def tracked(path):
    return path.read_text(encoding="utf-8").encode("utf-8")


@pytest.fixture
def sources():
    return tuple(json.loads((CORPUS / name).read_bytes()) for name in (
        "real_cases.cases.json", "provenance.json"))


def save_sources(directory, sources):
    directory.mkdir()
    for name, data in zip(("real_cases.cases.json", "provenance.json"), sources):
        (directory / name).write_text(json.dumps(data), encoding="utf-8")
    return directory


def test_committed_packet_is_reproducible_and_uncollected():
    actual = TOOL["build_packet"]()
    assert set(actual) == {"cases.md", "response-template.md", "manifest.json"}
    assert actual == TOOL["build_packet"]()
    assert actual == {name: tracked(PACKET / name) for name in actual}
    manifest = json.loads(actual["manifest.json"])
    assert manifest["status"] == "prepared_not_run"
    assert manifest["human_labels_collected"] is False
    assert tuple(case["id"] for case in manifest["cases"]) == IDS
    assert [len(case["blocks"]) for case in manifest["cases"]] == [16, 16, 1]
    assert manifest["packet_sha256"] == sha(actual["cases.md"])
    for name, digest in manifest["artifacts"].items():
        assert sha(actual[name]) == digest
    for name, digest in manifest["inputs"].items():
        assert sha(tracked(CORPUS / name)) == digest
    for name, digest in manifest["implementation"].items():
        assert sha(tracked(PROJECT / name)) == digest


def test_git_crlf_checkout_does_not_change_packet_or_embedded_source_bytes(tmp_path):
    corpus = tmp_path / "corpus"
    corpus.mkdir()
    for name in ("real_cases.cases.json", "provenance.json"):
        (corpus / name).write_bytes(tracked(CORPUS / name).replace(b"\n", b"\r\n"))
    assert TOOL["build_packet"](corpus) == TOOL["build_packet"]()


def test_each_source_block_matches_independent_reader_and_provenance(tmp_path, sources):
    data, provenance = sources
    originals = {case["id"]: case for case in data["cases"]}
    packet = TOOL["build_packet"]()
    manifest = json.loads(packet["manifest.json"])
    for case in manifest["cases"]:
        original = originals[case["id"]]
        repo = next(repo for repo in provenance["repos"] if any(
            item["id"] == case["id"] for item in repo["cases"]))
        spec = next(item for item in repo["cases"] if item["id"] == case["id"])
        assert case["source_files"] == repo["instruction_and_reference_files"]
        assert case["instruction_pin"] == repo["pinned_commit"]
        assert case["task_commit"] == spec["source_commit"]["full_sha"]
        assert case["task"] == original["task"] == spec["task"]
        assert case["changed_files"] == original["changed_files"] == spec["case_changed_files"]
        root = (tmp_path / case["id"]).resolve()
        for record in case["source_files"]:
            raw = original["files"][record["path"]].encode("utf-8")
            assert len(raw) == record["bytes"] and sha(raw) == record["sha256"]
            path = root / record["path"]
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
        rules = sorted(read_rules(root).rules, key=lambda rule: rule.source.sort_key())
        assert len(rules) == len(case["blocks"])
        for index, (rule, block) in enumerate(zip(rules, case["blocks"]), 1):
            assert block == dict(block=f"B{index:02d}", rule_id=rule.id,
                                 path=rule.source.path, start_line=rule.source.start_line,
                                 end_line=rule.source.end_line,
                                 text_sha256=sha(rule.text.encode("utf-8")))
            assert rule.text.encode("utf-8") in packet["cases.md"]


def test_forms_are_blank_and_diagnostic_outcomes_cannot_leak(tmp_path, sources, monkeypatch):
    import contextforge.service

    def forbid_compilation(*args, **kwargs):
        pytest.fail("Reviewer packet must not invoke compiler selection")

    monkeypatch.setattr(contextforge.service, "compile_repository", forbid_compilation)
    original = TOOL["build_packet"]()
    for case in sources[0]["cases"]:
        case["synthetic_expected"] = {"UNIQUE_OUTCOME_SENTINEL": "selected reason secret"}
        case["compiler_report"] = {"UNIQUE_REPORT_SENTINEL": "not reviewer data"}
    modified = TOOL["build_packet"](save_sources(tmp_path / "corpus", sources))
    assert modified["cases.md"] == original["cases.md"]
    assert modified["response-template.md"] == original["response-template.md"]
    assert all(b"UNIQUE_" not in raw for raw in modified.values())
    response = modified["response-template.md"].decode("utf-8")
    rows = re.findall(r"^\| (B\d+) \|([^|]*)\|([^|]*)\|$", response, re.MULTILINE)
    assert len(rows) == 33
    assert all(not label.strip() and not reason.strip() for _, label, reason in rows)
    assert f"Packet SHA-256: `{sha(modified['cases.md'])}`" in response
    assert re.findall(r"^## (\S+)", response, re.MULTILINE)[:3] == list(IDS)
    assert [block for block, _, _ in rows] == [
        f"B{index:02d}" for count in (16, 16, 1) for index in range(1, count + 1)]


@pytest.mark.parametrize("mutation", [
    "content", "missing_file", "task", "changed_path", "config", "provenance_task",
    "source_traversal", "changed_traversal", "duplicate_case", "duplicate_provenance",
])
def test_invalid_input_is_refused_without_creating_output(tmp_path, sources, mutation):
    data, provenance = sources
    case = next(case for case in data["cases"] if case["id"] == IDS[0])
    repo = next(repo for repo in provenance["repos"] if repo["repo_url"].endswith("/jaeger"))
    spec = next(item for item in repo["cases"] if item["id"] == IDS[0])
    if mutation == "content":
        case["files"]["AGENTS.md"] += "\nUnrecorded edit.\n"
    elif mutation == "missing_file":
        del case["files"]["AGENTS.md"]
    elif mutation == "task":
        case["task"] = "docs"
    elif mutation == "changed_path":
        case["changed_files"] = ["other/file.py"]
    elif mutation == "config":
        case["config"] = {}
    elif mutation == "provenance_task":
        spec["task"] = "docs"
    elif mutation == "source_traversal":
        case["files"]["../AGENTS.md"] = case["files"].pop("AGENTS.md")
        next(r for r in repo["instruction_and_reference_files"] if r["path"] == "AGENTS.md")["path"] = "../AGENTS.md"
    elif mutation == "changed_traversal":
        case["changed_files"] = spec["case_changed_files"] = ["../outside.py"]
        spec["commit_changed_paths_recorded"] = ["../outside.py"]
    elif mutation == "duplicate_case":
        data["cases"].append(copy.deepcopy(case))
    elif mutation == "duplicate_provenance":
        repo["cases"].append(copy.deepcopy(spec))
    corpus = save_sources(tmp_path / "corpus", sources)
    output = tmp_path / "not-created" / "packet"
    with pytest.raises(TOOL["PacketError"]):
        TOOL["write_packet"](output, corpus)
    assert not output.parent.exists()
    assert not (tmp_path / "outside.py").exists()


def test_new_output_is_exact_and_existing_output_is_never_overwritten(tmp_path):
    output = tmp_path / "packet"
    TOOL["write_packet"](output)
    expected = TOOL["build_packet"]()
    assert {path.name: path.read_bytes() for path in output.iterdir()} == expected
    response = output / "response-template.md"
    response.write_bytes(b"Real reviewer notes must survive.\n")
    with pytest.raises(TOOL["PacketError"], match="already exists"):
        TOOL["write_packet"](output)
    assert response.read_bytes() == b"Real reviewer notes must survive.\n"


def test_partial_write_failure_removes_only_new_packet(tmp_path, monkeypatch):
    output = tmp_path / "packet"
    sibling = tmp_path / "reviewer-notes.md"
    sibling.write_bytes(b"Preserve me")
    original_open = Path.open

    def fail_second_file(path, *args, **kwargs):
        if path == output / "response-template.md" and args == ("xb",):
            raise OSError("simulated output failure")
        return original_open(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", fail_second_file)
    with pytest.raises(OSError, match="simulated output failure"):
        TOOL["write_packet"](output)
    assert not output.exists()
    assert sibling.read_bytes() == b"Preserve me"


@pytest.mark.parametrize("location", ["output", "corpus"])
def test_parent_traversal_rejected_before_any_file_open_or_write(tmp_path, monkeypatch, location):
    root = tmp_path.resolve()
    output = root / "packet"
    corpus = CORPUS
    if location == "output":
        output = root / "unused" / ".." / "packet"
    else:
        corpus = root / "unused" / ".." / "corpus"

    def forbid_io(*args, **kwargs):
        pytest.fail("Traversal must be rejected before opening files or creating directories")

    monkeypatch.setattr(Path, "open", forbid_io)
    monkeypatch.setattr(Path, "mkdir", forbid_io)
    with pytest.raises(TOOL["PacketError"], match="parent traversal"):
        TOOL["write_packet"](output, corpus)
    assert list(root.iterdir()) == []


@pytest.mark.parametrize("location", ["output", "corpus"])
def test_symlink_then_parent_traversal_cannot_redirect_preparation(tmp_path, sources, location):
    root = tmp_path.resolve()
    external = root / "outside"
    nested = external / "nested"
    nested.mkdir(parents=True)
    corpus = save_sources(external / "corpus", sources)
    link = root / "link"
    try:
        link.symlink_to(nested, target_is_directory=True)
    except (OSError, NotImplementedError) as exc:
        pytest.skip(f"Directory symlinks unavailable: {exc}")
    output = root / "packet"
    if location == "output":
        output = link / ".." / "packet"
    else:
        corpus = link / ".." / "corpus"
    before = {path.relative_to(root) for path in root.rglob("*")}
    with pytest.raises(TOOL["PacketError"], match="parent traversal"):
        TOOL["write_packet"](output, corpus)
    assert {path.relative_to(root) for path in root.rglob("*")} == before
    assert not (root / "packet").exists()
    assert not (external / "packet").exists()
