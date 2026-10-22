"""Independent adversarial tests for the evaluation harness, not model outcomes."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from evaluation import run as er


def _case(**changes):
    case = {"id": "safe", "files": {"AGENTS.md": "# Required\nKeep tests.\n"},
            "config": None, "task": "fix", "changed_files": ["src/a.py"],
            "budget": 4096, "synthetic_expected": {"exit_code": 0}}
    case.update(changes)
    return case


def _run(tmp_path, case, labels=None):
    case_file = tmp_path / "cases.json"
    case_file.write_text(json.dumps({"cases": [case]}), encoding="utf-8")
    args = ["--cases", str(case_file), "--output", str(tmp_path / "result")]
    if labels is not None:
        label_file = tmp_path / "labels.json"
        label_file.write_text(json.dumps(labels), encoding="utf-8")
        args += ["--labels", str(label_file)]
    return er.main(args)


@pytest.mark.parametrize("unsafe", ["../escape", "/absolute", "a/../../escape", "a\\b", "C:/escape",
                                   "a//b", "./file", "bad\x00file"])
def test_fixture_path_escape_is_rejected_before_any_materialization(tmp_path, unsafe):
    with pytest.raises(er.EvaluationError):
        er._materialize(_case(files={"AGENTS.md": "Valid.", unsafe: "Escape."}), tmp_path / "base")
    assert not (tmp_path / "base").exists()


@pytest.mark.parametrize("bad_id", ["../escape", "/absolute", ".", "", 5, ["bad"]])
def test_invalid_case_ids_are_rejected_without_output(tmp_path, bad_id):
    assert _run(tmp_path, _case(id=bad_id)) == 2
    assert not (tmp_path / "result").exists()


def test_preexisting_predictable_staging_content_is_preserved(tmp_path):
    historical_stage = tmp_path / ".result.staging"
    historical_stage.mkdir()
    sentinel = historical_stage / "owned-by-user.txt"
    sentinel.write_text("Do not delete me.", encoding="utf-8")
    assert _run(tmp_path, _case()) == 0
    assert sentinel.read_text(encoding="utf-8") == "Do not delete me."
    assert sorted(path.name for path in tmp_path.glob(".result.staging*")) == [".result.staging"]


def test_fixture_symlink_cannot_redirect_a_write(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    base = tmp_path / "base"
    root = base / "safe"
    root.mkdir(parents=True)
    (root / "nested").symlink_to(outside, target_is_directory=True)
    with pytest.raises(er.EvaluationError):
        er._materialize(_case(files={"nested/escaped.txt": "bad"}), base)
    assert not list(outside.iterdir())


def test_repeated_fixture_cannot_overwrite_different_existing_content(tmp_path):
    root = er._materialize(_case(), tmp_path)
    original = (root / "AGENTS.md").read_bytes()
    with pytest.raises(er.EvaluationError):
        er._materialize(_case(files={"AGENTS.md": "Different content."}), tmp_path)
    assert (root / "AGENTS.md").read_bytes() == original


@pytest.mark.parametrize("payload", ["{", "null", "[]", '{"cases": []}',
                                    '{"cases": ["not an object"]}'])
def test_malformed_case_json_has_defined_exit_without_traceback(tmp_path, capsys, payload):
    cases = tmp_path / "cases.json"
    cases.write_text(payload, encoding="utf-8")
    assert er.main(["--cases", str(cases), "--output", str(tmp_path / "out")]) == 2
    assert "evaluation aborted:" in capsys.readouterr().err
    assert not (tmp_path / "out").exists()


def test_duplicate_case_ids_are_not_silently_overwritten(tmp_path):
    path = tmp_path / "cases.json"
    path.write_text(json.dumps({"cases": [_case(), _case()]}), encoding="utf-8")
    assert er.main(["--cases", str(path), "--output", str(tmp_path / "out")]) == 2
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize("entry", [
    [], {"required_rule_ids": "a", "irrelevant_rule_ids": []},
    {"required_rule_ids": [], "irrelevant_rule_ids": [], "case_id": "wrong"},
    {"required_rule_ids": ["a", "a"], "irrelevant_rule_ids": []},
    {"required_rule_ids": ["a"], "irrelevant_rule_ids": ["a"]},
    {"required_rule_ids": [], "irrelevant_rule_ids": [], "expected_diagnostics": ["CODE"]},
    {"required_rule_ids": [], "irrelevant_rule_ids": [], "annotator": 2},
])
def test_malformed_labels_are_not_presented_as_evidence(tmp_path, entry):
    assert _run(tmp_path, _case(), labels={"safe": entry}) == 2
    assert not (tmp_path / "result").exists()


def test_supplied_names_do_not_establish_verified_human_annotation(tmp_path):
    labels = {"safe": {"required_rule_ids": [], "irrelevant_rule_ids": [],
                       "annotator": "Synthetic test name A", "second_annotator": "Synthetic test name B"}}
    assert _run(tmp_path, _case(), labels=labels) == 0
    report = json.loads((tmp_path / "result" / "metrics.json").read_text(encoding="utf-8"))
    assert report["results"][0]["methods"]["contextforge"]["annotation_review_status"] == "unverified_supplied_labels"


def test_generated_template_cannot_allocate_unbounded_format_width():
    with pytest.raises(er.EvaluationError):
        er._generated_files({"files": 1, "path_template": "{index:1000000000d}.md"})


def test_nfr_corpus_has_exactly_100_instruction_files_and_one_mib(tmp_path):
    payload = json.loads((er.REPO_ROOT / "evaluation/performance_case.json").read_text(encoding="utf-8"))
    case = payload["cases"][0]
    root = er._materialize(case, tmp_path)
    files = [path for path in root.rglob("*") if path.is_file()]
    assert len(files) == 100
    assert sum(path.stat().st_size for path in files) == 1_048_576
    assert case["performance_contract"] == {
        "instruction_files": 100, "total_instruction_bytes": 1_048_576, "p95_ms": 1000,
    }


def test_fatal_does_not_satisfy_uncheckable_report_expectations(tmp_path):
    case = _case(config="schema_version = 999\n", synthetic_expected={"exit_code": 2, "within_budget": True})
    _, failures, _ = er.run_case(case, tmp_path, None)
    assert failures == [{"case": "safe", "field": "within_budget", "expected": True, "actual": "no-report"}]


def test_owned_scratch_is_canonicalized_before_cli_performance(tmp_path, monkeypatch):
    """Model macOS /var -> /private/var without changing compiler security."""
    real_parent = tmp_path / "real-temp"
    real_parent.mkdir()
    alias_parent = tmp_path / "temp-alias"
    alias_parent.symlink_to(real_parent, target_is_directory=True)
    actual_mkdtemp = er.tempfile.mkdtemp

    def aliased_mkdtemp(*args, **kwargs):
        if kwargs.get("prefix") == "cf-eval-":
            created = Path(actual_mkdtemp(prefix="cf-eval-", dir=real_parent))
            return str(alias_parent / created.name)
        return actual_mkdtemp(*args, **kwargs)

    observed = []
    actual_run_case = er.run_case

    def checked_run_case(case, base, labels):
        assert base == base.resolve()
        observed.append("functional")
        return actual_run_case(case, base, labels)

    def checked_performance(case, work_root):
        assert work_root == work_root.resolve()
        assert work_root.parent == real_parent.resolve()
        observed.append("performance")
        return {"assertion_failures": [], "durations_seconds": []}

    monkeypatch.setattr(er.tempfile, "mkdtemp", aliased_mkdtemp)
    monkeypatch.setattr(er, "run_case", checked_run_case)
    monkeypatch.setattr(er, "measure_performance", checked_performance)
    cases = tmp_path / "cases.json"
    cases.write_text(json.dumps({"cases": [_case()]}), encoding="utf-8")
    assert er.main(["--cases", str(cases), "--performance", str(cases),
                    "--output", str(tmp_path / "out")]) == 0
    assert observed == ["functional", "performance"]
    assert not list(real_parent.iterdir()), "only the owned scratch is cleaned after the run"
    assert alias_parent.is_symlink(), "the caller's alias itself must be preserved"
