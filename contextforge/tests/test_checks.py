"""Reference existence and structured-constraint checks (T5).
Matrix A08 (def), A20, A21, A22, A23, A24, A25, A26.
"""

from contextforge.checks import check_rules
from contextforge.config import bind_config, load_config
from contextforge.models import (
    Rule, RulePolicy, ScopedRule, ScopeStatus, Severity, SourceRef, TaskSpec, TaskType,
)
from contextforge.readers import read_rules
from contextforge.scope import resolve_scope


def _task(files=("src/app.py",)):
    return TaskSpec(task_type=TaskType.FIX, changed_files=tuple(files), budget=4096)


def _run(tmp_path, body, files=("src/app.py",)):
    (tmp_path / "AGENTS.md").write_text(body, encoding="utf-8")
    read = read_rules(tmp_path)
    policies = bind_config(read.rules, load_config(tmp_path, None))
    scoped = resolve_scope(read.rules, _task(files), policies)
    return read, scoped, check_rules(scoped, tmp_path, _task(files))


def _codes(cr):
    return {d.code for d in cr.diagnostics}


def test_missing_link_is_warning_with_source(tmp_path):
    read, scoped, cr = _run(tmp_path, "# Rules\nRead [tests](docs/missing.md).\n")
    warning = next(d for d in cr.diagnostics if d.code == "REFERENCE_MISSING")
    assert warning.severity is Severity.WARNING
    assert warning.source_refs[0].path == "AGENTS.md"
    assert read.rules[0].id in cr.protected_rule_ids


def test_existing_relative_link_not_reported_missing(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "testing.md").write_text("x\n", encoding="utf-8")
    read, scoped, cr = _run(tmp_path, "# Rules\nSee [testing](docs/testing.md).\n")
    assert "REFERENCE_MISSING" not in _codes(cr)
    assert "REFERENCE_OK" in _codes(cr)
    assert cr.protected_rule_ids == frozenset()


def test_remote_and_anchor_are_info_only(tmp_path):
    read, scoped, cr = _run(
        tmp_path, "# Rules\n[a](https://example.com/x) and [b](#anchor)\n"
    )
    codes = _codes(cr)
    assert "REMOTE_REFERENCE_UNCHECKED" in codes
    assert "ANCHOR_NOT_CHECKED" in codes
    assert all(d.severity is Severity.INFO for d in cr.diagnostics)
    assert cr.protected_rule_ids == frozenset()


def test_code_pseudo_link_ignored_but_image_checked(tmp_path):
    body = "# Rules\n```\n[a](not/a/real.md)\n```\n![i](docs/missing.png)\n"
    read, scoped, cr = _run(tmp_path, body)
    missing = [d for d in cr.diagnostics if d.code == "REFERENCE_MISSING"]
    # only the image (in prose) should be flagged, not the fenced pseudo-link
    assert len(missing) == 1
    assert missing[0].details["resolved_target"].endswith("docs/missing.png")


def _grule(rid, path="AGENTS.md", start=1, end=2):
    return Rule(id=rid, source=SourceRef(path, start, end), heading_path=(), text="x\n",
                source_kind="agents", scope_spec=None, parse_uncertain=False, is_global_agents=True)


def test_structured_conflict_both_required_and_protected():
    a = _grule("a", start=1, end=2)
    b = _grule("b", start=5, end=6)
    pa = RulePolicy(constraints=(("test.runner", "pytest"),))
    pb = RulePolicy(constraints=(("test.runner", "unittest"),))
    sa = ScopedRule(a, pa, ScopeStatus.MATCHED, ())
    sb = ScopedRule(b, pb, ScopeStatus.MATCHED, ())
    cr = check_rules((sa, sb), None, _task([]))
    conflict = next(d for d in cr.diagnostics if d.code == "STRUCTURED_CONFLICT")
    assert set(conflict.rule_ids) == {"a", "b"}
    assert cr.protected_rule_ids == frozenset({"a", "b"})


def test_same_value_or_disjoint_is_not_conflict():
    a = ScopedRule(_grule("a"), RulePolicy(constraints=(("k", "v"),)), ScopeStatus.MATCHED, ("src/x.py",))
    b = ScopedRule(_grule("b", start=5, end=6), RulePolicy(constraints=(("k", "v"),)),
                   ScopeStatus.MATCHED, ("src/x.py",))
    cr = check_rules((a, b), None, _task(["src/x.py"]))
    assert "STRUCTURED_CONFLICT" not in _codes(cr)


def test_unknown_scope_constraint_is_undecided_not_conflict():
    a = _grule("a")
    b = Rule(id="b", source=SourceRef("AGENTS.md", 5, 6), heading_path=(), text="y\n",
             source_kind="agents", scope_spec=None, parse_uncertain=True, is_global_agents=False)
    sa = ScopedRule(a, RulePolicy(constraints=(("k", "v1"),)), ScopeStatus.MATCHED, ("x.py",))
    sb = ScopedRule(b, RulePolicy(constraints=(("k", "v2"),)), ScopeStatus.UNKNOWN, ("x.py",))
    cr = check_rules((sa, sb), None, _task(["x.py"]))
    codes = _codes(cr)
    assert "CONSTRAINT_SCOPE_UNKNOWN" in codes
    assert "STRUCTURED_CONFLICT" not in codes

