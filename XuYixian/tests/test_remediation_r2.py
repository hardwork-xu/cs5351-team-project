"""R2 remediation tests: conservative YAML handling, glob support, needs_review contract and the
illegal-configuration path. Uncertain input must be kept; illegal configuration must not publish.

Matrix: A09, A10, A11, A12, A13, A19 plus the R2 items of the remediation plan.
"""

import json
from pathlib import Path

import pytest

from contextforge.cli import main
from contextforge.errors import ContextForgeError
from contextforge.models import TaskSpec, TaskType
from contextforge.scope import glob_match, pattern_supported
from contextforge.service import compile_repository


def _instructions(root: Path, body: str) -> Path:
    d = root / ".github" / "instructions"
    d.mkdir(parents=True)
    (d / "a.instructions.md").write_text(body, encoding="utf-8")
    return root


UNCERTAIN_FRONTMATTER = [
    ("null applyTo", "---\napplyTo: null\n---\n# R\nKeep.\n"),
    ("numeric applyTo", "---\napplyTo: 12\n---\n# R\nKeep.\n"),
    ("boolean applyTo", "---\napplyTo: true\n---\n# R\nKeep.\n"),
    ("anchor", "---\napplyTo: &scope \"src/**\"\n---\n# R\nKeep.\n"),
    ("alias", "---\napplyTo: &a \"src/**\"\nother: *a\n---\n# R\nKeep.\n"),
    ("merge key", "---\nbase: &b\n  x: 1\n<<: *b\napplyTo: \"src/**\"\n---\n# R\nKeep.\n"),
    ("custom tag", "---\napplyTo: !!str \"src/**\"\n---\n# R\nKeep.\n"),
    ("duplicate key", "---\napplyTo: \"src/**\"\napplyTo: \"docs/**\"\n---\n# R\nKeep.\n"),
    ("nested collection", "---\napplyTo:\n  - \"src/**\"\n---\n# R\nKeep.\n"),
    ("extra field", "---\napplyTo: \"src/**\"\nexcludeAgent: other\n---\n# R\nKeep.\n"),
    ("invalid yaml", "---\napplyTo: \"src/**\n---\n# R\nKeep.\n"),
    ("missing frontmatter", "# R\nKeep.\n"),
    ("unclosed frontmatter", "---\napplyTo: \"src/**\"\n# R\nKeep.\n"),
]


def test_second_yaml_document_is_rejected():
    """The closing delimiter must not be re-read as a second YAML document (spec 6.2)."""
    from contextforge.readers import _frontmatter_applyto
    assert _frontmatter_applyto('applyTo: "src/**"\n---\napplyTo: "docs/**"\n') is None


@pytest.mark.parametrize("name,body", UNCERTAIN_FRONTMATTER, ids=[n for n, _ in UNCERTAIN_FRONTMATTER])
def test_uncertain_frontmatter_keeps_everything(tmp_path, name, body):
    root = _instructions(tmp_path / "repo", body)
    root.mkdir(parents=True, exist_ok=True)
    result = compile_repository(root, TaskSpec(TaskType.FIX, ("app.py",), 4096))
    report = json.loads(result.report)
    assert result.exit_code == 1, name
    assert report["status"] == "needs_review", name
    assert all(r["included"] for r in report["rules"]), name
    assert any(r["state"] == "needs_review" for r in report["rules"]), name
    preserved = "".join(r["id"] for r in report["rules"])
    assert "Keep." in result.bundle.decode("utf-8") or "second: true" in result.bundle.decode("utf-8")
    assert preserved  # every rule still has an id


def test_applyto_still_string_only_and_null_is_not_a_pattern(tmp_path):
    root = _instructions(tmp_path / "repo", "---\napplyTo: null\n---\n# R\nKeep.\n")
    result = compile_repository(root, TaskSpec(TaskType.FIX, ("docs/readme.md",), 4096))
    report = json.loads(result.report)
    rule = report["rules"][0]
    assert rule["state"] == "needs_review"
    assert rule["included"] is True
    assert rule["reason_codes"]  # a reason must be visible


def test_reference_style_and_empty_changed_also_diagnose(tmp_path):
    root = _instructions(tmp_path / "repo", "---\napplyTo: \"src/**\"\n---\n# R\nKeep.\n")
    result = compile_repository(root, TaskSpec(TaskType.FIX, (), 4096))
    report = json.loads(result.report)
    codes = {d["code"] for d in report["diagnostics"]}
    assert "EMPTY_CHANGED_FILES" in codes
    assert result.exit_code == 1


