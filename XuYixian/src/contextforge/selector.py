"""Required protection and deterministic UTF-8 byte-budget selection (T6, spec section 11.1).

The protected set R (determined required blocks + every needs_review block, including optionals
promoted by a check warning) is always rendered in full. Remaining optional candidates O are added
by a deterministic priority greedy pass using exact additive rendered-block costs. The fixed header
is charged once. Full rendering is cross-checked by the service before publication.
"""

from __future__ import annotations

from .models import (
    CandidateKind,
    CheckResult,
    Rule,
    RuleDecision,
    ScopedRule,
    SelectionResult,
    RuleState,
    TaskSpec,
)
from .render import render_bundle, rendered_rule_bytes
from .scope import classify_candidate


def _sort_key(rule: Rule):
    return (rule.source.path, rule.source.start_line, rule.id)


def select_rules(
    scoped_rules: tuple[ScopedRule, ...],
    task: TaskSpec,
    checks: CheckResult,
) -> SelectionResult:
    budget = task.budget
    protected_ids = checks.protected_rule_ids

    # Partition every rule into R (always included), O (budget candidates) or excluded.
    required: list[tuple[ScopedRule, RuleState, tuple[str, ...]]] = []
    candidates: list[ScopedRule] = []
    excluded: list[tuple[ScopedRule, RuleState, tuple[str, ...], tuple[str, ...]]] = []
    applicability: dict[str, tuple[str, ...]] = {}

    for sr in scoped_rules:
        elig = classify_candidate(sr, task)
        rid = sr.rule.id
        applicability[rid] = elig.effective_files
        if elig.kind is CandidateKind.REQUIRED:
            state = RuleState.NEEDS_REVIEW if rid in protected_ids else RuleState.INCLUDED_REQUIRED
            reason = tuple(elig.reason_codes) + (("protected_check",) if rid in protected_ids else ())
            required.append((sr, state, reason))  # type: ignore[arg-type]
        elif elig.kind is CandidateKind.NEEDS_REVIEW:
            required.append((sr, RuleState.NEEDS_REVIEW, tuple(elig.reason_codes)))  # type: ignore[arg-type]
        elif elig.kind is CandidateKind.OPTIONAL:
            if rid in protected_ids:
                # A check warning promotes the optional block above budget protection.
                required.append((sr, RuleState.NEEDS_REVIEW, tuple(elig.reason_codes) + ("protected_check",)))  # type: ignore[arg-type]
            else:
                candidates.append(sr)
        elif elig.kind is CandidateKind.EXCLUDED_OPTIONAL:
            excluded.append((sr, RuleState.EXCLUDED_OPTIONAL, tuple(elig.reason_codes), ()))  # type: ignore[arg-type]
        else:  # OUT_OF_SCOPE
            excluded.append((sr, RuleState.OUT_OF_SCOPE, ("source_scope_mismatch",), ()))  # type: ignore[arg-type]

    required_rules = [sr.rule for sr, _s, _r in required]
    required_bundle_bytes = len(render_bundle(tuple(required_rules)))

    selected: list[Rule] = []
    overflow_bytes = 0
    if required_bundle_bytes > budget:
        # Required content already exceeds the budget: keep all of it, skip every optional.
        for sr in candidates:
            excluded.append((sr, RuleState.EXCLUDED_OPTIONAL, ("optional_skipped_required_overflow",), ()))  # type: ignore[arg-type]
        overflow_bytes = required_bundle_bytes - budget
        bundle_bytes = required_bundle_bytes
    else:
        candidates.sort(
            key=lambda sr: (-sr.policy.priority, sr.rule.source.path, sr.rule.source.start_line, sr.rule.id)
        )
        bundle_bytes = required_bundle_bytes
        for sr in candidates:
            cost = rendered_rule_bytes(sr.rule)
            if bundle_bytes + cost <= budget:
                bundle_bytes += cost
                selected.append(sr.rule)
            else:
                excluded.append((sr, RuleState.EXCLUDED_OPTIONAL, ("optional_budget_exceeded",), ()))  # type: ignore[arg-type]
        overflow_bytes = max(0, bundle_bytes - budget)

    included_rules = sorted(required_rules + selected, key=_sort_key)

    decisions: list[RuleDecision] = []
    for sr, state, reason in required:
        decisions.append(RuleDecision(
            rule=sr.rule, state=state, included=True, reason_codes=reason,
            matched_files=tuple(sr.matched_files), priority=sr.policy.priority,
            effective_files=applicability[sr.rule.id],
        ))
    candidates_by_id = {sr.rule.id: sr for sr in candidates}
    for rule in selected:
        sr = candidates_by_id[rule.id]
        decisions.append(RuleDecision(
            rule=rule, state=RuleState.INCLUDED_OPTIONAL, included=True, reason_codes=(),
            matched_files=tuple(sr.matched_files), priority=sr.policy.priority,
            effective_files=applicability[rule.id],
        ))
    for sr, state, reason, _mf in excluded:
        decisions.append(RuleDecision(
            rule=sr.rule, state=state, included=False, reason_codes=reason,
            matched_files=(), priority=sr.policy.priority,
            effective_files=applicability[sr.rule.id],
        ))

    return SelectionResult(
        decisions=tuple(decisions),
        included_rules=tuple(included_rules),
        bundle_bytes=bundle_bytes,
        required_bundle_bytes=required_bundle_bytes,
        overflow_bytes=overflow_bytes,
        budget=budget,
        budget_unit=task.budget_unit,
    )
