"""R3 and R4 remediation tests: original bytes and physical line numbers, frontmatter metadata,
reference-style Markdown, wrapper verification, and complete diagnostic identity and counts.

Matrix: A04, A05, A08, A09, A23, A33, A34 plus the R3/R4 items of the remediation plan.
"""

import hashlib
import json

import pytest

from contextforge.models import Severity, TaskSpec, TaskType
from contextforge.readers import read_rules
from contextforge.render import extract_bundle_rule_ids, render_bundle
from contextforge.service import compile_repository


def _agents(tmp, text: str, bytes_mode=False):
    (tmp / "AGENTS.md").write_bytes(text) if bytes_mode else (tmp / "AGENTS.md").write_text(
        text, encoding="utf-8")
    return tmp


def _task(changed=("app.py",), budget=4096, ttype=TaskType.FIX):
    return TaskSpec(task_type=ttype, changed_files=tuple(changed), budget=budget)


def test_raw_sha256_is_digest_of_original_bytes(tmp_path):
    raw = b"\xef\xbb\xbf\r\n# R\r\nKeep.\r\n"
    _agents(tmp_path, raw, bytes_mode=True)
    read = read_rules(tmp_path)
    rec = read.files[0]
    assert rec.raw_sha256 == hashlib.sha256(raw).hexdigest()
    assert rec.size_bytes == len(raw)
    assert rec.normalized_size_bytes == len("\n# R\nKeep.\n".encode("utf-8"))
    assert rec.had_bom is True and rec.newline_normalized is True
    assert "".join(r.text for r in read.rules) == "\n# R\nKeep.\n"


@pytest.mark.parametrize("body", [
    "\n \n# R\nKeep.\n",
    "# A\nx\u2028y\n# B\nz\n",
    "# A\nx\u0085y\n# B\nz\n",
    "# A\nlast line without newline",
    "Intro\n===\nBody\n",
    "# A\n- item\n\n> quote\n\n```\ncode\n```\n## B\ntail\n",
    "# A\nSetext\n-----\nafter\n",
])
def test_blocks_reassemble_exact_original_text(tmp_path, body):
    root = _agents(tmp_path, body)
    read = read_rules(root)
    ordered = sorted(read.rules, key=lambda r: r.source.start_line)
    assert "".join(r.text for r in ordered) == body
    # physical line numbers follow the LF-only model after CRLF/CR normalization
    lines = body.split("\n")
    for rule in ordered:
        span = "\n".join(lines[rule.source.start_line - 1:rule.source.end_line])
        assert rule.text in (span, span + "\n") or body.endswith("\n") is False
        assert rule.text.replace("\n", "").startswith(lines[rule.source.start_line - 1].replace("\n", "")[:1])


def test_unicode_line_separator_does_not_shift_slice(tmp_path):
    body = "# A\nbefore\u2028after\n# B\nb body\n"
    root = _agents(tmp_path, body)
    rules = sorted(read_rules(root).rules, key=lambda r: r.source.start_line)
    assert [r.heading_path for r in rules] == [("A",), ("B",)]
    assert rules[0].text == "# A\nbefore\u2028after\n"
    assert rules[0].source.end_line == 2
    assert rules[1].source.start_line == 3


def test_frontmatter_original_text_and_lines_in_report(tmp_path):
    root = tmp_path / "repo"
    d = root / ".github" / "instructions"
    d.mkdir(parents=True)
    (d / "a.instructions.md").write_text(
        '---\napplyTo: "src/**"\n---\n# R\nKeep.\n', encoding="utf-8")
    result = compile_repository(root, _task())
    report = json.loads(result.report)
    entry = next(f for f in report["inputs"]["files"] if f["source_path"].endswith("a.instructions.md"))
    fm = entry["frontmatter"]
    assert fm["text"] == 'applyTo: "src/**"\n'
    assert fm["start_line"] == 1 and fm["end_line"] == 3
    rule = report["rules"][0]
    assert rule["source"]["start_line"] == 4  # body keeps the frontmatter offset


def test_reference_style_file_degrades_whole_and_reports_missing(tmp_path):
    body = "# A\nRead [x].\n# B\n> [x]: missing.md\n"
    root = _agents(tmp_path, body)
    read = read_rules(root)
    assert len(read.rules) == 1
    assert read.rules[0].text == body
    assert read.rules[0].parse_uncertain is True
    assert any(d.code == "MARKDOWN_REFERENCE_STYLE_FALLBACK" and d.severity is Severity.WARNING
               for d in read.diagnostics)
    # the definition's target is reported as missing when the rule is checked
    result = compile_repository(root, _task())
    codes = [d["code"] for d in json.loads(result.report)["diagnostics"]]
    assert "REFERENCE_MISSING" in codes


def test_instruction_file_with_reference_style_degrades_once(tmp_path):
    root = tmp_path / "repo"
    d = root / ".github" / "instructions"
    d.mkdir(parents=True)
    (d / "a.instructions.md").write_text(
        '---\napplyTo: "src/**"\n---\n# R\nSee [x].\n\n[x]: docs/gone.md\n', encoding="utf-8")
    result = compile_repository(root, _task())
    report = json.loads(result.report)
    fallbacks = [d for d in report["diagnostics"] if d["code"] == "MARKDOWN_REFERENCE_STYLE_FALLBACK"]
    assert len(fallbacks) == 1
    assert report["rules"][0]["included"] is True
    assert "[x]: docs/gone.md" in result.bundle.decode("utf-8")
    assert result.exit_code == 1


