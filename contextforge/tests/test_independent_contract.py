"""Fresh contract checks with a separately implemented renderer and greedy oracle.

These are deterministic synthetic tests, not human annotations or agent-quality
measurements. The oracle intentionally does not call production rendering,
classification, or byte-cost helpers.
"""

from __future__ import annotations

from itertools import groupby
import random

import pytest

from contextforge.models import (
    CheckResult, Rule, RulePolicy, RuleState, ScopeStatus, ScopedRule,
    SourceRef, TaskSpec, TaskType,
)
from contextforge.render import render_bundle
from contextforge.selector import select_rules


def _key(rule):
    return rule.source.path, rule.source.start_line, rule.id


def _oracle_render(rules):
    """Implement the published wrapper grammar, not the optimized size identity."""
    text = "# ContextForge bundle\n\nSources are repository-relative; raw rule excerpts follow.\n\n"
    for rule in sorted(rules, key=_key):
        longest = {"`": 0, "~": 0}
        for char, run in groupby(rule.text):
            if char in longest:
                longest[char] = max(longest[char], sum(1 for _ in run))
        fence = "`" * max(3, longest["`"] + 1)
        if longest["~"] >= len(fence):
            fence = "~" * max(3, longest["~"] + 1)
        source = rule.source
        text += (
            "## Rule " + rule.id + "\n\n"
            + "Source: " + source.path + ":" + str(source.start_line)
            + "-" + str(source.end_line) + "\n\n"
            + fence + "markdown\n" + rule.text
            + ("" if rule.text.endswith("\n") else "\n")
            + fence + "\n\n"
        )
    return text.encode("utf-8")


def _oracle(scoped, task, checks):
    """Reference contract for supported cases without optional path filters."""
    required, optional, states = [], [], {}
    for item in scoped:
        rule, policy = item.rule, item.policy
        assert not policy.paths, "Path-filter tests use explicit expectations below."
        if item.scope_status is ScopeStatus.UNKNOWN:
            required.append(rule)
            states[rule.id] = RuleState.NEEDS_REVIEW
        elif item.scope_status is ScopeStatus.NOT_MATCHED:
            states[rule.id] = RuleState.OUT_OF_SCOPE
        elif not policy.optional:
            required.append(rule)
            states[rule.id] = (RuleState.NEEDS_REVIEW if rule.id in checks.protected_rule_ids
                               else RuleState.INCLUDED_REQUIRED)
        elif policy.task_types and task.task_type.value not in policy.task_types:
            states[rule.id] = RuleState.EXCLUDED_OPTIONAL
        elif rule.id in checks.protected_rule_ids:
            required.append(rule)
            states[rule.id] = RuleState.NEEDS_REVIEW
        else:
            optional.append(item)
    required_size = len(_oracle_render(required))
    kept = list(required)
    for item in sorted(optional, key=lambda x: (-x.policy.priority, *_key(x.rule))):
        if required_size <= task.budget and len(_oracle_render(kept + [item.rule])) <= task.budget:
            kept.append(item.rule)
            states[item.rule.id] = RuleState.INCLUDED_OPTIONAL
        else:
            states[item.rule.id] = RuleState.EXCLUDED_OPTIONAL
    return tuple(sorted(kept, key=_key)), states, required_size


def _rule(index, text):
    return Rule(
        id=f"rule-{index:03d}",
        source=SourceRef(f"instructions/{index % 4}.instructions.md", index + 1, index + 3),
        heading_path=(f"Heading {index}",), text=text,
        source_kind="instructions", scope_spec="**", parse_uncertain=False,
    )


