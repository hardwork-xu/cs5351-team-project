"""Parse work must scale without changing conservative reading or output bytes."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from contextforge import readers
from contextforge.models import TaskSpec, TaskType
from contextforge.service import compile_repository


@pytest.mark.parametrize("relative,text", [
    ("AGENTS.md", "# Global\nBe careful.\n## Tests\nRun tests.\n"),
    ("AGENTS.md", "# Global\nSee [guide](docs/guide.md).\n## Tests\nRun tests.\n"),
    (".github/instructions/x.instructions.md", '---\napplyTo: "src/**"\n---\n# Rules\nKeep contracts.\n'),
])
def test_no_duplicate_markdown_parse_when_references_do_not_need_it(tmp_path, monkeypatch, relative, text):
    target = tmp_path / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(text.encode())
    original = readers._md_parse
    parsed = []

    def observe(text, env):
        parsed.append(text)
        return original(text, env)

    monkeypatch.setattr(readers, "_md_parse", observe)
    result = readers.read_rules(tmp_path)
    assert len(parsed) == 1
    assert result.rules
    assert all(not rule.parse_uncertain for rule in result.rules)
    assert all(rule.source.start_line >= 1 for rule in result.rules)


@pytest.mark.parametrize("definition,has_reference", [
    ("[guide]: docs/guide.md\n", True),
    ("   [guide]: docs/guide.md\n", True),
    ("[guide]:\n  docs/guide.md\n", True),
    ("\\[guide]: docs/guide.md\n", False),
    ("&#91;guide]: docs/guide.md\n", False),
    ("```text\n[guide]: docs/guide.md\n```\n", False),
])
@pytest.mark.parametrize("instructions", [False, True])
def test_reference_definition_detection_keeps_commonmark_semantics(tmp_path, definition, has_reference, instructions):
    prefix = '---\napplyTo: "src/**"\n---\n' if instructions else ""
    text = prefix + "# Rules\nUse the guide.\n\n" + definition + "\n# Tests\nRun tests.\n"
    relative = ".github/instructions/x.instructions.md" if instructions else "AGENTS.md"
    path = tmp_path / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode())
    result = readers.read_rules(tmp_path)
    fallback = any(d.code == "MARKDOWN_REFERENCE_STYLE_FALLBACK" for d in result.diagnostics)
    assert fallback is has_reference
    if has_reference:
        assert len(result.rules) == 1
        assert result.rules[0].text == text
        assert result.rules[0].parse_uncertain
    else:
        assert len(result.rules) == 2
        assert not any(rule.parse_uncertain for rule in result.rules)


def test_reused_parser_does_not_share_reference_definitions_between_files(tmp_path):
    (tmp_path / "AGENTS.md").write_text("# One\n[guide]: docs/one.md\n", encoding="utf-8")
    nested = tmp_path / "sub"
    nested.mkdir()
    (nested / "AGENTS.md").write_text("# Two\n[guide] is undefined here.\n", encoding="utf-8")
    result = readers.read_rules(tmp_path)
    root = next(rule for rule in result.rules if rule.source.path == "AGENTS.md")
    child = next(rule for rule in result.rules if rule.source.path == "sub/AGENTS.md")
    assert root.parse_uncertain is True
    assert child.parse_uncertain is False
    assert [d.source_refs[0].path for d in result.diagnostics] == ["AGENTS.md"]


def test_original_fixed_corpus_artifacts_remain_byte_identical(tmp_path):
    from evaluation.run import _materialize

    project = Path(__file__).resolve().parents[1]
    case = json.loads((project / "evaluation/performance_case.json").read_text())["cases"][0]
    root = _materialize(case, tmp_path / "corpus")
    result = compile_repository(root, TaskSpec(TaskType(case["task"]), tuple(case["changed_files"]), case["budget"]))
    assert result.exit_code == 0
    assert len(result.read_result.files) == 100
    assert sum(record.size_bytes for record in result.read_result.files) == 1048576
    # Captured before the parse-work optimization, including the full output contract.
    assert hashlib.sha256(result.bundle).hexdigest() == "32d93c34a9575f575065a733f376945463dfa0a9e0fddc5f7ae6cb5308330e8d"
    assert hashlib.sha256(result.report).hexdigest() == "f9b07b87a5496ad3fcffbd08268db96b4bc8d92e32f3db88f7a0ea5b070296d5"
