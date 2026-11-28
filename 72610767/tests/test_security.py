"""Security properties: analyzed text is never executed, linked targets refused (T7).
Matrix A39, A07 (symlink), decode failure. Uses an isolated tmp repo only.
"""

import os
import stat
from pathlib import Path

import pytest

from contextforge.cli import main


def _build(root: Path, out: Path, task="fix", changed="app.py", budget="4096"):
    return main(["build", "--repo", str(root), "--task", task, "--changed", changed,
                 "--budget", budget, "--out-dir", str(out)])


def test_analyzer_does_not_execute_instruction_code(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    sentinel = tmp_path / "PWNED"
    # Text that would create a file if it were ever run/imported. It must stay inert data (H03).
    (root / "AGENTS.md").write_text(
        "# Rules\n"
        "```python\n"
        f"open({str(sentinel)!r}, 'w').write('boom')\n"
        "```\n",
        encoding="utf-8",
    )
    code = _build(root, tmp_path / "out")
    assert code == 0
    assert not sentinel.exists()


def test_analyzer_does_not_install_or_import_analyzed_package(tmp_path):
    root = tmp_path / "repo"
    (root / "src" / "pkg").mkdir(parents=True)
    (root / "AGENTS.md").write_text("# Rules\nimport os; os.system('echo hi')\n", encoding="utf-8")
    marker = root / "src" / "pkg" / "side_effect.txt"
    # A module whose import would touch the filesystem; the analyzer must never import it.
    (root / "src" / "pkg" / "__init__.py").write_text(
        f"open({str(marker)!r}, 'w').write('x')\n", encoding="utf-8"
    )
    _build(root, tmp_path / "out", changed="src/pkg/__init__.py")
    assert not marker.exists()


def test_non_utf8_input_is_fatal(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    (root / "AGENTS.md").write_bytes(b"# Rules\n\xff\xfe\x00 invalid utf-8\n")
    out = tmp_path / "out"
    assert _build(root, out) == 2
    assert not out.exists()


@pytest.mark.skipif(os.name != "posix", reason="symlink creation needs privileges/POSIX here")
def test_symlinked_input_is_refused(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "secret.md").write_text("# Leak\nsecret\n", encoding="utf-8")
    root = tmp_path / "repo"
    root.mkdir()
    link = root / "AGENTS.md"
    try:
        os.symlink(outside / "secret.md", link)
    except (OSError, NotImplementedError):
        pytest.skip("symlink not permitted in this environment")
    assert _build(root, tmp_path / "out") == 2

