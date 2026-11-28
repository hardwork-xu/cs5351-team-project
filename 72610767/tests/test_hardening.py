"""Regression tests for 72610767's bounded matching and input hardening.

These are synthetic adversarial examples, not human evaluation labels.
"""

from functools import lru_cache
from itertools import product
import os

import pytest

from contextforge import cli_inputs, readers
from contextforge.cli_inputs import load_changed_files
from contextforge.config import _validate_override, load_config
from contextforge.errors import ContextForgeError
from contextforge.models import CandidateKind, Rule, RulePolicy, ScopedRule, ScopeStatus, SourceRef, TaskSpec, TaskType
from contextforge.readers import read_rules
from contextforge.scope import _match_segment, classify_candidate, glob_match


def test_many_globstars_terminate_without_exponential_search():
    assert glob_match("**/" * 100 + "missing.py", "a/" * 100 + "existing.py") == "not_matched"
    assert glob_match("**/" * 100 + "existing.py", "a/" * 100 + "existing.py") == "matched"


def test_long_literal_path_does_not_use_python_recursion():
    path = "/".join(["a"] * 1100)
    assert glob_match(path, path) == "matched"


def test_segment_stars_do_not_use_regex_backtracking():
    assert not _match_segment("*a" * 100 + "b", "a" * 200)
    assert _match_segment("*a" * 100 + "b", "a" * 200 + "b")


def test_iterative_glob_agrees_with_small_reference_language():
    # Independently enumerate the documented zero-or-more-segments meaning of
    # **, restricting size so a recursive oracle is safe and easily inspected.
    @lru_cache(None)
    def reference(pattern, path):
        if not pattern:
            return not path
        if pattern[0] == "**":
            return any(reference(pattern[1:], path[k:]) for k in range(len(path) + 1))
        return bool(path) and (pattern[0] in ("*", "?") or pattern[0] == path[0]) and reference(pattern[1:], path[1:])

    for n in range(1, 4):
        for pattern in product(("a", "b", "*", "?", "**"), repeat=n):
            for m in range(4):
                for path in product(("a", "b"), repeat=m):
                    want = "matched" if reference(pattern, path) else "not_matched"
                    assert glob_match("/".join(pattern), "/".join(path)) == want


@pytest.mark.parametrize("pattern", ["./src/ui/**", "src//ui/**", "src/./ui/**"])
def test_config_retains_normalized_pattern_and_relevant_rule(pattern):
    override = _validate_override({"source": "AGENTS.md", "heading_path": ["UI"],
                                   "optional": True, "paths": [pattern]}, 1)
    assert override.paths == ("src/ui/**",)
    rule = Rule("id", SourceRef("AGENTS.md", 1, 2), ("UI",), "# UI\nHints\n",
                "agents", None, False, True)
    task = TaskSpec(TaskType.FIX, ("src/ui/button.py",), 4096)
    scoped = ScopedRule(rule, RulePolicy(optional=True, paths=override.paths),
                        ScopeStatus.MATCHED, task.changed_files)
    assert classify_candidate(scoped, task).kind is CandidateKind.OPTIONAL


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="POSIX named-pipe fixture required")
@pytest.mark.parametrize("input_kind", ["instruction", "config", "changed"])
def test_fifo_inputs_rejected_before_open(tmp_path, monkeypatch, input_kind):
    name = {"instruction": "AGENTS.md", "config": ".contextforge.toml", "changed": "changes.json"}[input_kind]
    target = tmp_path / name
    os.mkfifo(target)

    def forbidden_open(*args, **kwargs):
        pytest.fail("nonregular input must be rejected before opening it")

    monkeypatch.setattr("builtins.open", forbidden_open)
    with pytest.raises(ContextForgeError) as exc:
        if input_kind == "instruction":
            read_rules(tmp_path)
        elif input_kind == "config":
            load_config(tmp_path, None)
        else:
            load_changed_files(None, str(target))
    assert exc.value.code in {"INPUT_NOT_REGULAR", "CONFIG_NOT_REGULAR", "CHANGED_FILES_UNREADABLE"}


def test_changed_file_list_is_read_with_a_bound(tmp_path, monkeypatch):
    source = tmp_path / "changes.json"
    source.write_bytes(b'[' + b' ' * 100 + b']')
    monkeypatch.setattr(cli_inputs, "MAX_CHANGED_FILES_BYTES", 10)
    with pytest.raises(ContextForgeError, match="changed-file list exceeds") as exc:
        load_changed_files(None, str(source))
    assert exc.value.code == "RESOURCE_LIMIT"


def test_deep_json_is_an_input_error_not_recursion_failure(tmp_path):
    source = tmp_path / "changes.json"
    source.write_text("[" * 2000 + "0" + "]" * 2000, encoding="utf-8")
    with pytest.raises(ContextForgeError) as exc:
        load_changed_files(None, str(source))
    assert exc.value.code == "CHANGED_FILES_INVALID_JSON"


@pytest.mark.parametrize("value", ["[" * 1200 + "x" + "]" * 1200,
                                   "{key: " * 1200 + "x" + "}" * 1200])
def test_deep_yaml_frontmatter_is_kept_for_review(tmp_path, value):
    directory = tmp_path / ".github" / "instructions"
    directory.mkdir(parents=True)
    text = "---\napplyTo: " + value + "\n---\n# Important\nKeep this instruction.\n"
    (directory / "rules.instructions.md").write_text(text, encoding="utf-8")
    result = read_rules(tmp_path)
    assert len(result.rules) == 1
    assert result.rules[0].parse_uncertain
    assert result.rules[0].text == text
    assert any(d.code == "FRONTMATTER_DEGRADED" for d in result.diagnostics)


@pytest.mark.skipif(os.name != "posix", reason="POSIX symlink fixture required")
def test_dangling_default_config_link_is_not_treated_as_absent(tmp_path):
    (tmp_path / ".contextforge.toml").symlink_to(tmp_path / "not-present.toml")
    with pytest.raises(ContextForgeError) as exc:
        load_config(tmp_path, None)
    assert exc.value.code == "CONFIG_LINK"


@pytest.mark.skipif(os.name != "posix", reason="POSIX symlink fixture required")
def test_changed_file_list_symlink_is_rejected(tmp_path):
    real = tmp_path / "real.json"
    real.write_text('["src/app.py"]', encoding="utf-8")
    link = tmp_path / "link.json"
    link.symlink_to(real)
    with pytest.raises(ContextForgeError) as exc:
        load_changed_files(None, str(link))
    assert exc.value.code == "CHANGED_FILES_UNREADABLE"


def test_scan_error_uses_actual_os_walk_callback_contract(tmp_path, monkeypatch):
    def failing_walk(root, followlinks=False, onerror=None):
        onerror(PermissionError(13, "denied", str(root / "private")))
        return iter(())

    monkeypatch.setattr(readers.os, "walk", failing_walk)
    with pytest.raises(ContextForgeError) as exc:
        read_rules(tmp_path)
    assert exc.value.code == "INPUT_SCAN_ERROR"
    assert "private" in exc.value.message
