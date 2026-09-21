"""Offline evaluation harness: real assertions over synthetic cases plus CLI-level performance (R5).

Usage:
    python -m evaluation.run --cases evaluation/cases.json \
        --performance evaluation/performance_case.json \
        --output .contextforge-output/eval-<new-dir> [--labels labels.json]

Design rules that this module exists to enforce:

* ``synthetic_expected`` in each case is *asserted*, not echoed. A wrong expectation makes the
  process exit non-zero and the mismatch is written to ``assertions.json`` for inspection.
* Metric values that need human ground truth stay ``null`` with status ``not_collected`` unless a
  labels file is supplied with ``--labels``. Supplying synthetic labels for tests is allowed; the
  product never fabricates them.
* Timings come from real ``subprocess`` CLI runs (startup, read, compile, paired write, exit) and
  live only in ``performance.json``/``perf_durations.json``; ``metrics.json`` stays deterministic.
* Output is built fully in a scratch directory and published with one rename. An existing output
  directory is refused. A completed-but-failing run publishes; an unexpected crash publishes
  nothing, so a half-written result directory cannot appear.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from contextforge import __version__ as CF_VERSION
from contextforge.config import bind_config, load_config
from contextforge.errors import ContextForgeError
from contextforge.models import TaskSpec, TaskType
from contextforge.readers import read_rules
from contextforge.render import render_bundle
from contextforge.scope import resolve_scope
from contextforge.service import compile_repository

from .baselines import calculate_metrics, diagnostic_match_metrics, select_baseline

WARMUP = 5
MEASURE = 30
REPO_ROOT = Path(__file__).resolve().parents[1]


class EvaluationError(Exception):
    """Fatal problem: bad inputs or an unwritable/already-existing output location."""


# ----------------------------------------------------------------------------- expectations

def _norm(path: str) -> str:
    return str(path).replace("\\", "/")


def check_expectations(case: dict, exit_code: int, report: dict | None, bundle: bytes) -> list:
    """Assert every program-checkable expectation. Returns failure rows ([] == all passed)."""
    expected = case.get("synthetic_expected") or {}
    failures = []

    def fail(field, want, got):
        failures.append({"case": case["id"], "field": field, "expected": want, "actual": got})

    if "exit_code" in expected and exit_code != expected["exit_code"]:
        fail("exit_code", expected["exit_code"], exit_code)
    if report is None:
        if expected.get("status") is not None:
            fail("status", expected["status"], "no-report")
        return failures

    codes = sorted({d["code"] for d in report["diagnostics"]})
    included_paths = sorted({_norm(r["source"]["path"]) for r in report["rules"] if r["included"]})
    states = sorted({r["state"] for r in report["rules"]})
    bundle_text = bundle.decode("utf-8")

    if "status" in expected and report["status"] != expected["status"]:
        fail("status", expected["status"], report["status"])

    def subset(field, want_list, got_list):
        missing = sorted(set(want_list) - set(got_list))
        if field in expected and missing:
            failures.append({"case": case["id"], "field": field,
                             "expected": sorted(want_list), "actual": sorted(got_list),
                             "missing": missing})

    def disjoint(field, want_list, got_list):
        clash = sorted(set(want_list) & set(got_list))
        if field in expected and clash:
            failures.append({"case": case["id"], "field": field,
                             "expected": sorted(want_list), "actual": sorted(got_list),
                             "unexpected": clash})

    def strings(field, want_list, haystack, want_present):
        hits = [s for s in want_list if (s in haystack) != want_present]
        if field in expected and hits:
            failures.append({"case": case["id"], "field": field,
                             "expected": want_list, "actual": hits,
                             "missing": hits if want_present else hits})

    subset("included_sources", [_norm(p) for p in expected.get("included_sources", [])],
           included_paths)
    disjoint("excluded_sources", [_norm(p) for p in expected.get("excluded_sources", [])],
             included_paths)
    subset("codes_present", expected.get("codes_present", []), codes)
    disjoint("codes_absent", expected.get("codes_absent", []), codes)
    subset("states_present", expected.get("states_present", []), states)
    strings("bundle_contains", expected.get("bundle_contains", []), bundle_text, True)
    strings("bundle_absent", expected.get("bundle_absent", []), bundle_text, False)

    for field, got in (("over_budget", report["budget"]["overflow_bytes"] > 0),
                       ("within_budget", report["budget"]["within_budget"])):
        if field in expected and got != expected[field]:
            fail(field, expected[field], got)
    return failures


# ----------------------------------------------------------------------------- per-case metrics

def _generated_files(spec: dict) -> dict:
    """Deterministic synthetic corpus so the performance case is reproducible from JSON alone."""
    per_rule = int(spec.get("bytes_per_rule", 512))
    rules_per_file = int(spec.get("rules_per_file", 4))
    filler = "Rule body filler. "
    body = (filler * max(1, per_rule // len(filler)))[:per_rule]
    files = {}
    fm = spec.get("frontmatter_template")
    for i in range(int(spec["files"])):
        blocks = [f"## Heading {h}\n{body}\n" for h in range(rules_per_file)]
        text = f"# File {i} instructions\n" + "\n".join(blocks)
        if fm:
            text = fm.format(index=i) + text
        files[spec["path_template"].format(index=i)] = text
    return files


def _materialize(case: dict, base: Path) -> Path:
    root = base / case["id"]
    root.mkdir(parents=True, exist_ok=True)
    files = dict(case["files"])
    if case.get("generated"):
        files.update(_generated_files(case["generated"]))
    for rel, text in files.items():
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        # Bytes, not text mode: on Windows text mode would rewrite LF as CRLF per platform.
        target.write_bytes(text.encode("utf-8"))
    if case.get("config") is not None:
        (root / ".contextforge.toml").write_bytes(case["config"].encode("utf-8"))
    return root


def _task_of(case: dict) -> TaskSpec:
    return TaskSpec(task_type=TaskType(case["task"]),
                    changed_files=tuple(case["changed_files"]), budget=case["budget"])


def _validate_labels(case_id: str, labels: dict | None, rule_ids: set[str]) -> list[str]:
    """Labels must refer to this snapshot's rule ids; otherwise they are meaningless."""
    problems = []
    if not labels:
        return problems
    unknown = sorted({rid for field in ("required_rule_ids", "irrelevant_rule_ids")
                      for rid in labels.get(field, [])} - rule_ids)
    if unknown:
        problems.append(f"{case_id}: labels reference unknown rule ids {unknown}")
    return problems


