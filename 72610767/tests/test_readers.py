"""Two input formats, Markdown slicing, source line numbers (T2).
Covers matrix A01, A02, A04, A05, A06, A07, A09.
"""

from contextforge.models import Severity
from contextforge.readers import read_rules


def _instructions_dir(tmp):
    d = tmp / ".github" / "instructions"
    d.mkdir(parents=True)
    return d


def test_agents_nested_and_root_both_kept(tmp_path):
    (tmp_path / "AGENTS.md").write_text("# Global\nBe careful.\n", encoding="utf-8")
    nested = tmp_path / "src" / "auth"
    nested.mkdir(parents=True)
    (nested / "AGENTS.md").write_text("# Auth\nNo plaintext passwords.\n", encoding="utf-8")
    result = read_rules(tmp_path)
    paths = {r.source.path for r in result.rules}
    assert paths == {"AGENTS.md", "src/auth/AGENTS.md"}
    # line numbers are 1-based inclusive on the ORIGINAL physical lines
    assert all(r.source.start_line >= 1 for r in result.rules)


def test_frontmatter_line_numbers_are_original(tmp_path):
    folder = _instructions_dir(tmp_path)
    (folder / "python.instructions.md").write_text(
        '---\napplyTo: "**/*.py"\n---\n# Tests\nRun pytest.\n', encoding="utf-8"
    )
    rules = read_rules(tmp_path).rules
    assert len(rules) == 1
    assert rules[0].source.start_line == 4
    assert rules[0].source.end_line == 5
    assert rules[0].text == "# Tests\nRun pytest.\n"


def test_instructions_in_subdirectory_are_read(tmp_path):
    sub = tmp_path / ".github" / "instructions" / "nested"
    sub.mkdir(parents=True)
    (sub / "a.instructions.md").write_text('---\napplyTo: "src/**/*.py"\n---\n# R\nbody\n', encoding="utf-8")
    rules = read_rules(tmp_path).rules
    assert len(rules) == 1
    assert rules[0].scope_spec == "src/**/*.py"


def test_heading_stack_slices_and_reassemble(tmp_path):
    body = (
        "# Project rules\nGeneral requirements.\n"
        "## Testing\nRun tests before review.\n"
        "## UI\nUse the existing color palette.\n"
    )
    (tmp_path / "AGENTS.md").write_text(body, encoding="utf-8")
    result = read_rules(tmp_path)
    heads = [r.heading_path for r in result.rules]
    assert ("Project rules",) in heads
    assert ("Project rules", "Testing") in heads
    assert ("Project rules", "UI") in heads
    # concat in source order must equal the body
    ordered = sorted(result.rules, key=lambda r: (r.source.path, r.source.start_line))
    assert "".join(r.text for r in ordered) == body


def test_pseudo_heading_in_fence_not_split(tmp_path):
    body = "# Real\nText\n```\n# Not A Heading\n```\nTail.\n"
    (tmp_path / "AGENTS.md").write_text(body, encoding="utf-8")
    rules = read_rules(tmp_path).rules
    assert len(rules) == 1  # only "Real"
    assert rules[0].text == body


def test_setext_and_preface_blocks(tmp_path):
    body = "Intro before any heading.\n\nTitle\n=====\nBody text.\n"
    (tmp_path / "AGENTS.md").write_text(body, encoding="utf-8")
    rules = sorted(read_rules(tmp_path).rules, key=lambda r: r.source.start_line)
    assert rules[0].heading_path == ()  # preface
    assert rules[1].heading_path == ("Title",)  # setext
    assert "".join(r.text for r in rules) == body


def test_bom_crlf_chinese_and_bytes(tmp_path):
    text = "# 规则\n必须运行测试。\n"
    raw = ("﻿" + text.replace("\n", "\r\n")).encode("utf-8")  # BOM + CRLF
    (tmp_path / "AGENTS.md").write_bytes(raw)
    rules = read_rules(tmp_path).rules
    assert rules[0].text == "# 规则\n必须运行测试。\n"  # normalized to LF, BOM removed, not stripped
    fr = next(f for f in read_rules(tmp_path).files if f.path == "AGENTS.md")
    assert fr.had_bom is True and fr.newline_normalized is True
    # bytes differ from char count for Chinese content
    assert len(rules[0].text.encode("utf-8")) != len(rules[0].text)


def test_no_instruction_files_warns(tmp_path):
    (tmp_path / "README.md").write_text("not an input\n", encoding="utf-8")
    result = read_rules(tmp_path)
    assert result.rules == ()
    codes = {d.code for d in result.diagnostics}
    assert "NO_INSTRUCTION_FILES" in codes
    assert all(d.severity is Severity.WARNING for d in result.diagnostics if d.code == "NO_INSTRUCTION_FILES")


def test_blank_file_recorded_no_rule(tmp_path):
    (tmp_path / "AGENTS.md").write_text("   \n\t\n", encoding="utf-8")
    result = read_rules(tmp_path)
    assert result.rules == ()
    assert any(f.path == "AGENTS.md" for f in result.files)


def test_rule_ids_are_stable_and_text_derived(tmp_path):
    (tmp_path / "AGENTS.md").write_text("# A\nx\n", encoding="utf-8")
    a = read_rules(tmp_path).rules
    b = read_rules(tmp_path).rules
    assert [r.id for r in a] == [r.id for r in b]
    assert all(len(r.id) == 64 for r in a)  # sha256 hex

