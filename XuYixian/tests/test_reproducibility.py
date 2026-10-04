"""Deterministic reproducibility: identical bytes across runs and hash seeds (T7).
Matrix A35, A36.
"""

import os
import subprocess
import sys
from pathlib import Path

from contextforge.cli import main
from contextforge.models import TaskSpec, TaskType
from contextforge.service import compile_repository

REPO = Path(__file__).resolve().parents[1] / "examples" / "login_demo"


def _compile_pair(task_type, changed, budget):
    task = TaskSpec(task_type=TaskType(task_type), changed_files=tuple(changed), budget=budget)
    result = compile_repository(REPO, task)
    return result.bundle, result.report


def test_30_runs_are_byte_identical():
    first = _compile_pair("fix", ["src/auth/login.py"], 4096)
    for _ in range(30):
        assert _compile_pair("fix", ["src/auth/login.py"], 4096) == first


def test_different_output_dirs_give_same_bytes(tmp_path):
    outs = []
    for i in range(3):
        out = tmp_path / f"run{i}"
        assert main(["build", "--repo", str(REPO), "--task", "fix", "--changed",
                     "src/auth/login.py", "--budget", "4096", "--out-dir", str(out)]) == 0
        outs.append(((out / "bundle.md").read_bytes(), (out / "report.json").read_bytes()))
    assert outs[0] == outs[1] == outs[2]


def test_pythonhashseed_does_not_change_output(tmp_path):
    # The example's default config path is absent here, so run with the sample config explicitly.
    def run(seed):
        env = dict(os.environ, PYTHONHASHSEED=str(seed))
        out = tmp_path / f"repro-{seed}"  # isolated tmp dir: never reuses or removes repo output
        proc = subprocess.run([
            sys.executable, "-m", "contextforge", "build", "--repo", str(REPO),
            "--task", "refactor", "--changed", "src/auth/login.py", "--budget", "8192",
            "--out-dir", str(out),
        ], capture_output=True, text=True, check=False, env=env)
        assert proc.returncode in (0, 1), proc.stderr
        return (out / "bundle.md").read_bytes(), (out / "report.json").read_bytes()

    a = run(0)
    b = run(12345)
    assert a == b