def run_case(case: dict, base: Path, labels: dict | None) -> tuple[dict, list, list]:
    root = _materialize(case, base)
    task = _task_of(case)
    label_entry = (labels or {}).get(case["id"])

    try:
        result = compile_repository(root, task)
        exit_code, report_obj, bundle = result.exit_code, json.loads(result.report), result.bundle
    except ContextForgeError as exc:
        record = {"id": case["id"], "exit_code": 2, "fatal": exc.code,
                  "status": "fatal", "methods": None}
        expected_exit = (case.get("synthetic_expected") or {}).get("exit_code")
        failures = ([] if expected_exit == 2 else
                    [{"case": case["id"], "field": "fatal_not_expected",
                      "expected": expected_exit, "actual": f"2 ({exc.code})"}])
        return record, failures, []

    read = read_rules(root)
    rules = read.rules
    body_bytes = {r.id: len(r.text.encode("utf-8")) for r in rules}
    all_bundle_bytes = len(render_bundle(rules))
    scoped = resolve_scope(rules, task, bind_config(rules, load_config(root, None)))

    included_ids = {r.id for r in result.selection.included_rules}
    label_for_metrics = None
    if label_entry is not None:
        label_for_metrics = {
            "required_rule_ids": label_entry.get("required_rule_ids", []),
            "irrelevant_rule_ids": label_entry.get("irrelevant_rule_ids", []),
        }
    methods = {
        "contextforge": (result.selection.included_rules, result.bundle,
                         report_obj["budget"]["overflow_bytes"] > 0),
        "baseline_all": (select_baseline("all", read, scoped), None, None),
        "baseline_path": (select_baseline("path", read, scoped), None, None),
    }
    metrics = {}
    for name, (mrules, _bundle, over) in methods.items():
        ids = {r.id for r in mrules}
        row = calculate_metrics(ids, body_bytes, len(render_bundle(mrules)), all_bundle_bytes,
                                label_for_metrics if name == "contextforge" else None)
        row["over_budget"] = (report_obj["budget"]["overflow_bytes"] > 0
                              if name == "contextforge" else None)
        if name != "contextforge":
            row.update({"required_retention": None, "irrelevant_body_ratio": None,
                        "human_labels_status": "not_applicable",
                        "human_labels_reason": "labels describe the ContextForge bundle only",
                        "diagnostics": {"status": "not_applicable"}})
        else:
            row["diagnostics"] = diagnostic_match_metrics(
                None if label_entry is None else label_entry.get("expected_diagnostics"),
                report_obj["diagnostics"])
        metrics[name] = row

    record = {
        "id": case["id"],
        "exit_code": exit_code,
        "status": report_obj["status"],
        "budget": {"limit": report_obj["budget"]["limit"],
                   "bundle_bytes": report_obj["budget"]["bundle_bytes"],
                   "overflow_bytes": report_obj["budget"]["overflow_bytes"]},
        "methods": metrics,
    }
    failures = check_expectations(case, exit_code, report_obj, bundle)
    problems = _validate_labels(case["id"], label_entry, {r.id for r in rules})
    return record, failures, problems


