"""R1 remediation tests: link/junction boundaries, encoded reference escape, scan permission
failures, resource limits and output location. Every case uses an isolated synthetic repository.

Matrix: A37, A38, A40, A42 (and the R1 items of the 2026-09-21 remediation plan).
"""

import json
import os
import subprocess
from pathlib import Path

import pytest

from contextforge import paths, readers
from contextforge.cli import main
from contextforge.errors import ContextForgeError
from contextforge.readers import read_rules


def _build(root: Path, out: Path, changed="app.py", budget="4096", task="fix"):
    return main(["build", "--repo", str(root), "--task", task, "--changed", changed,
                 "--budget", budget, "--out-dir", str(out)])


def _make_link_dir(link: Path, target: Path) -> bool:
    """Create a real junction (Windows) or symlink dir (POSIX); False when not permitted."""
    if os.name == "nt":
        # mklink prints localized console-encoding text; only the exit code is consumed.
        proc = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)],
                              capture_output=True, check=False)
        return proc.returncode == 0 and link.exists()
    try:
        os.symlink(str(target), str(link), target_is_directory=True)
    except OSError:
        return False
    return True


def test_is_link_entry_detects_junction(tmp_path):
    if os.name != "nt":
        pytest.skip("junctions are a Windows reparse-point concept")
    target = tmp_path / "target"
    target.mkdir()
    link = tmp_path / "link"
    if not _make_link_dir(link, target):
        pytest.skip("junction creation not permitted in this environment")
    assert paths.is_link_entry(link) is True
    assert paths.is_link_entry(target) is False


def test_junction_inside_repo_is_refused(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    (root / "AGENTS.md").write_text("# G\nbase\n", encoding="utf-8")
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "AGENTS.md").write_text("# Leak\nsecret rule text\n", encoding="utf-8")
    link = root / "linked"
    if not _make_link_dir(link, outside):
        pytest.skip("link creation not permitted in this environment")
    out = tmp_path / "out"
    assert _build(root, out) == 2
    assert not out.exists()


def test_symlinked_instruction_file_refused(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    victim = outside / "notes.md"
    victim.write_text("# R\nleak\n", encoding="utf-8")
    link = root / "AGENTS.md"
    try:
        os.symlink(str(victim), str(link))
    except (OSError, NotImplementedError):
        pytest.skip("symlink creation not permitted in this environment")
    out = tmp_path / "out"
    assert _build(root, out) == 2
    assert not out.exists()


def test_discovery_refuses_junction_without_privileges(tmp_path, monkeypatch):
    """Same code path as the junction test, driven through the single link-detection seam."""
    root = tmp_path / "repo"
    (root / "linked").mkdir(parents=True)
    (root / "AGENTS.md").write_text("# G\nbase\n", encoding="utf-8")
    (root / "linked" / "AGENTS.md").write_text("# L\nleaked\n", encoding="utf-8")
    real = paths.is_link_entry
    monkeypatch.setattr(paths, "is_link_entry",
                        lambda p: real(p) or Path(str(p)).name == "linked")
    with pytest.raises(ContextForgeError) as exc:
        read_rules(root)
    assert exc.value.code == "INPUT_SYMLINK"
    assert "linked" in exc.value.message


def test_output_scan_link_refused(tmp_path, monkeypatch):
    real = paths.is_link_entry
    target = tmp_path / "linkdir"
    target.mkdir()
    monkeypatch.setattr(paths, "is_link_entry", lambda p: real(p) or Path(str(p)) == target)
    with pytest.raises(ContextForgeError) as exc:
        paths.validate_output_dir(tmp_path / "repo", target / "run1")
    assert exc.value.code == "OUTPUT_ANCESTOR_LINK"


def test_reference_with_encoded_backslash_traversal_not_accessed(tmp_path, monkeypatch):
    root = tmp_path / "repo"
    root.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "guide.md").write_text("secret\n", encoding="utf-8")
    (root / "AGENTS.md").write_text("# R\nSee [x](..%5Coutside%5Cguide.md).\n", encoding="utf-8")

    touched = []
    real_exists = Path.exists

    def spy(self):
        touched.append(str(self))
        return real_exists(self)

    monkeypatch.setattr(Path, "exists", spy)
    out = tmp_path / "out"
    assert _build(root, out) == 1
    report = json.loads((out / "report.json").read_text(encoding="utf-8"))

    codes = [d["code"] for d in report["diagnostics"]]
    assert "REFERENCE_OUTSIDE_REPO" in codes
    assert "REFERENCE_OK" not in codes
    outside_dir = str(outside).lower()
    assert not any(outside_dir in t for t in touched), touched


