"""The viewer demo generator must really drive the CLI and never overwrite results (R6).

These tests do not open a browser; they check the parts a browser cannot prove: that the demo
artifacts came from `python -m contextforge build`, that every recorded assertion passed, that the
negatives wrote nothing, and that the static page has no network or HTML-injection capability.
Matrix: viewer rows of A38 (output protection) plus the R6 completion conditions.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
GENERATOR = REPO_ROOT / "tools" / "report_viewer" / "generate_examples.py"
VIEWER = REPO_ROOT / "tools" / "report_viewer" / "index.html"


def _load_generator():
    spec = importlib.util.spec_from_file_location("generate_examples", GENERATOR)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def demo(tmp_path_factory):
    out_dir = tmp_path_factory.mktemp("viewer-demo") / "run-01"
    rc = _load_generator().main(["--out-dir", str(out_dir)])
    assert rc == 0, f"generator reported failing assertions (rc={rc})"
    manifest = json.loads((out_dir / "runs.json").read_text(encoding="utf-8"))
    return {"dir": out_dir, "manifest": manifest}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_generator_invokes_the_real_cli_for_every_scenario(demo):
    assert len(demo["manifest"]["runs"]) == 10
    for run in demo["manifest"]["runs"]:
        cmd = run["command"]
        assert cmd[:3] == [str(Path(sys.executable)), "-m", "contextforge"]
        assert "build" in cmd and "--out-dir" in cmd
        assert run["exit_code"] == run["expected_exit_code"], run["scenario"]


def test_every_positive_assertion_passed(demo):
    for run in demo["manifest"]["runs"]:
        if run.get("negative_only"):
            continue
        failed = [a for a in run["assertions"] if not a["passed"]]
        assert not failed, f"{run['scenario']}: {failed}"


def test_positive_artifacts_satisfy_the_viewer_contract(demo):
    seen_status = set()
    for run in demo["manifest"]["runs"]:
        if run.get("negative_only"):
            continue
        bundle = Path(run["bundle"])
        report = json.loads(Path(run["report"]).read_text(encoding="utf-8"))
        assert report["schema_version"] == 1
        assert report["tool"]["name"] == "contextforge"
        assert report["status"] in {"ok", "needs_review", "overflow"}
        assert report["budget"]["bundle_bytes"] == bundle.stat().st_size
        assert run["bundle_sha256"] == _sha(bundle)
        seen_status.add(report["status"])
    # the demo set must actually cover all three top-level statuses for the page to be exercised
    assert seen_status == {"ok", "needs_review", "overflow"}


def test_replaying_a_recorded_command_reproduces_the_same_bundle(demo):
    """Proof the artifacts are CLI output and deterministic, not hand-written fixtures."""
    run = demo["manifest"]["runs"][0]
    replay_dir = demo["dir"] / "replay-01"
    cmd = list(run["command"])
    cmd[cmd.index("--out-dir") + 1] = str(replay_dir)
    proc = subprocess.run(cmd, shell=False, capture_output=True, text=True, check=False,
                          cwd=str(REPO_ROOT))
    assert proc.returncode == run["exit_code"], proc.stderr
    assert _sha(replay_dir / "bundle.md") == run["bundle_sha256"]
    assert _sha(replay_dir / "report.json") == run["report_sha256"]


def test_negative_scenarios_wrote_no_result_files(demo):
    neg = {r["scenario"]: r for r in demo["manifest"]["runs"] if r.get("negative_only")}
    assert set(neg) == {"09_illegal_config_glob", "10_existing_output"}
    refused = demo["dir"] / "results" / "09_illegal_config_glob"
    assert not refused.exists()
    keeper = demo["dir"] / "results" / "10_existing_output"
    assert (keeper / "keep.txt").read_text(encoding="utf-8") == "member material that must survive\n"
    assert not (keeper / "bundle.md").exists()
    assert not (keeper / "report.json").exists()


def test_generator_refuses_an_existing_output_root_without_touching_it(demo):
    keeper = demo["dir"] / "results" / "01_login_ok" / "bundle.md"
    before = _sha(keeper)
    manifest_before = _sha(demo["dir"] / "runs.json")
    rc = _load_generator().main(["--out-dir", str(demo["dir"])])
    assert rc == 2
    assert _sha(keeper) == before
    assert _sha(demo["dir"] / "runs.json") == manifest_before


def test_generator_fails_loudly_when_an_expectation_is_wrong(tmp_path, monkeypatch, capsys):
    """A demo generator that cannot reveal a wrong expectation is worthless."""
    module = _load_generator()
    broken = {k: dict(v) for k, v in module.SCENARIOS.items()}
    broken["01_login_ok"] = {**broken["01_login_ok"], "exit_code": 2, "status": "impossible"}
    monkeypatch.setattr(module, "SCENARIOS", broken)
    rc = module.main(["--out-dir", str(tmp_path / "demo")])
    assert rc == 1
    out = capsys.readouterr().out
    assert "FAILED" in out and "01_login_ok" in out
    manifest = json.loads((tmp_path / "demo" / "runs.json").read_text(encoding="utf-8"))
    assert manifest["assertion_failures"] >= 2
    run = next(r for r in manifest["runs"] if r["scenario"] == "01_login_ok")
    assert [a["check"] for a in run["assertions"] if not a["passed"]] == ["exit_code", "status"]


def test_viewer_page_is_offline_and_never_injects_html():
    html = VIEWER.read_text(encoding="utf-8")
    for forbidden in ("fetch(", "XMLHttpRequest", "import(", "document.write", "eval(",
                      "outerHTML", "//cdn.", "https://", "http://"):
        assert forbidden not in html, f"viewer page must not contain {forbidden}"
    # a comment may mention innerHTML; assigning to it is what must never happen
    assert re.search(r"\.\s*innerHTML\s*=", html) is None
    assert re.search(r"\bon(?:error|load|click)\s*=\s*[\"']", html) is None
    assert 'type="file"' in html
    assert "TextDecoder" in html and "fatal" in html

