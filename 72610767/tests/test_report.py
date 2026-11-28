"""Rendering, report construction and paired publishing (T4).
Matrix A33, A34 basics, A41, A42.
"""

import json
import re

import pytest

from contextforge.errors import ContextForgeError
from contextforge.models import (
    Config, Diagnostic, FileRecord, ReadResult, Rule, RuleDecision, RuleState,
    ScopedRule, SelectionResult, Severity, SourceRef, TaskSpec, TaskType,
)
from contextforge.output import BUNDLE_NAME, REPORT_NAME, write_outputs
from contextforge.readers import read_rules
from contextforge.render import BUNDLE_HEADER, render_bundle
from contextforge.report import render_report


def _rule(path="AGENTS.md", start=1, end=2, text="# R\nbody\n", rid=None):
    return Rule(
        id=rid or f"{path}:{start}", source=SourceRef(path, start, end), heading_path=("R",),
        text=text, source_kind="agents", scope_spec=None, parse_uncertain=False, is_global_agents=path == "AGENTS.md",
    )


def test_render_bundle_header_and_source_line():
    r = _rule()
    out = render_bundle([r])
    assert out.decode("utf-8").startswith(BUNDLE_HEADER)
    assert f"Source: AGENTS.md:1-2\n".encode() in out
    assert len(out) == len(render_bundle([r]))  # deterministic


def test_raw_fence_cannot_close_outer_excerpt(tmp_path):
    body = "# Rules\n````python\n# not a section\n````\n"
    (tmp_path / "AGENTS.md").write_text(body, encoding="utf-8")
    result = render_bundle(read_rules(tmp_path).rules)
    assert body.encode("utf-8") in result
    assert b"`````markdown\n" in result


def test_products_have_no_abspath_or_timestamp(tmp_path):
    (tmp_path / "AGENTS.md").write_text("# R\nkeep\n", encoding="utf-8")
    rules = read_rules(tmp_path).rules
    bundle = render_bundle(rules).decode("utf-8")
    assert str(tmp_path).replace("\\", "/") not in bundle
    # no windows drive letters, no ISO timestamps
    assert not re.search(r"[A-Za-z]:\\", bundle)
    assert not re.search(r"\d{4}-\d{2}-\d{2}T", bundle)


def _make_selection(rules, budget, overflow=0):
    decisions = tuple(
        RuleDecision(rule=r, state=RuleState.INCLUDED_REQUIRED, included=True,
                     reason_codes=(), matched_files=("app.py",), priority=0)
        for r in rules
    )
    bundle_bytes = len(render_bundle(rules))
    return SelectionResult(
        decisions=decisions, included_rules=tuple(rules), bundle_bytes=bundle_bytes,
        required_bundle_bytes=bundle_bytes, overflow_bytes=overflow, budget=budget, budget_unit="bytes",
    )


def _read_result(rules):
    files = (FileRecord("AGENTS.md", "0" * 64, "utf-8", False, False, 10),)
    return ReadResult(rules=rules, files=files, diagnostics=(), discovery_policy=("excluded_dirs:.git",))


def _task():
    return TaskSpec(task_type=TaskType.FIX, changed_files=("app.py",), budget=4096)


def _config():
    return Config(present=False, rel_path=None, raw_sha256=None, schema_version=1, overrides=())


def test_render_report_cross_check_counts():
    rules = (_rule(),)
    sel = _make_selection(rules, budget=4096)
    diags = (Diagnostic("X", Severity.WARNING, "warn", (SourceRef("AGENTS.md", 1, 2),), ("x",), None),)
    report = json.loads(render_report(_task(), _read_result(rules), _config(), sel, diags).decode("utf-8"))
    assert report["status"] == "needs_review"
    assert report["budget"]["bundle_bytes"] == sel.bundle_bytes
    assert report["summary"]["states"]["included_required"] == 1
    assert report["summary"]["rules_total"] == 1
    assert report["summary"]["warning_count"] == 1
    assert report["rules"][0]["included"] is True
    assert report["diagnostics"][0]["code"] == "X"


def test_render_report_overflow_status():
    rules = (_rule(),)
    sel = _make_selection(rules, budget=1, overflow=99)
    report = json.loads(render_report(_task(), _read_result(rules), _config(), sel, ()).decode("utf-8"))
    assert report["status"] == "overflow"
    assert report["budget"]["within_budget"] is False


def test_render_report_is_stable_json(tmp_path):
    (tmp_path / "AGENTS.md").write_text("# R\n中文 body\n", encoding="utf-8")
    rules = read_rules(tmp_path).rules
    a = render_report(_task(), _read_result(rules), _config(), _make_selection(rules, 4096), ())
    b = render_report(_task(), _read_result(rules), _config(), _make_selection(rules, 4096), ())
    assert a == b
    assert a.endswith(b"\n")


def test_output_publishes_pair(tmp_path):
    out = tmp_path / "run1"
    write_outputs(out, b"BUNDLE", b"REPORT")
    assert (out / BUNDLE_NAME).read_bytes() == b"BUNDLE"
    assert (out / REPORT_NAME).read_bytes() == b"REPORT"


def test_existing_output_is_never_overwritten(tmp_path):
    out = tmp_path / "old"
    out.mkdir()
    sentinel = out / BUNDLE_NAME
    sentinel.write_bytes(b"KEEP")
    with pytest.raises(ContextForgeError):
        write_outputs(out, b"new", b"{}\n")
    assert sentinel.read_bytes() == b"KEEP"


def test_second_file_write_failure_publishes_nothing(tmp_path, monkeypatch):
    import contextforge.output as output_mod

    calls = {"n": 0}
    original = output_mod._write_files

    def flaky(tmp, bundle, report):
        calls["n"] += 1
        (tmp / BUNDLE_NAME).write_bytes(bundle)
        raise OSError("disk full on second file")

    monkeypatch.setattr(output_mod, "_write_files", flaky)
    out = tmp_path / "run2"
    with pytest.raises(ContextForgeError):
        write_outputs(out, b"BUNDLE", b"REPORT")
    assert not out.exists()
    # no leftover temp dirs in the parent
    assert [p.name for p in tmp_path.iterdir()] == []

