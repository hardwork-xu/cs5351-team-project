"""Full CLI build wiring: normal, warning, overflow, fatal and report cross-checks (T7).
Matrix A07, A13, A32, A34-A40 (CLI/exit/publish portion).
"""

import json
import subprocess
import sys
from pathlib import Path

from contextforge.cli import main

REPO = Path(__file__).resolve().parents[1] / "examples" / "login_demo"


def _read(out_dir: Path):
    bundle = (out_dir / "bundle.md").read_bytes()
    report = json.loads((out_dir / "report.json").read_text(encoding="utf-8"))
    return bundle, report


def test_normal_build_exit_zero(tmp_path):
    out = tmp_path / "run"
    code = main(["build", "--repo", str(REPO), "--task", "feature", "--changed",
                 "src/ui/button.py", "--budget", "8192", "--out-dir", str(out)])
    assert code == 0
    bundle, report = _read(out)
    assert report["status"] == "ok"
    assert report["budget"]["bundle_bytes"] == len(bundle)
    assert report["budget"]["within_budget"] is True


def test_optional_ui_included_for_feature_task(tmp_path):
    out = tmp_path / "feat"
    main(["build", "--repo", str(REPO), "--task", "feature", "--changed",
          "src/ui/button.py", "--budget", "8192", "--out-dir", str(out)])
    _, report = _read(out)
    ui = next(r for r in report["rules"] if r["source"]["start_line"] == 10)
    assert ui["state"] == "included_optional"


def test_overflow_still_publishes_both_files(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    (root / "AGENTS.md").write_text("# Rules\nDo not remove required content.\n", encoding="utf-8")
    out = tmp_path / "output"
    proc = subprocess.run([
        sys.executable, "-m", "contextforge", "build",
        "--repo", str(root), "--task", "fix", "--changed", "app.py",
        "--budget", "1", "--out-dir", str(out),
    ], capture_output=True, text=True, check=False)
    assert proc.returncode == 1
    bundle = (out / "bundle.md").read_bytes()
    report = json.loads((out / "report.json").read_text(encoding="utf-8"))
    assert report["status"] == "overflow"
    assert report["budget"]["bundle_bytes"] == len(bundle)
    assert b"Do not remove required content." in bundle


def test_missing_reference_is_needs_review_exit_one(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    (root / "AGENTS.md").write_text("# Rules\nSee [guide](docs/gone.md).\n", encoding="utf-8")
    out = tmp_path / "out"
    code = main(["build", "--repo", str(root), "--task", "fix", "--changed", "a.py",
                 "--budget", "4096", "--out-dir", str(out)])
    assert code == 1
    _, report = _read(out)
    assert report["status"] == "needs_review"
    assert any(d["code"] == "REFERENCE_MISSING" for d in report["diagnostics"])


def test_existing_out_dir_is_not_overwritten(tmp_path):
    out = tmp_path / "old"
    out.mkdir()
    sentinel = out / "bundle.md"
    sentinel.write_text("KEEP", encoding="utf-8")
    code = main(["build", "--repo", str(REPO), "--task", "fix", "--changed", "app.py",
                 "--budget", "4096", "--out-dir", str(out)])
    assert code == 2
    assert sentinel.read_text(encoding="utf-8") == "KEEP"
    assert not (out / "report.json").exists()


def test_unsupported_budget_unit_exits_two(tmp_path):
    out = tmp_path / "x"
    code = main(["build", "--repo", str(REPO), "--task", "fix", "--changed", "app.py",
                 "--budget", "4096", "--budget-unit", "tokens", "--out-dir", str(out)])
    assert code == 2
    assert not out.exists()


def test_changed_and_changed_files_are_exclusive(tmp_path):
    changes = tmp_path / "c.json"
    changes.write_text('["app.py"]', encoding="utf-8")
    out = tmp_path / "x"
    code = main(["build", "--repo", str(REPO), "--task", "fix", "--changed", "app.py",
                 "--changed-files", str(changes), "--budget", "4096", "--out-dir", str(out)])
    assert code == 2
    assert not out.exists()


def test_changed_files_json_is_accepted(tmp_path):
    changes = tmp_path / "c.json"
    changes.write_text('["src/auth/login.py"]', encoding="utf-8")
    out = tmp_path / "ok"
    code = main(["build", "--repo", str(REPO), "--task", "fix", "--changed-files", str(changes),
                 "--budget", "4096", "--out-dir", str(out)])
    assert code == 0
    _, report = _read(out)
    assert report["task"]["changed_files"] == ["src/auth/login.py"]


def test_invalid_task_choice_exits_two():
    assert main(["build", "--repo", str(REPO), "--task", "cleanup", "--changed", "a.py",
                 "--budget", "10", "--out-dir", "/tmp/whatever"]) == 2


def test_help_and_version_do_not_scan_repo():
    assert main(["--version"]) == 0
    assert main(["--help"]) == 0
    assert main([]) == 2  # no command prints help to stderr and exits 2


def test_report_included_ids_match_bundle(tmp_path):
    out = tmp_path / "run"
    main(["build", "--repo", str(REPO), "--task", "fix", "--changed", "src/auth/login.py",
          "--budget", "8192", "--out-dir", str(out)])
    bundle, report = _read(out)
    bundle_ids = {ln.split(" ", 2)[2] for ln in bundle.decode("utf-8").splitlines()
                  if ln.startswith("## Rule ")}
    report_ids = {r["id"] for r in report["rules"] if r["included"]}
    assert bundle_ids == report_ids