def test_pseudo_reference_definition_in_code_block_is_not_a_definition(tmp_path):
    body = "# R\nkeep\n```\n[x]: inside.md\n```\n"
    root = _agents(tmp_path, body)
    read = read_rules(root)
    assert not any(d.code == "MARKDOWN_REFERENCE_STYLE_FALLBACK" for d in read.diagnostics)
    assert not any(d.code == "REFERENCE_MISSING" for d in read.diagnostics)


def test_body_containing_rule_wrapper_sample_compiles(tmp_path):
    body = "# R\nExample:\n```text\n## Rule sample\n```\nTail.\n"
    root = _agents(tmp_path, body)
    result = compile_repository(root, _task())
    assert result.exit_code in (0, 1)
    assert b"## Rule sample" in result.bundle
    bundle_text = result.bundle.decode("utf-8")
    assert extract_bundle_rule_ids(bundle_text) == {r.id for r in result.selection.included_rules}


def test_wrapper_ids_ignore_nested_fences():
    rules = [type("R", (), {})()]
    body = "# R\ntext\n````markdown\n## Rule fake\n````\n"
    root_path = None
    # build a rule directly through render_bundle
    from contextforge.models import Rule, SourceRef
    rule = Rule(id="abc123", source=SourceRef("AGENTS.md", 1, 5), heading_path=("R",), text=body,
                source_kind="agents", scope_spec=None, parse_uncertain=False, is_global_agents=True)
    bundle = render_bundle([rule]).decode("utf-8")
    assert extract_bundle_rule_ids(bundle) == {"abc123"}


def test_two_different_missing_targets_are_both_reported(tmp_path):
    body = "# R\nSee [a](missing-a.md) and [b](missing-b.md).\n"
    root = _agents(tmp_path, body)
    report = json.loads(compile_repository(root, _task()).report)
    warnings = [d for d in report["diagnostics"] if d["severity"] == "warning"]
    assert report["summary"]["warning_count"] == len(warnings)
    missing = [d for d in report["diagnostics"] if d["code"] == "REFERENCE_MISSING"]
    assert {d["details"]["resolved_target"] for d in missing} == {"missing-a.md", "missing-b.md"}
    assert report["summary"]["warning_count"] == len(report["diagnostics"]) - sum(
        1 for d in report["diagnostics"] if d["severity"] == "info")


def test_duplicate_identical_problem_is_deduplicated(tmp_path):
    body = "# R\nSee [a](missing-a.md) again [a2](missing-a.md).\n"
    root = _agents(tmp_path, body)
    report = json.loads(compile_repository(root, _task()).report)
    missing = [d for d in report["diagnostics"] if d["code"] == "REFERENCE_MISSING"]
    assert len(missing) == 1
    assert report["summary"]["warning_count"] == sum(
        1 for d in report["diagnostics"] if d["severity"] == "warning")


def test_two_conflicting_keys_produce_two_diagnostics(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    (root / "AGENTS.md").write_text("# A\nRunner A.\n# B\nRunner B.\n", encoding="utf-8")
    (root / ".contextforge.toml").write_text(
        'schema_version = 1\n'
        '[[rules]]\nsource = "AGENTS.md"\nheading_path = ["A"]\n'
        'constraints = { x = "1", y = "2" }\n'
        '[[rules]]\nsource = "AGENTS.md"\nheading_path = ["B"]\n'
        'constraints = { x = "9", y = "8" }\n', encoding="utf-8")
    report = json.loads(compile_repository(root, _task()).report)
    conflicts = [d for d in report["diagnostics"] if d["code"] == "STRUCTURED_CONFLICT"]
    assert {d["details"]["key"] for d in conflicts} == {"x", "y"}
    assert len(conflicts) == 2
    for d in conflicts:
        refs = d["details"]["config_refs"]
        assert {r["config_path"] for r in refs} == {".contextforge.toml"}
        assert sorted(r["config_ref"] for r in refs) == ["rules[1]", "rules[2]"]
    assert report["summary"]["warning_count"] == sum(
        1 for d in report["diagnostics"] if d["severity"] == "warning")


def test_one_key_over_many_common_paths_is_one_conflict(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    (root / "AGENTS.md").write_text("# A\nA rule.\n# B\nB rule.\n", encoding="utf-8")
    (root / ".contextforge.toml").write_text(
        'schema_version = 1\n'
        '[[rules]]\nsource = "AGENTS.md"\nheading_path = ["A"]\nconstraints = { k = "one" }\n'
        '[[rules]]\nsource = "AGENTS.md"\nheading_path = ["B"]\nconstraints = { k = "two" }\n',
        encoding="utf-8")
    report = json.loads(compile_repository(
        root, _task(changed=("src/a.py", "src/b.py", "src/c.py"))).report)
    conflicts = [d for d in report["diagnostics"] if d["code"] == "STRUCTURED_CONFLICT"]
    assert len(conflicts) == 1
    assert len({tuple(sorted(d["rule_ids"])) for d in conflicts}) == 1