@pytest.mark.parametrize("seed", range(50))
def test_seeded_selection_matches_independent_full_render_oracle(seed):
    rng = random.Random(seed)
    pieces = ["a", "é", "中文", "👩‍💻", "```", "~~~~~~", "\n## Rule decoy\n", "\n"]
    scoped = []
    for index in range(24):
        body = "".join(rng.choice(pieces) for _ in range(rng.randrange(1, 40)))
        status = rng.choice([ScopeStatus.MATCHED] * 4 + [ScopeStatus.UNKNOWN, ScopeStatus.NOT_MATCHED])
        policy = RulePolicy(
            optional=bool(rng.randrange(4)), priority=rng.randrange(-3, 8),
            task_types=rng.choice([(), ("fix",), ("docs",)]),
        )
        scoped.append(ScopedRule(_rule(index, body), policy, status,
                                  ("src/main.py",) if status is ScopeStatus.MATCHED else ()))
    checks = CheckResult((), frozenset(item.rule.id for item in scoped if rng.randrange(6) == 0))
    probe = TaskSpec(TaskType.FIX, ("src/main.py",), 100_000)
    _, _, required_size = _oracle(scoped, probe, checks)
    full_size = len(_oracle_render([item.rule for item in scoped]))
    budgets = {0, required_size - 1, required_size, full_size,
               rng.randrange(full_size + 1), required_size + rng.randrange(1, 600)}
    for budget in sorted(budgets):
        task = TaskSpec(TaskType.FIX, probe.changed_files, budget)
        expected, states, expected_required_size = _oracle(scoped, task, checks)
        actual = select_rules(tuple(scoped), task, checks)
        assert tuple(r.id for r in actual.included_rules) == tuple(r.id for r in expected)
        assert {d.rule.id: d.state for d in actual.decisions} == states
        assert len(actual.decisions) == len(scoped)
        assert render_bundle(actual.included_rules) == _oracle_render(expected)
        assert actual.bundle_bytes == len(_oracle_render(expected))
        assert actual.required_bundle_bytes == expected_required_size
        assert actual.overflow_bytes == max(0, actual.bundle_bytes - budget)
        if expected_required_size <= budget:
            assert actual.bundle_bytes <= budget
        else:
            assert not any(d.state is RuleState.INCLUDED_OPTIONAL for d in actual.decisions)
        protected = {item.rule.id for item in scoped
                     if item.scope_status is ScopeStatus.UNKNOWN
                     or (item.scope_status is ScopeStatus.MATCHED and not item.policy.optional)}
        assert protected <= {rule.id for rule in actual.included_rules}
        shuffled = list(scoped)
        rng.shuffle(shuffled)
        other = select_rules(tuple(shuffled), task, checks)
        assert other.included_rules == actual.included_rules
        assert {d.rule.id: d for d in other.decisions} == {d.rule.id: d for d in actual.decisions}


def test_unicode_and_embedded_wrapper_have_literal_known_rendering():
    rule = _rule(0, "中é👩‍💻\n```\n## Rule decoy\n~~~~~~")
    expected = (
        "# ContextForge bundle\n\nSources are repository-relative; raw rule excerpts follow.\n\n"
        "## Rule rule-000\n\nSource: instructions/0.instructions.md:1-3\n\n"
        "~~~~~~~markdown\n中é👩‍💻\n```\n## Rule decoy\n~~~~~~\n~~~~~~~\n\n"
    ).encode("utf-8")
    assert render_bundle((rule,)) == expected
    scoped = ScopedRule(rule, RulePolicy(optional=True), ScopeStatus.MATCHED, ("src/main.py",))
    task = TaskSpec(TaskType.FIX, ("src/main.py",), len(expected))
    exact = select_rules((scoped,), task, CheckResult((), frozenset()))
    short = select_rules((scoped,), TaskSpec(TaskType.FIX, task.changed_files, len(expected) - 1),
                         CheckResult((), frozenset()))
    assert exact.included_rules == (rule,)
    assert exact.bundle_bytes == len(expected)
    assert short.included_rules == ()
    assert len(expected) > len(expected.decode("utf-8"))


def test_unknown_scope_cannot_be_removed_by_optional_filter_or_zero_budget():
    rule = _rule(0, "Must retain uncertain guidance.")
    scoped = ScopedRule(rule, RulePolicy(optional=True, task_types=("docs",), paths=("docs/**",)),
                        ScopeStatus.UNKNOWN, (), ("applyto_unknown",))
    result = select_rules((scoped,), TaskSpec(TaskType.FIX, ("src/main.py",), 0),
                          CheckResult((), frozenset()))
    assert result.included_rules == (rule,)
    assert result.decisions[0].state is RuleState.NEEDS_REVIEW
    assert result.overflow_bytes == len(_oracle_render((rule,)))


def test_effective_files_do_not_overclaim_optional_path_intersection():
    rule = _rule(0, "Python-only optional detail.")
    scoped = ScopedRule(rule, RulePolicy(optional=True, paths=("src/**",)), ScopeStatus.MATCHED,
                        ("src/main.py", "docs/readme.md"))
    task = TaskSpec(TaskType.FIX, ("src/main.py", "docs/readme.md"), 10000)
    result = select_rules((scoped,), task, CheckResult((), frozenset()))
    assert result.decisions[0].included
    # Keep the source-scope field backwards compatible and expose the narrower
    # optional filter explicitly, so the report is not misread as broad applicability.
    assert result.decisions[0].matched_files == task.changed_files
    assert result.decisions[0].effective_files == ("src/main.py",)
