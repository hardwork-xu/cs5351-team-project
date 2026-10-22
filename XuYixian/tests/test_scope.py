"""Glob subset, conservative scope and optional relevance (T3).
Matrix A11, A12, A13, A15, A16 and glob semantics.
"""

import pytest

from contextforge.models import (
    CandidateKind, Rule, RulePolicy, ScopedRule, ScopeStatus, SourceRef, TaskSpec, TaskType,
)
from contextforge.scope import classify_candidate, glob_match, resolve_scope


def _rule(path="AGENTS.md", kind="agents", spec=None, uncertain=False, global_agents=None):
    if global_agents is None:
        global_agents = path == "AGENTS.md"
    return Rule(
        id=path + "|0|0", source=SourceRef(path, 1, 2), heading_path=(), text="x\n",
        source_kind=kind, scope_spec=spec, parse_uncertain=uncertain, is_global_agents=global_agents,
    )


@pytest.mark.parametrize("pattern,path,want", [
    ("**/*.py", "app.py", "matched"),
    ("**/*.py", "src/app.py", "matched"),
    ("src/**/*.py", "src/app.py", "matched"),
    ("src/**/*.py", "src/a/app.py", "matched"),
    ("*.py", "src/app.py", "not_matched"),
    ("src/*", "src/a/b.py", "not_matched"),
    ("src/*", "src/a.py", "matched"),
    ("docs/README.md", "docs/README.md", "matched"),
    ("src/{a,b}/**", "src/a/x.py", "unknown"),
    ("a[bc].py", "ab.py", "unknown"),
    ("!x.py", "x.py", "unknown"),
])
def test_glob_subset(pattern, path, want):
    assert glob_match(pattern, path) == want


def _scoped(scope_status, matched, policy=None, rule=None, reasons=()):
    return ScopedRule(rule or _rule(), policy or RulePolicy(), scope_status, matched, reasons)


def _task(files, ttype=TaskType.FIX):
    return TaskSpec(task_type=ttype, changed_files=tuple(files), budget=4096)


def test_unsupported_apply_to_is_unknown():
    r = _rule(path=".github/instructions/r.instructions.md", kind="instructions", spec="src/{a,b}/**")
    scoped = resolve_scope((r,), _task(["src/c/app.py"]), {})[0]
    assert scoped.scope_status is ScopeStatus.UNKNOWN


def test_nested_and_root_coexist_and_unrelated_is_out_of_scope():
    root = _rule("AGENTS.md")
    nested = _rule("src/auth/AGENTS.md", global_agents=False)
    task = _task(["src/auth/login.py", "src/ui/button.py"])
    scoped = {s.rule.source.path: s for s in resolve_scope((root, nested), task, {})}
    assert classify_candidate(scoped["AGENTS.md"], task).kind is CandidateKind.REQUIRED
    assert classify_candidate(scoped["src/auth/AGENTS.md"], task).kind is CandidateKind.REQUIRED
    # nested unrelated dir -> out_of_scope
    other = _rule("src/db/AGENTS.md", global_agents=False)
    s2 = resolve_scope((other,), task, {})[0]
    assert s2.scope_status is ScopeStatus.NOT_MATCHED
    assert classify_candidate(s2, task).kind is CandidateKind.OUT_OF_SCOPE


def test_empty_changed_files_keeps_global_and_protects_path_dependent():
    root = _rule("AGENTS.md")
    nested = _rule("src/auth/AGENTS.md", global_agents=False)
    instr = _rule(".github/instructions/t.instructions.md", kind="instructions", spec="**")
    task = _task([])
    scoped = {s.rule.source.path: s for s in resolve_scope((root, nested, instr), task, {})}
    assert classify_candidate(scoped["AGENTS.md"], task).kind is CandidateKind.REQUIRED
    assert classify_candidate(scoped["src/auth/AGENTS.md"], task).kind is CandidateKind.NEEDS_REVIEW
    assert classify_candidate(scoped[".github/instructions/t.instructions.md"], task).kind is CandidateKind.NEEDS_REVIEW


def test_required_never_dropped_by_task():
    r = _rule()
    pol = RulePolicy(optional=False, task_types=("feature",))
    scoped = _scoped(ScopeStatus.MATCHED, ("app.py",), policy=pol, rule=r)
    elig = classify_candidate(scoped, _task(["app.py"], TaskType.FIX))
    assert elig.kind is CandidateKind.REQUIRED  # filter ignored for required


def test_optional_task_mismatch_excludes():
    r = _rule()
    pol = RulePolicy(optional=True, task_types=("feature", "refactor"))
    scoped = _scoped(ScopeStatus.MATCHED, ("src/ui/x.py",), policy=pol, rule=r)
    elig = classify_candidate(scoped, _task(["src/ui/x.py"], TaskType.FIX))
    assert elig.kind is CandidateKind.EXCLUDED_OPTIONAL
    assert "optional_task_mismatch" in elig.reason_codes


def test_optional_path_filter_effective_files():
    r = _rule()
    pol = RulePolicy(optional=True, paths=["src/ui/**"])
    scoped = _scoped(ScopeStatus.MATCHED, ("src/ui/a.py", "src/core/b.py"), policy=pol, rule=r)
    elig = classify_candidate(scoped, _task(["src/ui/a.py", "src/core/b.py"]))
    assert elig.kind is CandidateKind.OPTIONAL
    assert elig.effective_files == ("src/ui/a.py",)


def test_unknown_beats_optional_task_relevance():
    r = _rule(uncertain=True)
    pol = RulePolicy(optional=True, task_types=("feature",))
    scoped = _scoped(ScopeStatus.UNKNOWN, (), policy=pol, rule=r)
    elig = classify_candidate(scoped, _task(["app.py"], TaskType.FIX))
    assert elig.kind is CandidateKind.NEEDS_REVIEW


def test_global_optional_with_paths_empty_changed_is_needs_review():
    r = _rule("AGENTS.md")
    pol = RulePolicy(optional=True, paths=["src/ui/**"])
    scoped = _scoped(ScopeStatus.MATCHED, (), policy=pol, rule=r)
    elig = classify_candidate(scoped, _task([]))
    assert elig.kind is CandidateKind.NEEDS_REVIEW