# ----------------------------------------------------------------------------- performance

def p50(durations) -> float:
    ordered = sorted(durations)
    if len(ordered) != MEASURE:
        raise EvaluationError(f"expected {MEASURE} measured samples, got {len(ordered)}")
    return statistics.median(ordered[14:16])


def p95(durations) -> float:
    ordered = sorted(durations)
    if len(ordered) != MEASURE:
        raise EvaluationError(f"expected {MEASURE} measured samples, got {len(ordered)}")
    return ordered[28]


def _dependency_versions() -> dict:
    out = {"python": platform.python_version(), "contextforge": CF_VERSION}
    for mod in ("yaml", "markdown_it"):
        try:
            m = __import__(mod)
            out[mod] = str(getattr(m, "__version__", "unknown"))
        except Exception:  # pragma: no cover - reporting only
            out[mod] = "missing"
    return out


def measure_performance(perf_case: dict, work_root: Path) -> dict:
    """5 warm-up + 30 measured full-CLI runs, each writing into its own new output directory."""
    if isinstance(perf_case, dict) and "cases" in perf_case:
        cases = perf_case["cases"]
        if len(cases) != 1:
            raise EvaluationError("the performance file must hold exactly one case")
        perf_case = cases[0]
    case = dict(perf_case)
    case_dir = work_root / "perf-src"
    _materialize(case, case_dir)
    case_root = case_dir / case["id"]
    runs_dir = work_root / "perf-runs"
    runs_dir.mkdir(parents=True, exist_ok=True)

    durations, bundle_hashes, report_hashes = [], [], []
    observed_exit = None
    for i in range(WARMUP + MEASURE):
        out = runs_dir / f"run-{i:02d}"
        if out.exists():
            raise EvaluationError(f"performance run refused: {out} already exists")
        cmd = [sys.executable, "-m", "contextforge", "build", "--repo", str(case_root),
               "--task", case["task"], "--budget", str(case["budget"]), "--out-dir", str(out)]
        cmd += sum([["--changed", f] for f in (case.get("changed_files") or [])], [])
        start = time.perf_counter()
        proc = subprocess.run(cmd, shell=False, capture_output=True, text=True, check=False)
        elapsed = time.perf_counter() - start
        if proc.returncode != 0:
            raise EvaluationError(f"performance CLI failed: rc={proc.returncode} {proc.stderr.strip()[:400]}")
        observed_exit = proc.returncode
        bundle_hashes.append(hashlib.sha256((out / "bundle.md").read_bytes()).hexdigest())
        report_hashes.append(hashlib.sha256((out / "report.json").read_bytes()).hexdigest())
        if i >= WARMUP:
            durations.append(elapsed)

    measured = durations
    p50_ms = p50(measured) * 1000
    p95_ms = p95(measured) * 1000
    final = runs_dir / f"run-{WARMUP + MEASURE - 1:02d}"
    report = json.loads((final / "report.json").read_text(encoding="utf-8"))
    expected_exit = (case.get("synthetic_expected") or {}).get("exit_code", 0)
    failures = []
    if observed_exit != expected_exit:
        failures.append({"case": case["id"], "field": "exit_code",
                         "expected": expected_exit, "actual": observed_exit})
    bundle_failures = check_expectations(case, observed_exit, report,
                                         (final / "bundle.md").read_bytes())
    return {
        "method": "subprocess CLI (python -m contextforge build), shell=False",
        "warmup_runs": WARMUP,
        "measured_runs": MEASURE,
        "measured_scope": "process start, discovery, compile, paired atomic write, process exit",
        "environment": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "machine": platform.machine(),
            "implementation": platform.python_implementation(),
            "versions": _dependency_versions(),
        },
        "timing_ms": {
            "p50": round(p50_ms, 3),
            "p95": round(p95_ms, 3),
            "min": round(min(measured) * 1000, 3),
            "max": round(max(measured) * 1000, 3),
            "mean": round(statistics.fmean(measured) * 1000, 3),
            "stdev": round(statistics.stdev(measured) * 1000, 3) if len(measured) > 1 else None,
        },
        "determinism": {
            "bundle_sha256_unique": sorted(set(bundle_hashes)),
            "report_sha256_unique": sorted(set(report_hashes)),
            "runs_compared": len(bundle_hashes),
            "identical": len(set(bundle_hashes)) == 1 and len(set(report_hashes)) == 1,
        },
        "artifact": str(final / "bundle.md"),
        "durations_seconds": [round(d, 6) for d in measured],
        "assertion_failures": failures + bundle_failures,
    }


