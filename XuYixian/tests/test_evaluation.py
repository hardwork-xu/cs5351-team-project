"""Baseline selection and metrics behavior (T8) plus the R5 evaluation harness.
Matrix A35, A44-A46, and R5: metric denominators, label loading, real expectation assertions,
CLI-level performance measurement bookkeeping.
"""

import json
import platform
import shutil
import statistics
import subprocess
import tempfile
from pathlib import Path

import pytest

from contextforge.config import bind_config, load_config
from contextforge.models import TaskSpec, TaskType
from contextforge.readers import read_rules
from contextforge.render import render_bundle
from contextforge.scope import resolve_scope
from contextforge.service import compile_repository

from evaluation import run as er
from evaluation.baselines import calculate_metrics, diagnostic_match_metrics, select_baseline


def _setup(tmp_path):
    (tmp_path / "AGENTS.md").write_text("# Global\nBase.\n", encoding="utf-8")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "auth").mkdir()
    (tmp_path / "src" / "auth" / "AGENTS.md").write_text("# Auth\nSubtree.\n", encoding="utf-8")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "unrelated.instructions.md").write_text("# nope\n", encoding="utf-8")  # not discovered
    read = read_rules(tmp_path)
    task = TaskSpec(task_type=TaskType.FIX, changed_files=("src/auth/login.py",), budget=4096)
    scoped = resolve_scope(read.rules, task, bind_config(read.rules, load_config(tmp_path, None)))
    return read, task, scoped


def test_all_baseline_includes_every_rule(tmp_path):
    read, task, scoped = _setup(tmp_path)
    sel = select_baseline("all", read, scoped)
    assert {r.id for r in sel} == {r.id for r in read.rules}


def test_path_baseline_ignores_optional_task_filter(tmp_path):
    read, task, scoped = _setup(tmp_path)
    # path baseline only drops determined source-scope mismatches, never re-runs task filtering.
    sel = select_baseline("path", read, scoped)
    assert len(sel) >= 1
    statuses = {sr.rule.id: sr.scope_status for sr in scoped}
    for r in sel:
        assert statuses[r.id].value != "not_matched"


def test_unknown_baseline_method_rejected(tmp_path):
    read, task, scoped = _setup(tmp_path)
    try:
        select_baseline("model", read, scoped)
    except ValueError:
        return
    raise AssertionError("expected ValueError for unsupported method")


def test_missing_human_labels_are_not_fabricated():
    m = calculate_metrics(included_ids=set(), body_bytes={}, bundle_bytes=80,
                          all_bundle_bytes=80, human_labels=None)
    assert m["required_retention"] is None
    assert m["irrelevant_body_ratio"] is None
    assert m["human_labels_status"] == "not_collected"


def test_zero_denominator_is_none_not_error():
    m = calculate_metrics(included_ids=set(), body_bytes={}, bundle_bytes=0,
                          all_bundle_bytes=0, human_labels=None)
    assert m["size_ratio_vs_all"] is None


def test_metrics_with_labels_are_computed():
    body = {"a": 100, "b": 100}
    m = calculate_metrics(included_ids={"a"}, body_bytes=body, bundle_bytes=140,
                          all_bundle_bytes=240,
                          human_labels={"required_rule_ids": ["a"], "irrelevant_rule_ids": ["b"]})
    assert m["required_retention"] == 1.0
    assert m["irrelevant_body_ratio"] == 0.0
    assert m["human_labels_status"] == "provided"


# --------------------------------------------------------------------- R5: metric denominators

def test_irrelevant_ratio_denominator_is_the_shipped_body():
    metrics = calculate_metrics({"kept"}, {"kept": 10, "dropped": 90}, 100, 200,
                               {"required_rule_ids": [], "irrelevant_rule_ids": ["kept"]})
    assert metrics["irrelevant_body_ratio"] == 1.0


def test_irrelevant_ratio_of_empty_bundle_is_none():
    m = calculate_metrics(set(), {"a": 5}, 0, 100,
                          {"required_rule_ids": ["a"], "irrelevant_rule_ids": []})
    assert m["irrelevant_body_ratio"] is None
    assert m["required_retention"] == 0.0


