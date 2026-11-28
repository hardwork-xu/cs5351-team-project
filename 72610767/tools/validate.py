"""Run reproducible local acceptance checks and save real evidence to a fresh directory.

Usage: python tools/validate.py --output .contextforge-output/validation-01
No historical results are imported. This is not a replacement for human review or CI.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import time
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]


def source_manifest():
    files = [ROOT / "pyproject.toml", ROOT / "requirements-dev.lock", ROOT / "MANIFEST.in"]
    for name in ("src", "tests", "evaluation", "examples", "tools"):
        files.extend(p for p in (ROOT / name).rglob("*")
                     if p.is_file() and "__pycache__" not in p.parts
                     and not p.name.endswith((".pyc", ".pyo"))
                     and ".egg-info" not in str(p))
    return {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(files)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, help="New directory; existing paths are refused.")
    args = parser.parse_args(argv)
    out = Path(args.output).absolute()
    from contextforge.paths import assert_no_link_components
    from contextforge.errors import ContextForgeError
    try:
        assert_no_link_components(out, "VALIDATION_PATH_UNSAFE")
        out.mkdir(parents=True, exist_ok=False)
    except (OSError, ContextForgeError) as exc:
        print(f"refusing validation output: {exc}", file=sys.stderr)
        return 2

    def clean(text):
        # Keep command evidence useful without publishing local usernames or temporary roots.
        return (text.replace(str(ROOT), "<PROJECT>")
                    .replace(str(out), "<RUN>")
                    .replace(str(Path(sys.executable).parent), "<PYTHON_BIN>")
                    .replace(str(Path.home()), "<HOME>"))

    def write(name, obj):
        (out / name).write_text(clean(json.dumps(obj, indent=2, sort_keys=True)) + "\n", encoding="utf-8")

    before = source_manifest()
    started = datetime.now(timezone.utc).isoformat()
    records = []

    def run(name, argv, expected=0, cwd=ROOT, env=None, timeout=180):
        tick = time.perf_counter()
        try:
            proc = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True,
                                  encoding="utf-8", errors="replace", timeout=timeout, shell=False)
            code, stdout, stderr = proc.returncode, proc.stdout, proc.stderr
        except (OSError, subprocess.TimeoutExpired) as exc:
            code, stdout, stderr = -1, "", str(exc)
        passed = code == expected
        record = {"name": name, "command": [clean(str(x)) for x in argv],
                  "exit_code": code, "expected_exit_code": expected, "passed": passed,
                  "elapsed_seconds": round(time.perf_counter() - tick, 6),
                  "stdout": clean(stdout), "stderr": clean(stderr)}
        records.append(record)
        write("commands.json", records)
        print(f"{name}: {'PASS' if passed else 'FAIL'} (exit {code}, expected {expected})", flush=True)
        return passed

    py = sys.executable
    # Force the editable source location explicitly for this developer verification run.
    env = dict(os.environ, PYTHONPATH=str(ROOT / "src"), PYTHONHASHSEED="0")
    run("source_import", [py, "-c", "import contextforge; print(contextforge.__version__); print(contextforge.__file__)"], env=env)
    run("unit_and_integration_tests", [py, "-m", "pytest", "-q", "--basetemp", str(out / "pytest-temp")], env=env)
    run("dependency_consistency", [py, "-m", "pip", "check"])
    run("synthetic_evaluation_and_nfr", [py, "-m", "evaluation.run", "--cases", "evaluation/cases.json",
        "--performance", "evaluation/performance_case.json", "--output", str(out / "evaluation")], env=env)
    run("frozen_real_repository_evaluation", [py, "-m", "evaluation.run", "--cases",
        "evaluation/real_cases/real_cases.cases.json", "--output", str(out / "real-evaluation")], env=env)
    run("selector_equivalence_benchmark", [py, "tools/selector_benchmark.py", "--output", str(out / "selector.json")], env=env)
    run("ten_cli_demo_scenarios", [py, "tools/report_viewer/generate_examples.py", "--out-dir", str(out / "demos")], env=env)
    demo_args = ["-m", "contextforge", "build", "--repo", "examples/login_demo", "--task", "fix",
                 "--changed", "src/auth/login.py", "--budget", "4096", "--out-dir", str(out / "login")]
    run("documented_quickstart", [py, *demo_args], env=env)
    run("verify_quickstart_pair", [py, "-m", "contextforge", "verify", "--report", str(out / "login/report.json"),
        "--bundle", str(out / "login/bundle.md")], env=env)
    run("build_wheel_and_sdist", [py, "-m", "build", "--outdir", str(out / "dist")], env=env)

    # Install the built wheel in a fresh venv, outside the checkout import path.
    wheels = list((out / "dist").glob("*.whl"))
    if len(wheels) == 1 and run("create_clean_environment", [py, "-m", "venv", str(out / "clean-env")]):
        clean_py = out / "clean-env" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        clean_env = {k: v for k, v in os.environ.items() if k not in {"PYTHONPATH", "PYTHONHOME"}}
        smoke = out / "wheel-smoke"
        smoke.mkdir()
        if run("install_built_wheel", [str(clean_py), "-m", "pip", "--isolated", "install", "--disable-pip-version-check",
                "--timeout", "15", "--retries", "1", str(wheels[0])], cwd=smoke, env=clean_env):
            run("installed_wheel_version", [str(clean_py), "-m", "contextforge", "--version"], cwd=smoke, env=clean_env)
            wheel_args = list(demo_args)
            wheel_args[wheel_args.index("--repo") + 1] = str(ROOT / "examples/login_demo")
            wheel_args[wheel_args.index("--out-dir") + 1] = str(out / "wheel-login")
            run("installed_wheel_compile", [str(clean_py), *wheel_args], cwd=smoke, env=clean_env)
            run("installed_wheel_verify", [str(clean_py), "-m", "contextforge", "verify",
                "--report", str(out / "wheel-login/report.json"), "--bundle", str(out / "wheel-login/bundle.md")], cwd=smoke, env=clean_env)
    else:
        records.append({"name": "wheel_smoke_unavailable", "passed": False})

    after = source_manifest()
    immutable = before == after
    tests = next(r for r in records if r["name"] == "unit_and_integration_tests")
    result_line = re.search(r"[^\n]*(?:passed|failed)[^\n]* in [^\n]+", tests["stdout"])
    result = {"schema_version": 1, "started_utc": started,
              "finished_utc": datetime.now(timezone.utc).isoformat(),
              "scope": "local acceptance run; not CI or human approval",
              "source_manifest_unchanged": immutable,
              "passed": immutable and all(r["passed"] for r in records),
              "test_summary": result_line.group(0) if result_line else None,
              "environment": {"python": platform.python_version(), "platform": platform.platform(),
                  "machine": platform.machine(), "cpu_count": os.cpu_count(),
                  "dependencies": {x: importlib.metadata.version(x) for x in ("pytest", "markdown-it-py", "PyYAML", "build")}},
              "checks": [{k: r[k] for k in ("name", "passed")} for r in records],
              "privacy": "Local home and checkout paths are redacted in commands.json; no credentials collected."}
    write("source-manifest.json", before)
    write("commands.json", records)
    write("summary.json", result)
    print(json.dumps(result, indent=2), flush=True)
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