def test_empty_changed_files_diagnosed_even_with_only_global_rules(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    (root / "AGENTS.md").write_text("# G\nbase rule\n", encoding="utf-8")
    result = compile_repository(root, TaskSpec(TaskType.FIX, (), 4096))
    report = json.loads(result.report)
    assert any(d["code"] == "EMPTY_CHANGED_FILES" for d in report["diagnostics"])
    assert report["status"] == "needs_review"
    assert result.exit_code == 1


@pytest.mark.parametrize("pattern", [
    "src/@(auth|api)/**",
    "src/**.{py,js}",
    "src/[ab]c.py",
    "src/!(legacy)/**",
])
def test_extglob_and_brace_patterns_are_unknown(pattern):
    assert glob_match(pattern, "src/auth/api.py") == "unknown"
    assert pattern_supported(pattern) is False


def test_unknown_applyto_keeps_rule_conservatively(tmp_path):
    root = _instructions(tmp_path / "repo",
                         "---\napplyTo: \"src/@(auth|api)/**\"\n---\n# R\nKeep me.\n")
    result = compile_repository(root, TaskSpec(TaskType.FIX, ("src/auth/login.py",), 4096))
    report = json.loads(result.report)
    rule = report["rules"][0]
    assert rule["state"] == "needs_review"
    assert rule["included"] is True
    assert result.exit_code == 1
    assert b"Keep me." in result.bundle


def test_mixed_valid_and_unknown_applyto_is_unknown(tmp_path):
    root = _instructions(tmp_path / "repo",
                         "---\napplyTo: \"src/**,src/@(a|b)/**\"\n---\n# R\nKeep me.\n")
    result = compile_repository(root, TaskSpec(TaskType.FIX, ("docs/readme.md",), 4096))
    report = json.loads(result.report)
    assert report["rules"][0]["state"] == "needs_review"
    assert report["rules"][0]["included"] is True


def test_same_illegal_pattern_in_config_paths_is_fatal(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    (root / "AGENTS.md").write_text("# G\nbase\n# Opt\noptional text\n", encoding="utf-8")
    (root / ".contextforge.toml").write_text(
        'schema_version = 1\n[[rules]]\nsource = "AGENTS.md"\nheading_path = ["Opt"]\n'
        'optional = true\npaths = ["src/[ab]/**"]\n', encoding="utf-8")
    out = root.parent / "out"
    code = main(["build", "--repo", str(root), "--task", "fix", "--changed", "app.py",
                 "--budget", "4096", "--out-dir", str(out)])
    assert code == 2
    assert not out.exists()
    with pytest.raises(ContextForgeError) as exc:
        compile_repository(root, TaskSpec(TaskType.FIX, ("app.py",), 4096))
    assert exc.value.code == "CONFIG_INVALID"


def test_supported_config_paths_still_accepted(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    (root / "AGENTS.md").write_text("# G\nbase\n# Opt\noptional text\n", encoding="utf-8")
    (root / ".contextforge.toml").write_text(
        'schema_version = 1\n[[rules]]\nsource = "AGENTS.md"\nheading_path = ["Opt"]\n'
        'optional = true\npaths = ["src/ui/**"]\n', encoding="utf-8")
    result = compile_repository(root, TaskSpec(TaskType.FIX, ("app.py",), 4096))
    assert result.exit_code == 0
    report = json.loads(result.report)
    opt = next(r for r in report["rules"] if r["heading_path"] == ["Opt"])
    assert opt["state"] == "excluded_optional"
    assert opt["included"] is False


def test_status_precedence_overflow_beats_needs_review(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    (root / "AGENTS.md").write_text("# G\nbase rule with a [gone](docs/gone.md) reference\n",
                                    encoding="utf-8")
    result = compile_repository(root, TaskSpec(TaskType.FIX, ("app.py",), 4))
    report = json.loads(result.report)
    assert report["status"] == "overflow"
    assert any(d["code"] == "REFERENCE_MISSING" for d in report["diagnostics"])
    assert result.exit_code == 1


def test_needs_review_rules_without_warnings_still_exit_one(tmp_path):
    """A report must not claim success while it carries rules awaiting human review."""
    root = _instructions(tmp_path / "repo",
                         "---\napplyTo: \"src/{a,b}/**\"\n---\n# R\nKeep me.\n")
    result = compile_repository(root, TaskSpec(TaskType.FIX, ("src/c/x.py",), 8192))
    report = json.loads(result.report)
    assert any(r["state"] == "needs_review" for r in report["rules"])
    assert report["status"] == "needs_review"
    assert result.exit_code == 1

