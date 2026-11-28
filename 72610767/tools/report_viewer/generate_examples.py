"""Generate real CLI demo artifacts for tools/report_viewer/index.html (R6).

The viewer page shows what the CLI produced; this script produces those files by actually running
`python -m contextforge build` in a scratch copy of a synthetic repository. Nothing here is mocked:

* every scenario gets its own repository directory and its own output directory, created fresh;
* the recorded exit code is the exit code the CLI really returned;
* existing output roots are refused (this tool never overwrites an earlier demo);
* two negative scenarios assert the CLI's refusal behaviour (invalid config, existing output dir)
  and record that no new bundle/report appeared.

Usage:
    python tools/report_viewer/generate_examples.py --out-dir .contextforge-output/viewer-demo-01
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
PY = Path(sys.executable)


def _files(root: Path, files: dict[str, str]) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    for rel, text in files.items():
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(text.encode("utf-8"))
    return root


# name -> (repo files, cli args, expected exit code, expected report assertions)
SCENARIOS: dict[str, dict] = {
    "01_login_ok": {
        "files": {
            "AGENTS.md": "# Global\nRun the test suite before committing.\n",
            "src/auth/AGENTS.md": "# Auth\n# UI\nOnly touch UI rules when the task is UI work.\n",
            ".contextforge.toml": (
                'schema_version = 1\n[[rules]]\nsource = "src/auth/AGENTS.md"\n'
                'heading_path = ["UI"]\noptional = true\ntask_types = ["feature", "fix"]\n'
                'paths = ["src/ui/**"]\n'),
        },
        "args": ["--task", "fix", "--changed", "src/auth/login.py", "--budget", "4096"],
        "exit_code": 0,
        "status": "ok",
        "codes_absent": ["REFERENCE_MISSING"],
        "states": ["excluded_optional"],
    },
    "02_missing_reference": {
        "files": {"AGENTS.md": "# Rules\nSee the [auth guide](docs/auth-guide.md).\n"},
        "args": ["--task", "fix", "--changed", "src/app.py", "--budget", "4096"],
        "exit_code": 1,
        "status": "needs_review",
        "codes": ["REFERENCE_MISSING"],
    },
    "03_overflow_1byte": {
        "files": {"AGENTS.md": "# Rules\nThis required rule cannot fit into one byte.\n"},
        "args": ["--task", "fix", "--changed", "src/app.py", "--budget", "1"],
        "exit_code": 1,
        "status": "overflow",
        "bundle_contains": ["This required rule cannot fit into one byte."],
    },
    "04_unknown_glob": {
        "files": {".github/instructions/edge.instructions.md":
                  '---\napplyTo: "src/{a,b}/**"\n---\n# Edge\nKeep this rule visible.\n'},
        "args": ["--task", "fix", "--changed", "src/c/app.py", "--budget", "4096"],
        "exit_code": 1,
        "status": "needs_review",
        "codes": ["SCOPE_UNDECIDED"],
        "bundle_contains": ["Keep this rule visible."],
    },
    "05_empty_changed": {
        "files": {"AGENTS.md": "# Rules\nNothing was declared as changed.\n"},
        # An explicitly empty change set is a JSON list file, not an omitted --changed flag:
        # omitting it is a usage error (exit 2), while [] is a reviewable input (exit 1).
        "changed_json": "[]\n",
        "args": ["--task", "fix", "--changed-files", "@CHANGED_JSON@", "--budget", "4096"],
        "exit_code": 1,
        "status": "needs_review",
        "codes": ["EMPTY_CHANGED_FILES"],
    },
    "06_conflict_two_keys": {
        "files": {"AGENTS.md": "# A\nRunner A.\n# B\nRunner B.\n# C\nLinter C.\n# D\nLinter D.\n",
                  ".contextforge.toml": (
                      'schema_version = 1\n[[rules]]\nsource = "AGENTS.md"\n'
                      'heading_path = ["A"]\nconstraints = { "test.runner" = "pytest" }\n'
                      '[[rules]]\nsource = "AGENTS.md"\nheading_path = ["B"]\n'
                      'constraints = { "test.runner" = "unittest" }\n'
                      '[[rules]]\nsource = "AGENTS.md"\nheading_path = ["C"]\n'
                      'constraints = { "lint.tool" = "flake8" }\n'
                      '[[rules]]\nsource = "AGENTS.md"\nheading_path = ["D"]\n'
                      'constraints = { "lint.tool" = "ruff" }\n')},
        "args": ["--task", "fix", "--changed", "src/app.py", "--budget", "4096"],
        "exit_code": 1,
        "status": "needs_review",
        "codes": ["STRUCTURED_CONFLICT"],
        "conflict_count": 2,
    },
    "07_chinese_bom_crlf": {
        "files": {"AGENTS.md": "\ufeff# 规则\r\n提交前必须运行测试。\r\n禁止跳过钩子。\r\n"},
        "args": ["--task", "fix", "--changed", "src/app.py", "--budget", "4096"],
        "exit_code": 0,
        "status": "ok",
        "bundle_contains": ["提交前必须运行测试。"],
    },
    "08_reference_style": {
        "files": {".github/instructions/ref.instructions.md":
                  '---\napplyTo: "src/**"\n---\n# R\nSee [x] for the details.\n\n'
                  '[x]: docs/gone.md\n'},
        "args": ["--task", "fix", "--changed", "src/app.py", "--budget", "4096"],
        "exit_code": 1,
        "status": "needs_review",
        "codes": ["MARKDOWN_REFERENCE_STYLE_FALLBACK", "REFERENCE_MISSING"],
    },
}

# Config with an unsupported glob character: the CLI must refuse before writing anything.
INVALID_CONFIG_GLOB = {
    "files": {"AGENTS.md": "# Rules\nBase.\n",
              ".contextforge.toml": ('schema_version = 1\n[[rules]]\nsource = "AGENTS.md"\n'
                                     'heading_path = ["Rules"]\noptional = true\n'
                                     'task_types = ["fix"]\npaths = ["src/[ab]/**"]\n')},
    "args": ["--task", "fix", "--changed", "src/a/app.py", "--budget", "4096"],
}


def _run_cli(repo: Path, out_dir: Path, extra_args: list[str]) -> subprocess.CompletedProcess:
    cmd = [str(PY), "-m", "contextforge", "build", "--repo", str(repo),
           *extra_args, "--out-dir", str(out_dir)]
    return subprocess.run(cmd, shell=False, capture_output=True, text=True, check=False,
                          cwd=str(REPO_ROOT))


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else ""


def _assert_scenario(name: str, spec: dict, proc, out_dir: Path) -> list[dict]:
    checks = []

    def add(label, passed, detail=""):
        checks.append({"check": label, "passed": bool(passed), "detail": detail})

    add("exit_code", proc.returncode == spec["exit_code"],
        f"expected {spec['exit_code']}, got {proc.returncode}; stderr={proc.stderr.strip()[:200]}")
    bundle = out_dir / "bundle.md"
    report = out_dir / "report.json"
    add("artifacts_written", bundle.is_file() and report.is_file())
    if not (bundle.is_file() and report.is_file()):
        return checks
    payload = json.loads(report.read_text(encoding="utf-8"))
    bundle_text = bundle.read_text(encoding="utf-8")
    codes = {d["code"] for d in payload["diagnostics"]}
    add("status", payload["status"] == spec["status"],
        f"expected {spec['status']}, got {payload['status']}")
    add("codes", all(c in codes for c in spec.get("codes", [])), f"missing {spec.get('codes')}")
    add("codes_absent", not any(c in codes for c in spec.get("codes_absent", [])))
    states = {r["state"] for r in payload["rules"]}
    add("states", all(s in states for s in spec.get("states", [])), f"got {sorted(states)}")
    add("bundle_contains", all(s in bundle_text for s in spec.get("bundle_contains", [])))
    add("bundle_bytes_match_report",
        payload["budget"]["bundle_bytes"] == bundle.stat().st_size,
        f"report={payload['budget']['bundle_bytes']} file={bundle.stat().st_size}")
    if "conflict_count" in spec:
        n = sum(1 for d in payload["diagnostics"] if d["code"] == "STRUCTURED_CONFLICT")
        add("conflict_count", n == spec["conflict_count"], f"got {n}")
    return checks


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="generate_examples")
    parser.add_argument("--out-dir", required=True)
    args = parser.parse_args(argv)

    out_root = Path(args.out_dir).resolve()
    if out_root.exists():
        print(f"refusing to write into an existing directory: {out_root}", file=sys.stderr)
        return 2
    out_root.mkdir(parents=True)

    runs: list[dict] = []
    failures = 0

    for name, spec in SCENARIOS.items():
        repo = _files(out_root / "repos" / name, spec["files"])
        result_dir = out_root / "results" / name
        cli_args = list(spec["args"])
        if spec.get("changed_json"):
            inputs = out_root / "inputs"
            inputs.mkdir(parents=True, exist_ok=True)
            changed_json = inputs / f"{name}.changed.json"
            changed_json.write_text(spec["changed_json"], encoding="utf-8")
            cli_args = [a.replace("@CHANGED_JSON@", str(changed_json)) for a in cli_args]
        proc = _run_cli(repo, result_dir, cli_args)
        checks = _assert_scenario(name, spec, proc, result_dir)
        failed = [c for c in checks if not c["passed"]]
        failures += len(failed)
        runs.append({
            "scenario": name,
            "command": [str(PY), "-m", "contextforge", "build", "--repo", str(repo),
                        *cli_args, "--out-dir", str(result_dir)],
            "exit_code": proc.returncode,
            "expected_exit_code": spec["exit_code"],
            "stdout": proc.stdout.strip(),
            "stderr": proc.stderr.strip(),
            "bundle": str(result_dir / "bundle.md"),
            "report": str(result_dir / "report.json"),
            "bundle_sha256": _sha(result_dir / "bundle.md"),
            "report_sha256": _sha(result_dir / "report.json"),
            "assertions": checks,
        })
        print(f"{name}: exit {proc.returncode} -> {result_dir}"
              + ("" if not failed else f"  FAILED {[c['check'] for c in failed]}"))

    # Negative 1: an illegal config glob is a fatal input; nothing may be written.
    repo = _files(out_root / "repos" / "09_illegal_config_glob", INVALID_CONFIG_GLOB["files"])
    refused_dir = out_root / "results" / "09_illegal_config_glob"
    proc = _run_cli(repo, refused_dir, INVALID_CONFIG_GLOB["args"])
    checks = [{"check": "exit_code_is_2", "passed": proc.returncode == 2,
               "detail": f"got {proc.returncode}"},
              {"check": "no_output_directory", "passed": not refused_dir.exists(),
               "detail": f"{refused_dir}"}]
    failures += sum(0 if c["passed"] else 1 for c in checks)
    runs.append({"scenario": "09_illegal_config_glob", "negative_only": True,
                 "command": [str(PY), "-m", "contextforge", "build", "--repo", str(repo),
                             *INVALID_CONFIG_GLOB["args"], "--out-dir", str(refused_dir)],
                 "exit_code": proc.returncode, "expected_exit_code": 2,
                 "stderr": proc.stderr.strip(), "assertions": checks})
    print(f"09_illegal_config_glob: exit {proc.returncode} (expect 2, no artifacts)")

    # Negative 2: an existing output directory must be refused, bytes and all.
    keeper = out_root / "results" / "10_existing_output" / "keep.txt"
    keeper.parent.mkdir(parents=True)
    keeper.write_text("member material that must survive\n", encoding="utf-8")
    before = _sha(keeper)
    repo2 = _files(out_root / "repos" / "10_existing_output",
                   {"AGENTS.md": "# Rules\nBase.\n"})
    proc = _run_cli(repo2, out_root / "results" / "10_existing_output",
                    ["--task", "fix", "--changed", "src/app.py", "--budget", "4096"])
    checks = [{"check": "exit_code_is_2", "passed": proc.returncode == 2,
               "detail": f"got {proc.returncode}"},
              {"check": "existing_file_untouched", "passed": _sha(keeper) == before},
              {"check": "no_bundle_written",
               "passed": not (keeper.parent / "bundle.md").exists()},
              {"check": "no_report_written",
               "passed": not (keeper.parent / "report.json").exists()}]
    failures += sum(0 if c["passed"] else 1 for c in checks)
    runs.append({"scenario": "10_existing_output", "negative_only": True,
                 "command": [str(PY), "-m", "contextforge", "build", "--repo", str(repo2),
                             "--task", "fix", "--changed", "src/app.py", "--budget", "4096",
                             "--out-dir", str(keeper.parent)],
                 "exit_code": proc.returncode, "expected_exit_code": 2,
                 "stderr": proc.stderr.strip(), "assertions": checks})
    print(f"10_existing_output: exit {proc.returncode} (expect 2, existing bytes preserved)")

    manifest = {"schema_version": 1, "tool": str(PY), "python": sys.version.split()[0],
                "repo_root": str(REPO_ROOT), "scenarios": len(runs),
                "assertion_failures": failures, "runs": runs,
                "note": "exit codes and artifacts were produced by really invoking "
                        "`python -m contextforge build`; this file records what happened."}
    (out_root / "runs.json").write_text(
        json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out_root / 'runs.json'} ({failures} failing assertions)")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())