# ----------------------------------------------------------------------------- publish

def _write(dir_: Path, name: str, payload) -> None:
    text = json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    (dir_ / name).write_text(text, encoding="utf-8")


def publish(staging: Path, out: Path) -> None:
    if out.exists():
        raise EvaluationError(f"refusing to overwrite existing output directory: {out}")
    os.replace(staging, out)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="evaluation.run")
    parser.add_argument("--cases", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--performance", default=None)
    parser.add_argument("--labels", default=None)
    args = parser.parse_args(argv)

    out = Path(args.output)
    if out.exists():
        print(f"evaluation aborted: output directory already exists: {out}", file=sys.stderr)
        return 2
    cases_path = Path(args.cases)
    if not cases_path.is_file():
        print(f"evaluation aborted: missing cases file {cases_path}", file=sys.stderr)
        return 2
    cases = json.loads(cases_path.read_text(encoding="utf-8"))["cases"]

    labels = None
    if args.labels:
        labels_path = Path(args.labels)
        if not labels_path.is_file():
            print(f"evaluation aborted: missing labels file {labels_path}", file=sys.stderr)
            return 2
        labels = json.loads(labels_path.read_text(encoding="utf-8"))
        if not isinstance(labels, dict):
            print("evaluation aborted: labels file must map case_id to label objects",
                  file=sys.stderr)
            return 2
        unknown_cases = sorted(set(labels) - {c["id"] for c in cases})
        if unknown_cases:
            print(f"evaluation aborted: labels reference unknown cases {unknown_cases}", file=sys.stderr)
            return 2

    scratch = Path(tempfile.mkdtemp(prefix="cf-eval-"))
    # Stage beside the destination so the publish rename never crosses a volume boundary.
    out.parent.mkdir(parents=True, exist_ok=True)
    staging = out.parent / f".{out.name}.staging"
    if staging.exists():
        shutil.rmtree(staging, ignore_errors=True)
    staging.mkdir()
    exit_code = 0
    try:
        records, all_failures, all_problems = [], [], []
        for case in cases:
            record, failures, problems = run_case(case, scratch / "cases", labels)
            records.append(record)
            all_failures += failures
            all_problems += problems
        perf = None
        if args.performance:
            perf_case = json.loads(Path(args.performance).read_text(encoding="utf-8"))
            perf = measure_performance(perf_case, scratch)
            all_failures += perf["assertion_failures"]
            del perf["assertion_failures"]
        if all_problems:
            # Bad labels are an input defect, not a result: publish nothing.
            raise EvaluationError("; ".join(all_problems))
        _write(staging, "metrics.json", {
            "schema_version": 2,
            "human_labels_status": "provided" if labels else "not_collected",
            "human_labels_source": "supplied via --labels (synthetic unless a real "
                                   "double-annotated file is provided)" if labels else None,
            "case_count": len(records),
            "results": records,
        })
        assertions = {"schema_version": 1, "passed": not all_failures,
                      "failure_count": len(all_failures), "failures": all_failures,
                      "note": "synthetic_expected is asserted here; a non-empty failure list "
                              "means the expectation and the code disagree."}
        _write(staging, "assertions.json", assertions)
        if perf is not None:
            _write(staging, "performance.json", perf)
            _write(staging, "perf_durations.json",
                   {"durations_seconds": perf["durations_seconds"], "warmup_discarded": WARMUP})
        exit_code = 0 if not all_failures else 1
        publish(staging, out)
    except EvaluationError as exc:
        print(f"evaluation aborted: {exc}", file=sys.stderr)
        return 2
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
        if staging.exists():  # an aborted run leaves no partial result directory behind
            shutil.rmtree(staging, ignore_errors=True)

    print(f"evaluated {len(cases)} cases -> {out / 'metrics.json'}")
    if labels is None:
        print("human ground-truth metrics remain null: no labels collected (status not_collected)")
    if exit_code == 1:
        print(f"ASSERTION FAILURES: see {out / 'assertions.json'}", file=sys.stderr)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
