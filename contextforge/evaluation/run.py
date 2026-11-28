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
import re
import shutil
import statistics
import string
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


# Inputs are data, not filesystem authority. These generous harness bounds are
# separate from the compiler's documented production limits.
MAX_CASE_BYTES = 16 * 1024 * 1024
_EXPECTATION_FIELDS = {
    "exit_code", "status", "included_sources", "excluded_sources", "codes_present",
    "codes_absent", "states_present", "bundle_contains", "bundle_absent",
    "over_budget", "within_budget", "note",
}


def _safe_relative(value, label):
    if (not isinstance(value, str) or not value or value.startswith("/")
            or "\\" in value or ":" in value
            or any(ord(char) < 32 for char in value)
            or any(part in ("", ".", "..") for part in value.split("/"))):
        raise EvaluationError(f"{label} must be a nonempty relative POSIX path without traversal")
    return value


def _string_list(value, label):
    if (not isinstance(value, list)
            or any(not isinstance(item, str) or not item for item in value)):
        raise EvaluationError(f"{label} must be an array of nonempty strings")


def _validate_case(case):
    if not isinstance(case, dict):
        raise EvaluationError("each case must be an object")
    case_id = case.get("id")
    if not isinstance(case_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,119}", case_id):
        raise EvaluationError("case id must contain only ASCII letters, digits, '_' or '-'")
    if not isinstance(case.get("task"), str) or case["task"] not in {task.value for task in TaskType}:
        raise EvaluationError(f"{case_id}: invalid task")
    if type(case.get("budget")) is not int or case["budget"] < 0:
        raise EvaluationError(f"{case_id}: budget must be a nonnegative integer")
    _string_list(case.get("changed_files"), f"{case_id}.changed_files")
    for path in case["changed_files"]:
        _safe_relative(path, "changed file")
    if not isinstance(case.get("files"), dict):
        raise EvaluationError(f"{case_id}: files must map relative paths to text")
    if case.get("config") is not None and not isinstance(case["config"], str):
        raise EvaluationError(f"{case_id}: config must be text or null")
    if "total_instruction_bytes" in case and (type(case["total_instruction_bytes"]) is not int
            or not 1 <= case["total_instruction_bytes"] <= MAX_CASE_BYTES):
        raise EvaluationError(f"{case_id}: total_instruction_bytes must be bounded and positive")
    if "performance_contract" in case:
        contract = case["performance_contract"]
        if (not isinstance(contract, dict)
                or set(contract) != {"instruction_files", "total_instruction_bytes", "p95_ms"}
                or any(type(value) is not int or value <= 0 for value in contract.values())):
            raise EvaluationError(f"{case_id}: malformed performance contract")
    expected = case.get("synthetic_expected", {})
    if not isinstance(expected, dict) or set(expected) - _EXPECTATION_FIELDS:
        raise EvaluationError(f"{case_id}: unknown or malformed synthetic expectation")
    for field, value in expected.items():
        if field == "exit_code" and (type(value) is not int or value not in (0, 1, 2)):
            raise EvaluationError(f"{case_id}: invalid expected exit code")
        elif field == "status" and value not in ("ok", "needs_review", "overflow"):
            raise EvaluationError(f"{case_id}: invalid expected report status")
        elif field in ("over_budget", "within_budget") and type(value) is not bool:
            raise EvaluationError(f"{case_id}: {field} must be boolean")
        elif field == "note" and not isinstance(value, str):
            raise EvaluationError(f"{case_id}: note must be text")
        elif field not in ("exit_code", "status", "over_budget", "within_budget", "note"):
            _string_list(value, f"{case_id}.{field}")


