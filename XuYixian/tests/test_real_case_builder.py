"""Frozen source bytes and complete scope oracles for the real-case builder."""

import copy
import hashlib
import json
import runpy
import sys
from pathlib import Path

import pytest

from contextforge.service import compile_repository
from evaluation.run import _materialize, _task_of, check_expectations


PROJECT = Path(__file__).resolve().parents[1]
REAL_CASES = PROJECT / "evaluation" / "real_cases"


@pytest.fixture
def snapshot_builder(tmp_path, monkeypatch):
    """Reconstruct the documented cache layout from committed frozen bytes."""
    cache = tmp_path / "cache"
    cache.mkdir()
    script = PROJECT / "tools" / "build_real_cases.py"
    monkeypatch.setattr(sys, "argv", [str(script), str(cache)])
    namespace = runpy.run_path(str(script))["main"].__globals__
    namespace["OUT_DIR"] = tmp_path / "out"
    manifest = json.loads((REAL_CASES / "provenance.json").read_text(encoding="utf-8"))
    source_cases = json.loads((REAL_CASES / "real_cases.cases.json").read_text(encoding="utf-8"))
    cases_by_id = {case["id"]: case for case in source_cases["cases"]}
    for spec, frozen in zip(namespace["REPOS"], manifest["repos"]):
        pin_file = cache / spec["sha_file"]
        pin_file.parent.mkdir(parents=True, exist_ok=True)
        pin_file.write_text(frozen["pinned_commit"], encoding="utf-8")
        files = cases_by_id[frozen["cases"][0]["id"]]["files"]
        for path, cache_name in spec["files"].items():
            target = cache / cache_name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(files[path].encode("utf-8"))
        commits = []
        for case in frozen["cases"]:
            commit = case["source_commit"]
            commits.append({
                "task": case["task"], "short": commit["short"],
                "full_sha": commit["full_sha"], "message": commit["message"],
                "n_files": case["commit_changed_paths_total"],
                "files": [[path] for path in case["commit_changed_paths_recorded"]],
            })
        (cache / spec["commits_file"]).write_text(json.dumps(commits), encoding="utf-8")
    manifest_path = tmp_path / "frozen-provenance.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    namespace["FROZEN_MANIFEST"] = manifest_path
    return namespace, manifest, source_cases


def _read_outputs(builder):
    out = builder["OUT_DIR"]
    return (
        json.loads((out / "real_cases.cases.json").read_text(encoding="utf-8")),
        json.loads((out / "provenance.json").read_text(encoding="utf-8")),
    )


def test_builder_preserves_crlf_when_the_manifest_records_crlf(snapshot_builder):
    builder, manifest, _ = snapshot_builder
    source = builder["CACHE"] / builder["REPOS"][0]["files"]["AGENTS.md"]
    raw = source.read_bytes().replace(b"\n", b"\r\n")
    source.write_bytes(raw)
    record = manifest["repos"][0]["instruction_and_reference_files"][0]
    record.update(sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw))
    builder["FROZEN_MANIFEST"].write_text(json.dumps(manifest), encoding="utf-8")

    assert builder["main"]() == 0
    generated, provenance = _read_outputs(builder)
    embedded = generated["cases"][0]["files"]["AGENTS.md"].encode("utf-8")
    assert embedded == raw
    assert provenance["repos"][0]["instruction_and_reference_files"][0] == record


@pytest.mark.parametrize("mutation", ["crlf", "content"])
def test_builder_rejects_cache_drift_before_writing_outputs(snapshot_builder, mutation):
    builder, _, _ = snapshot_builder
    source = builder["CACHE"] / builder["REPOS"][0]["files"]["AGENTS.md"]
    raw = source.read_bytes()
    changed = raw.replace(b"\n", b"\r\n") if mutation == "crlf" else raw + b"\nAltered rule.\n"
    source.write_bytes(changed)

    with pytest.raises(SystemExit, match="frozen snapshot"):
        builder["main"]()
    assert not builder["OUT_DIR"].exists()


def test_builder_rejects_a_different_snapshot_pin(snapshot_builder):
    builder, _, _ = snapshot_builder
    (builder["CACHE"] / builder["REPOS"][0]["sha_file"]).write_text("0" * 40, encoding="utf-8")

    with pytest.raises(SystemExit, match="frozen snapshot"):
        builder["main"]()
    assert not builder["OUT_DIR"].exists()


def test_builder_rejects_source_commit_provenance_drift(snapshot_builder):
    builder, _, _ = snapshot_builder
    path = builder["CACHE"] / builder["REPOS"][0]["commits_file"]
    commits = json.loads(path.read_text(encoding="utf-8"))
    commits[0]["full_sha"] = "0" * 40
    path.write_text(json.dumps(commits), encoding="utf-8")

    with pytest.raises(SystemExit, match="frozen case"):
        builder["main"]()
    assert not builder["OUT_DIR"].exists()


@pytest.mark.parametrize("extra_changed", [
    "apps/bundle-analyzer/example.ts", "evals/example.ts",
])
def test_generated_scope_oracle_rejects_each_extra_instruction_source(
        snapshot_builder, tmp_path, extra_changed):
    builder, _, _ = snapshot_builder
    assert builder["main"]() == 0
    generated, _ = _read_outputs(builder)
    frozen_case = generated["cases"][0]
    changed_case = copy.deepcopy(frozen_case)
    changed_case["changed_files"].append(extra_changed)
    root = _materialize(changed_case, tmp_path / "compiled")
    result = compile_repository(root, _task_of(changed_case))

    failures = check_expectations(
        frozen_case, result.exit_code, json.loads(result.report), result.bundle)
    assert [failure["field"] for failure in failures] == ["excluded_sources"]


def test_regeneration_retains_frozen_source_bytes_and_provenance(snapshot_builder):
    builder, frozen_provenance, frozen_cases = snapshot_builder
    assert builder["main"]() == 0
    generated, provenance = _read_outputs(builder)
    assert provenance == frozen_provenance
    assert len(generated["cases"]) == 12
    for actual, frozen in zip(generated["cases"], frozen_cases["cases"]):
        assert actual["files"] == frozen["files"]
        assert actual["changed_files"] == frozen["changed_files"]
        assert actual["task"] == frozen["task"]
        assert actual["budget"] == frozen["budget"]