def test_reduction_vs_all_is_recorded():
    m = calculate_metrics({"a"}, {"a": 10}, 60, 200, None)
    assert m["reduction_vs_all"] == 0.7
    assert calculate_metrics({"a"}, {"a": 10}, 60, 0, None)["reduction_vs_all"] is None


def test_diagnostic_match_counts_tp_fp_fn():
    actual = [{"code": "REFERENCE_MISSING", "source_refs": [{"path": "AGENTS.md"}]},
              {"code": "SCOPE_UNDECIDED", "source_refs": [{"path": "a\\b.md"}]}]
    m = diagnostic_match_metrics(
        [{"code": "REFERENCE_MISSING", "source_refs": [{"path": "AGENTS.md"}]},
         {"code": "STRUCTURED_CONFLICT", "source_refs": []}], actual)
    assert (m["true_positives"], m["false_positives"], m["false_negatives"]) == (1, 1, 1)
    assert m["precision"] == 0.5 and m["recall"] == 0.5
    assert diagnostic_match_metrics(None, actual)["status"] == "not_collected"
    empty = diagnostic_match_metrics([], [])
    assert empty["precision"] is None and empty["recall"] is None


# --------------------------------------------------------------------- R5: percentile ranks

def test_p50_is_mean_of_ranks_15_and_16_and_p95_is_rank_29():
    assert statistics.median(range(1, 31)) == 15.5
    samples = [float(i) for i in range(1, 31)]
    assert er.p50(samples) == 15.5
    assert er.p95(samples) == 29.0
    assert er.p50(samples[::-1]) == 15.5
    assert er.p95(samples[::-1]) == 29.0
    with pytest.raises(er.EvaluationError):
        er.p50(samples[:-1])


# --------------------------------------------------------------------- R5: real assertions

def _ok_case(case_id="e01", **over):
    case = {
        "id": case_id,
        "files": {"AGENTS.md": "# Rules\nAlways run tests.\n"},
        "config": None,
        "task": "fix",
        "changed_files": ["app.py"],
        "budget": 4096,
        "synthetic_expected": {"exit_code": 0, "status": "ok"},
    }
    case.update(over)
    return case


def _write_cases(tmp_path, cases):
    path = tmp_path / "cases.json"
    path.write_text(json.dumps({"schema_version": 2, "cases": cases}), encoding="utf-8")
    return path


def test_a_wrong_expectation_produces_a_named_failure(tmp_path):
    case = _ok_case(synthetic_expected={"exit_code": 2, "status": "ok"})
    record, failures, problems = er.run_case(case, tmp_path / "cases", None)
    assert record["exit_code"] == 0 and problems == []
    assert failures == [{"case": "e01", "field": "exit_code", "expected": 2, "actual": 0}]


def test_a_wrong_bundle_expectation_is_named_too(tmp_path):
    case = _ok_case(synthetic_expected={"exit_code": 0, "status": "ok",
                                        "bundle_contains": ["Never written."],
                                        "codes_present": ["REFERENCE_MISSING"]})
    _, failures, _ = er.run_case(case, tmp_path / "cases", None)
    assert sorted(f["field"] for f in failures) == ["bundle_contains", "codes_present"]


def test_main_publishes_and_exits_1_when_an_expectation_is_wrong(tmp_path):
    cases = [_ok_case(), _ok_case(case_id="e02",
                                 synthetic_expected={"exit_code": 2, "status": "ok"})]
    rc = er.main(["--cases", str(_write_cases(tmp_path, cases)),
                  "--output", str(tmp_path / "out")])
    assert rc == 1
    assertions = json.loads((tmp_path / "out" / "assertions.json").read_text(encoding="utf-8"))
    assert assertions["passed"] is False
    assert [f["case"] for f in assertions["failures"]] == ["e02"]
    metrics = json.loads((tmp_path / "out" / "metrics.json").read_text(encoding="utf-8"))
    assert metrics["case_count"] == 2


def test_main_exits_0_when_every_expectation_holds(tmp_path):
    rc = er.main(["--cases", str(_write_cases(tmp_path, [_ok_case()])),
                  "--output", str(tmp_path / "out")])
    assert rc == 0
    payload = json.loads((tmp_path / "out" / "assertions.json").read_text(encoding="utf-8"))
    assert payload["passed"] is True