def test_legitimate_parent_reference_inside_repo_still_allowed(tmp_path):
    root = tmp_path / "repo"
    (root / "docs").mkdir(parents=True)
    (root / "src" / "auth").mkdir(parents=True)
    (root / "docs" / "guide.md").write_text("guide\n", encoding="utf-8")
    (root / "src" / "auth" / "AGENTS.md").write_text("# R\nSee [g](../../docs/guide.md).\n",
                                                     encoding="utf-8")
    (root / "AGENTS.md").write_text("# G\nbase\n", encoding="utf-8")
    out = tmp_path / "out"
    assert _build(root, out, changed="src/auth/login.py") == 0
    report = json.loads((out / "report.json").read_text(encoding="utf-8"))
    assert any(d["code"] == "REFERENCE_OK" for d in report["diagnostics"])


def test_scan_permission_error_is_fatal_not_empty_repo(tmp_path, monkeypatch):
    root = tmp_path / "repo"
    root.mkdir()
    (root / "AGENTS.md").write_text("# G\nbase\n", encoding="utf-8")

    def fake_walk(target, followlinks=False, onerror=None):
        if onerror is not None:
            onerror(os.scandir, str(Path(str(target)) / "src"),
                    (PermissionError, PermissionError("denied"), None))
        return iter(())

    monkeypatch.setattr(readers.os, "walk", fake_walk)
    with pytest.raises(ContextForgeError) as exc:
        read_rules(root)
    assert exc.value.code == "INPUT_SCAN_ERROR"

    code = _build(root, tmp_path / "out")
    assert code == 2
    assert not (tmp_path / "out").exists()


def test_output_inside_repo_must_be_under_root_output_dir(tmp_path):
    root = tmp_path / "repo"
    (root / "src").mkdir(parents=True)
    (root / "AGENTS.md").write_text("# G\nbase\n", encoding="utf-8")

    bad = root / "src" / "generated"
    assert _build(root, bad) == 2
    assert not bad.exists()

    allowed = root / ".contextforge-output" / "new"
    assert _build(root, allowed) == 0
    assert (allowed / "bundle.md").exists()

    outside = tmp_path / "elsewhere" / "run"
    assert _build(root, outside) == 0
    assert (outside / "report.json").exists()


def test_failure_after_old_output_keeps_old_files(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    (root / "AGENTS.md").write_text("# G\nbase\n", encoding="utf-8")
    out = tmp_path / "old"
    out.mkdir()
    (out / "bundle.md").write_bytes(b"KEEP")
    assert _build(root, out) == 2
    assert (out / "bundle.md").read_bytes() == b"KEEP"
    assert not (out / "report.json").exists()


def test_file_size_limit_is_enforced(tmp_path, monkeypatch):
    root = tmp_path / "repo"
    root.mkdir()
    (root / "AGENTS.md").write_text("# G\n" + ("x" * 5000) + "\n", encoding="utf-8")
    monkeypatch.setattr(readers, "MAX_FILE_BYTES", 100)
    with pytest.raises(ContextForgeError) as exc:
        read_rules(root)
    assert exc.value.code == "RESOURCE_LIMIT"


def test_total_bytes_and_file_count_limits_are_enforced(tmp_path, monkeypatch):
    root = tmp_path / "repo"
    for name in ("a", "b", "c"):
        d = root / name
        d.mkdir(parents=True)
        (d / "AGENTS.md").write_text(f"# {name}\nbody\n", encoding="utf-8")
    (root / "AGENTS.md").write_text("# G\nbase\n", encoding="utf-8")
    monkeypatch.setattr(readers, "MAX_FILES", 2)
    with pytest.raises(ContextForgeError) as exc:
        read_rules(root)
    assert exc.value.code == "RESOURCE_LIMIT"

    monkeypatch.setattr(readers, "MAX_FILES", 1000)
    monkeypatch.setattr(readers, "MAX_TOTAL_BYTES", 20)
    with pytest.raises(ContextForgeError) as exc:
        read_rules(root)
    assert exc.value.code == "RESOURCE_LIMIT"


def test_bounded_read_does_not_load_whole_oversized_file(tmp_path, monkeypatch):
    seen = {}
    real_open = open

    def spy_open(file, mode="rb", *args, **kwargs):
        fh = real_open(file, mode, *args, **kwargs)
        if "b" in mode:
            seen.setdefault("sizes", []).append(Path(str(file)).name)
            orig_read = fh.read

            def read(size=-1):
                seen["requested"] = size
                return orig_read(size)

            fh.read = read
        return fh

    monkeypatch.setattr("builtins.open", spy_open)
    monkeypatch.setattr(readers, "MAX_FILE_BYTES", 100)
    root = tmp_path / "repo"
    root.mkdir()
    (root / "AGENTS.md").write_text("# G\n" + ("y" * 5000) + "\n", encoding="utf-8")
    with pytest.raises(ContextForgeError):
        read_rules(root)
    assert seen["requested"] == readers.MAX_FILE_BYTES + 1

