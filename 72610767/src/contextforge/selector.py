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
    RuleCandidate,
    RuleDecision,
    RuleState,
    ScopedRule,
    SelectionResult,
    TaskSpec,
)
from .render import render_bundle, rendered_rule_bytes
from .scope import classify_candidates


def _sort_key(rule: Rule):
    return (rule.source.path, rule.source.start_line, rule.id)


def _decision(
    candidate: RuleCandidate, state: RuleState, reasons: tuple[str, ...] = (),
) -> RuleDecision:
    scoped = candidate.scoped
    included = state not in (RuleState.EXCLUDED_OPTIONAL, RuleState.OUT_OF_SCOPE)
    return RuleDecision(
        rule=scoped.rule,
        state=state,
        included=included,
        reason_codes=reasons,
        matched_files=tuple(scoped.matched_files) if included else (),
        priority=scoped.policy.priority,
        effective_files=candidate.eligibility.effective_files,
    )


def select_rules(
    scoped_rules: tuple[ScopedRule, ...],
    task: TaskSpec,
    checks: CheckResult,
) -> SelectionResult:
    return select_candidates(classify_candidates(scoped_rules, task), task, checks)


def select_candidates(
    candidates: tuple[RuleCandidate, ...],
    task: TaskSpec,
    checks: CheckResult,
) -> SelectionResult:
    """Apply diagnostic protection and budget decisions to preclassified candidates."""
    required: list[RuleDecision] = []
    optional: list[RuleCandidate] = []
    excluded: list[RuleDecision] = []

    for candidate in candidates:
        eligibility = candidate.eligibility
        kind = eligibility.kind
        reasons = eligibility.reason_codes
        if kind is CandidateKind.OUT_OF_SCOPE:
            excluded.append(_decision(candidate, RuleState.OUT_OF_SCOPE, reasons))
        elif kind is CandidateKind.EXCLUDED_OPTIONAL:
            excluded.append(_decision(candidate, RuleState.EXCLUDED_OPTIONAL, reasons))
        elif kind is CandidateKind.NEEDS_REVIEW:
            required.append(_decision(candidate, RuleState.NEEDS_REVIEW, reasons))
        elif candidate.scoped.rule.id in checks.protected_rule_ids:
            reason_codes = reasons + ("protected_check",)
            required.append(_decision(candidate, RuleState.NEEDS_REVIEW, reason_codes))
        elif kind is CandidateKind.REQUIRED:
            required.append(_decision(candidate, RuleState.INCLUDED_REQUIRED, reasons))
        else:
            optional.append(candidate)

    required_rules = tuple(decision.rule for decision in required)
    required_bundle_bytes = len(render_bundle(required_rules))
    bundle_bytes = required_bundle_bytes
    overflow_bytes = max(0, required_bundle_bytes - task.budget)
    selected: list[RuleDecision] = []
    if overflow_bytes:
        for candidate in optional:
            excluded.append(
                _decision(candidate, RuleState.EXCLUDED_OPTIONAL, ("optional_skipped_required_overflow",))
            )
    else:
        optional.sort(
            key=lambda candidate: (-candidate.scoped.policy.priority, _sort_key(candidate.scoped.rule))
        )
        for candidate in optional:
            cost = rendered_rule_bytes(candidate.scoped.rule)
            if bundle_bytes + cost <= task.budget:
                bundle_bytes += cost
                selected.append(_decision(candidate, RuleState.INCLUDED_OPTIONAL))
            else:
                excluded.append(
                    _decision(candidate, RuleState.EXCLUDED_OPTIONAL, ("optional_budget_exceeded",))
                )

    included = required + selected
    return SelectionResult(
        decisions=tuple(included + excluded),
        included_rules=tuple(sorted((decision.rule for decision in included), key=_sort_key)),
        bundle_bytes=bundle_bytes,
        required_bundle_bytes=required_bundle_bytes,
        overflow_bytes=overflow_bytes,
        budget=task.budget,
        budget_unit=task.budget_unit,
    )