def _load_json(path, label):
    try:
        source = Path(path)
        if not source.is_file():
            raise EvaluationError(f"{label} must be a regular file")
        with source.open("rb") as stream:
            raw = stream.read(32 * 1024 * 1024 + 1)
        if len(raw) > 32 * 1024 * 1024:
            raise EvaluationError(f"{label} exceeds the 32 MiB JSON input limit")
        return json.loads(raw.decode("utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        raise EvaluationError(f"cannot read {label}: {type(exc).__name__}") from exc


def _load_cases(payload):
    if not isinstance(payload, dict) or not isinstance(payload.get("cases"), list) or not payload["cases"]:
        raise EvaluationError("cases file must contain a nonempty cases array")
    if len(payload["cases"]) > 1000:
        raise EvaluationError("at most 1000 evaluation cases are supported")
    seen = set()
    for case in payload["cases"]:
        _validate_case(case)
        if case["id"] in seen:
            raise EvaluationError(f"duplicate case id: {case['id']}")
        seen.add(case["id"])
    return payload["cases"]


def _validate_label_document(labels, case_ids):
    if not isinstance(labels, dict) or set(labels) - case_ids:
        raise EvaluationError("labels must map known case ids to label objects")
    fields = {"case_id", "required_rule_ids", "irrelevant_rule_ids", "expected_diagnostics",
              "annotator", "second_annotator"}
    for case_id, entry in labels.items():
        if not isinstance(entry, dict) or set(entry) - fields:
            raise EvaluationError(f"{case_id}: malformed label object")
        if entry.get("case_id", case_id) != case_id:
            raise EvaluationError(f"{case_id}: label case_id differs from its key")
        for field in ("required_rule_ids", "irrelevant_rule_ids"):
            _string_list(entry.get(field), f"{case_id}.{field}")
            if len(entry[field]) != len(set(entry[field])):
                raise EvaluationError(f"{case_id}: duplicate labelled rule id")
        if set(entry["required_rule_ids"]) & set(entry["irrelevant_rule_ids"]):
            raise EvaluationError(f"{case_id}: a rule cannot be required and irrelevant")
        for field in ("annotator", "second_annotator"):
            if field in entry and (not isinstance(entry[field], str) or not entry[field].strip()):
                raise EvaluationError(f"{case_id}: {field} must be nonempty text")
        diagnostics = entry.get("expected_diagnostics", [])
        if not isinstance(diagnostics, list):
            raise EvaluationError(f"{case_id}: expected_diagnostics must be an array")
        for diagnostic in diagnostics:
            if (not isinstance(diagnostic, dict) or set(diagnostic) - {"code", "source_refs"}
                    or not isinstance(diagnostic.get("code"), str) or not diagnostic["code"]):
                raise EvaluationError(f"{case_id}: malformed diagnostic label")
            refs = diagnostic.get("source_refs", [])
            if not isinstance(refs, list):
                raise EvaluationError(f"{case_id}: diagnostic source_refs must be an array")
            for ref in refs:
                if not isinstance(ref, dict) or set(ref) != {"path"}:
                    raise EvaluationError(f"{case_id}: diagnostic source reference needs only path")
                _safe_relative(ref["path"], "diagnostic source path")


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
        for field in sorted(set(expected) - {"exit_code", "note"}):
            fail(field, expected[field], "no-report")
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
    if not isinstance(spec, dict):
        raise EvaluationError("generated corpus specification must be an object")
    per_rule = spec.get("bytes_per_rule", 512)
    rules_per_file = spec.get("rules_per_file", 4)
    file_count = spec.get("files")
    for name, value, maximum in (("files", file_count, 1000), ("rules_per_file", rules_per_file, 100),
                                  ("bytes_per_rule", per_rule, 1024 * 1024)):
        if type(value) is not int or not 1 <= value <= maximum:
            raise EvaluationError(f"generated {name} must be an integer in [1, {maximum}]")
    if file_count * rules_per_file * per_rule > MAX_CASE_BYTES:
        raise EvaluationError("generated corpus exceeds the 16 MiB input limit")
    if not isinstance(spec.get("path_template"), str):
        raise EvaluationError("generated path_template must be text")
    if spec.get("frontmatter_template") is not None and not isinstance(spec["frontmatter_template"], str):
        raise EvaluationError("generated frontmatter_template must be text")
    def format_index(template, index):
        if len(template) > 4096:
            raise EvaluationError("generated template is too large")
        for _, field, specifier, conversion in string.Formatter().parse(template):
            if field is not None and (field != "index" or conversion is not None
                    or not re.fullmatch(r"(?:0?[1-9]d)?", specifier)):
                raise EvaluationError("templates allow only {index} or small integer padding")
        return template.format(index=index)

    filler = "Rule body filler. "
    body = (filler * ((per_rule + len(filler) - 1) // len(filler)))[:per_rule]
    files = {}
    fm = spec.get("frontmatter_template")
    for i in range(file_count):
        blocks = [f"## Heading {h}\n{body}\n" for h in range(rules_per_file)]
        text = f"# File {i} instructions\n" + "\n".join(blocks)
        try:
            if fm:
                text = format_index(fm, i) + text
            path = _safe_relative(format_index(spec["path_template"], i), "generated file")
        except (KeyError, ValueError, IndexError, AttributeError) as exc:
            raise EvaluationError("invalid generated format template") from exc
        if path in files:
            raise EvaluationError("generated path_template creates duplicate paths")
        files[path] = text
    return files


def _materialize(case: dict, base: Path) -> Path:
    _validate_case(case)
    root = base / case["id"]
    files = dict(case["files"])
    if case.get("generated") is not None:
        generated = _generated_files(case["generated"])
        if set(generated) & set(files):
            raise EvaluationError("generated files overlap explicitly provided files")
        files.update(generated)
    if case.get("config") is not None:
        if ".contextforge.toml" in files:
            raise EvaluationError("config and files both provide .contextforge.toml")
        files[".contextforge.toml"] = case["config"]
    encoded = {}
    for rel, text in files.items():
        _safe_relative(rel, "fixture file")
        if not isinstance(text, str):
            raise EvaluationError("fixture file content must be text")
        try:
            encoded[rel] = text.encode("utf-8")
        except UnicodeError as exc:
            raise EvaluationError("fixture file content must be valid UTF-8") from exc
    if sum(map(len, encoded.values())) > MAX_CASE_BYTES:
        raise EvaluationError("case fixture exceeds the 16 MiB input limit")
    if "total_instruction_bytes" in case:
        instruction_paths = sorted(path for path in encoded
            if path.rsplit("/", 1)[-1] == "AGENTS.md"
            or (path.startswith(".github/instructions/") and path.endswith(".instructions.md")))
        total = sum(len(encoded[path]) for path in instruction_paths)
        target = case["total_instruction_bytes"]
        if not instruction_paths or target < total:
            raise EvaluationError("instruction padding target is smaller than the generated corpus")
        padding, remainder = divmod(target - total, len(instruction_paths))
        for index, path in enumerate(instruction_paths):
            encoded[path] += b"x" * (padding + (index < remainder))
        if sum(map(len, encoded.values())) > MAX_CASE_BYTES:
            raise EvaluationError("padded fixture exceeds the 16 MiB input limit")
    root.mkdir(parents=True, exist_ok=True)
    if root.is_symlink() or root.resolve().parent != base.resolve():
        raise EvaluationError("case root must be an owned non-symlink directory")
    for rel, content in encoded.items():
        target = root / rel
        current = root
        for part in Path(rel).parts:
            current /= part
            if current.is_symlink():
                raise EvaluationError("fixture destination cannot contain a symbolic link")
        target.parent.mkdir(parents=True, exist_ok=True)
        # Repeat materialisation may reuse identical data, but never overwrites a
        # caller's different file. Exclusive creation also prevents clobber races.
        try:
            with target.open("xb") as stream:
                stream.write(content)
        except FileExistsError:
            if target.is_symlink() or not target.is_file() or target.read_bytes() != content:
                raise EvaluationError("refusing to overwrite existing fixture content")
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
    if labels is not None:
        _validate_label_document(labels, set(labels))
    root = _materialize(case, base)
    task = _task_of(case)
    label_entry = (labels or {}).get(case["id"])

    try:
        result = compile_repository(root, task)
        exit_code, report_obj, bundle = result.exit_code, json.loads(result.report), result.bundle
    except ContextForgeError as exc:
        record = {"id": case["id"], "exit_code": 2, "fatal": exc.code,
                  "status": "fatal", "methods": None}
        failures = check_expectations(case, 2, None, b"")
        if (case.get("synthetic_expected") or {}).get("exit_code") is None:
            failures.append({"case": case["id"], "field": "fatal_not_expected",
                             "expected": "explicit expected exit code 2", "actual": exc.code})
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
            row["annotation_review_status"] = "not_collected" if label_entry is None else "unverified_supplied_labels"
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
    corpus_read = read_rules(case_root)
    corpus = {
        "instruction_files": len(corpus_read.files),
        "total_instruction_bytes": sum(file.size_bytes for file in corpus_read.files),
        "parsed_rule_count": len(corpus_read.rules),
    }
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
        try:
            proc = subprocess.run(cmd, shell=False, capture_output=True, text=True, check=False, timeout=30)
        except subprocess.TimeoutExpired as exc:
            raise EvaluationError("performance CLI exceeded the 30-second per-run timeout") from exc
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
    contract = case.get("performance_contract")
    contract_failures = []
    if contract:
        for field in ("instruction_files", "total_instruction_bytes"):
            if corpus[field] != contract[field]:
                contract_failures.append({"case": case["id"], "field": field,
                                          "expected": contract[field], "actual": corpus[field]})
        if p95_ms > contract["p95_ms"]:
            contract_failures.append({"case": case["id"], "field": "p95_ms_upper_bound",
                                      "expected": contract["p95_ms"], "actual": round(p95_ms, 3)})
        failures.extend(contract_failures)
    if len(set(bundle_hashes)) != 1 or len(set(report_hashes)) != 1:
        failures.append({"case": case["id"], "field": "deterministic_artifacts",
                         "expected": True, "actual": False})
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
        "corpus": corpus,
        "performance_contract": contract,
        "performance_contract_passed": None if contract is None else not contract_failures,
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
        "artifact": None,
        "artifact_lifecycle": "Temporary CLI output was compared by SHA-256 and removed; hashes remain as evidence.",
        "durations_seconds": [round(d, 6) for d in measured],
        "assertion_failures": failures + bundle_failures,
    }


# ----------------------------------------------------------------------------- publish

def _write(dir_: Path, name: str, payload) -> None:
    text = json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    (dir_ / name).write_text(text, encoding="utf-8")


def publish(staging: Path, out: Path) -> None:
    if os.path.lexists(out):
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
    if os.path.lexists(out):
        print(f"evaluation aborted: output directory already exists: {out}", file=sys.stderr)
        return 2
    scratch = staging = None
    exit_code = 0
    try:
        cases = _load_cases(_load_json(args.cases, "cases file"))
        labels = _load_json(args.labels, "labels file") if args.labels else None
        if labels is not None:
            _validate_label_document(labels, {case["id"] for case in cases})
        perf_case = None
        if args.performance:
            perf_payload = _load_json(args.performance, "performance file")
            perf_cases = _load_cases(perf_payload if isinstance(perf_payload, dict) and "cases" in perf_payload
                                     else {"cases": [perf_payload]})
            if len(perf_cases) != 1:
                raise EvaluationError("the performance file must hold exactly one case")
            perf_case = perf_cases[0]
        # macOS may return /var/folders through the /var -> /private/var
        # system alias. Canonicalize only our newly allocated scratch directory;
        # do not weaken the compiler's rejection of user-supplied output aliases.
        scratch = Path(tempfile.mkdtemp(prefix="cf-eval-")).resolve()
        # Allocate a uniquely owned sibling directory. Never delete a predictable
        # staging path that could belong to another process or to the user.
        out.parent.mkdir(parents=True, exist_ok=True)
        staging = Path(tempfile.mkdtemp(prefix=f".{out.name}.staging-", dir=out.parent))
        records, all_failures, all_problems = [], [], []
        for case in cases:
            record, failures, problems = run_case(case, scratch / "cases", labels)
            records.append(record)
            all_failures += failures
            all_problems += problems
        perf = None
        if perf_case is not None:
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
    except (EvaluationError, OSError) as exc:
        print(f"evaluation aborted: {exc}", file=sys.stderr)
        return 2
    finally:
        if scratch is not None:
            shutil.rmtree(scratch, ignore_errors=True)
        if staging is not None and staging.exists():  # only this invocation's owned scratch
            shutil.rmtree(staging, ignore_errors=True)

    print(f"evaluated {len(cases)} cases -> {out / 'metrics.json'}")
    if labels is None:
        print("human ground-truth metrics remain null: no labels collected (status not_collected)")
    if exit_code == 1:
        print(f"ASSERTION FAILURES: see {out / 'assertions.json'}", file=sys.stderr)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