def test_existing_output_directory_is_refused_without_touching_it(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    (out / "keep.txt").write_text("previous run", encoding="utf-8")
    rc = er.main(["--cases", str(_write_cases(tmp_path, [_ok_case()])), "--output", str(out)])
    assert rc == 2
    assert list(out.iterdir()) == [out / "keep.txt"]
    assert not (tmp_path / ".out.staging").exists()


def test_synthetic_labels_switch_human_metrics_on(tmp_path):
    case = _ok_case()
    root = er._materialize(case, tmp_path / "cases")
    rule_id = read_rules(root).rules[0].id
    labels = {"e01": {"required_rule_ids": [rule_id], "irrelevant_rule_ids": [],
                      "expected_diagnostics": [{"code": "NO_SUCH_CODE",
                                                "source_refs": [{"path": "AGENTS.md"}]}]}}
    record, failures, problems = er.run_case(case, tmp_path / "cases", labels)
    cf = record["methods"]["contextforge"]
    assert cf["human_labels_status"] == "provided"
    assert cf["required_retention"] == 1.0
    assert cf["irrelevant_body_ratio"] == 0.0
    diag = cf["diagnostics"]
    assert (diag["true_positives"], diag["false_positives"], diag["false_negatives"]) == (0, 0, 1)
    assert diag["precision"] is None and diag["recall"] == 0.0
    assert record["methods"]["baseline_all"]["diagnostics"]["status"] == "not_applicable"
    assert record["methods"]["baseline_all"]["human_labels_status"] == "not_applicable"
    assert problems == [] and failures == []


def test_labels_naming_an_unknown_rule_id_abort_the_run(tmp_path):
    labels_path = tmp_path / "labels.json"
    labels_path.write_text(json.dumps({"e01": {"required_rule_ids": ["does-not-exist"],
                                               "irrelevant_rule_ids": []}}), encoding="utf-8")
    rc = er.main(["--cases", str(_write_cases(tmp_path, [_ok_case()])), "--output",
                  str(tmp_path / "out"), "--labels", str(labels_path)])
    assert rc == 2
    assert not (tmp_path / "out").exists()


def test_labels_for_an_unknown_case_abort_the_run(tmp_path):
    labels_path = tmp_path / "labels.json"
    labels_path.write_text(json.dumps({"nope": {"required_rule_ids": []}}), encoding="utf-8")
    rc = er.main(["--cases", str(_write_cases(tmp_path, [_ok_case()])), "--output",
                  str(tmp_path / "out"), "--labels", str(labels_path)])
    assert rc == 2


def test_fatal_case_is_recorded_as_exit_2_not_a_silent_zero(tmp_path):
    case = _ok_case(case_id="e02", config="schema_version = 1\nnope = 1\n",
                    synthetic_expected={"exit_code": 2})
    record, failures, problems = er.run_case(case, tmp_path / "cases", None)
    assert record["exit_code"] == 2 and record["methods"] is None
    assert failures == [] and problems == []


# --------------------------------------------------------------------- R5: CLI performance harness

class _FakeProc:
    returncode = 0
    stderr = ""


def _fake_cli(calls):
    real_run = subprocess.run

    def fake_run(cmd, **kwargs):
        if "--out-dir" not in cmd:  # platform/stdlib internals: let the real thing answer
            return real_run(cmd, **kwargs)
        calls.append((cmd, kwargs))
        out = Path(cmd[cmd.index("--out-dir") + 1])
        assert not out.exists(), "each measured run must write to a new output directory"
        out.mkdir(parents=True)
        (out / "bundle.md").write_bytes(b"# bundle\nsame bytes\n")
        (out / "report.json").write_bytes(json.dumps(
            {"status": "ok", "budget": {"limit": 4096, "bundle_bytes": 20,
                                        "overflow_bytes": 0, "within_budget": True},
             "rules": [{"source": {"path": "AGENTS.md"}, "included": True,
                        "state": "included_required"}],
             "diagnostics": []}, sort_keys=True).encode("utf-8"))
        return _FakeProc()

    return fake_run


def test_performance_harness_runs_35_cli_processes_into_fresh_dirs(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(er.subprocess, "run", _fake_cli(calls))
    report = er.measure_performance(_ok_case(case_id="perf"), tmp_path / "work")
    assert len(calls) == er.WARMUP + er.MEASURE == 35
    assert all(kw["shell"] is False for _, kw in calls)
    assert len({cmd[cmd.index("--out-dir") + 1] for cmd, _ in calls}) == 35
    assert len(report["durations_seconds"]) == er.MEASURE
    assert report["warmup_runs"] == 5 and report["measured_runs"] == 30
    assert report["determinism"]["runs_compared"] == 35
    assert report["determinism"]["identical"] is True
    assert report["assertion_failures"] == []
    assert report["environment"]["python"] == platform.python_version()


def test_performance_harness_fails_loudly_when_the_cli_errors(tmp_path, monkeypatch):
    class Boom(_FakeProc):
        returncode = 2
        stderr = "CONFIG_INVALID: boom"

    monkeypatch.setattr(er.subprocess, "run", lambda cmd, **kw: Boom())
    with pytest.raises(er.EvaluationError):
        er.measure_performance(_ok_case(case_id="perf"), tmp_path / "work")


def test_generated_performance_corpus_is_deterministic_and_bounded():
    spec = json.loads((er.REPO_ROOT / "evaluation" / "performance_case.json")
                      .read_text(encoding="utf-8"))["cases"][0]["generated"]
    first = er._generated_files(spec)
    assert first == er._generated_files(spec)
    assert len(first) == spec["files"]
    total = sum(len(t.encode("utf-8")) for t in first.values())
    assert 100_000 < total <= 1_048_576


def test_generated_performance_corpus_is_actually_discovered(tmp_path):
    # A corpus the product never reads would measure nothing; this pins the file layout.
    case = json.loads((er.REPO_ROOT / "evaluation" / "performance_case.json")
                      .read_text(encoding="utf-8"))["cases"][0]
    root = er._materialize(case, tmp_path)
    read = read_rules(root)
    assert len(read.rules) > 100
    assert all(r.source.path.startswith(".github/instructions/") or r.source.path == "AGENTS.md"
               for r in read.rules)
    assert not [d for d in read.diagnostics if d.severity.value == "warning"]
    result = compile_repository(root, er._task_of(case))
    assert result.exit_code == 0
    included = {r["source"]["path"] for r in json.loads(result.report)["rules"] if r["included"]}
    assert ".github/instructions/mod07.instructions.md" in included
    assert ".github/instructions/mod49.instructions.md" not in included


def test_materialize_writes_exact_bytes_not_platform_newlines(tmp_path):
    case = _ok_case(files={"AGENTS.md": "# R\r\nBody\n"})
    root = er._materialize(case, tmp_path)
    assert (root / "AGENTS.md").read_bytes() == b"# R\r\nBody\n"


def test_shipped_cases_are_all_actually_asserted_and_pass():
    payload = json.loads((er.REPO_ROOT / "evaluation" / "cases.json").read_text(encoding="utf-8"))
    cases = payload["cases"]
    assert len(cases) >= 12
    base = Path(tempfile.mkdtemp(prefix="cf-cases-"))
    try:
        for case in cases:
            exp = case.get("synthetic_expected") or {}
            assert "exit_code" in exp, f"{case['id']} asserts nothing about the exit code"
            # a note alone is documentation, not a check
            assert set(exp) - {"note"}, f"{case['id']} carries only a note, no assertion"
            record, failures, problems = er.run_case(case, base, None)
            assert problems == []
            assert failures == [], f"{case['id']}: {failures}"
            if record["status"] == "fatal":
                assert record["exit_code"] == 2
                continue
            m = record["methods"]["contextforge"]
            assert m["human_labels_status"] == "not_collected"
            assert m["required_retention"] is None
            assert m["size_ratio_vs_all"] is not None
            assert record["budget"]["bundle_bytes"] == m["bundle_bytes"]
    finally:
        shutil.rmtree(base, ignore_errors=True)

