"""Conservative scope resolution and the supported glob subset (T3, spec section 7).

Scope status is matched / not_matched / unknown. Unknown (unsupported glob, empty changed list for a
path-dependent rule, or a degraded/uncertain parse) is always treated as protected and kept.
"""

from __future__ import annotations

import posixpath

from .models import (
    CandidateEligibility,
    CandidateKind,
    Rule,
    RuleCandidate,
    RulePolicy,
    ScopedRule,
    ScopeStatus,
    TaskSpec,
)
from .paths import is_within_dir

# Characters that take the pattern outside the documented subset. ``@(...)`` extglobs in particular
# must be reported as unknown instead of being matched literally (spec 7.2 / A12).
_UNSUPPORTED_CHARS = set("[]{}!\\@()")


def pattern_supported(pattern: str) -> bool:
    """Single source of truth for the supported glob subset.

    Callers decide what an unsupported pattern means: input frontmatter degrades to ``unknown``
    scope, while a user configuration value is a fatal configuration error.
    """
    if not isinstance(pattern, str) or pattern.strip() == "":
        return False
    if any(c in _UNSUPPORTED_CHARS for c in pattern):
        return False
    for seg in pattern.split("/"):
        if "**" in seg and seg != "**":
            return False
    return True


def _pattern_supported(pattern: str) -> bool:
    return pattern_supported(pattern)


def _match_segment(pattern_seg: str, path_seg: str) -> bool:
    """Match one segment in polynomial time, without regex backtracking.

    A row records which path prefixes a pattern prefix matches. This also avoids
    catastrophic backtracking for valid patterns such as ``*a*a*a*...b``.
    """
    previous = [True] + [False] * len(path_seg)
    for ch in pattern_seg:
        current = [False] * (len(path_seg) + 1)
        if ch == "*":
            current[0] = previous[0]
            for j in range(1, len(current)):
                current[j] = previous[j] or current[j - 1]
        else:
            for j in range(1, len(current)):
                current[j] = previous[j - 1] and (ch == "?" or ch == path_seg[j - 1])
        previous = current
    return previous[-1]


def _match_segs(psegs, fsegs, i, j) -> bool:
    """Iterative prefix DP; ``**`` consumes zero or more complete segments.

    O(pattern segments * path segments) states, rather than recursively trying
    every partition of the path between repeated ``**`` patterns.
    """
    segments = fsegs[j:]
    previous = [True] + [False] * len(segments)
    for pattern in psegs[i:]:
        current = [False] * (len(segments) + 1)
        if pattern == "**":
            current[0] = previous[0]
            for k in range(1, len(current)):
                current[k] = previous[k] or current[k - 1]
        else:
            for k in range(1, len(current)):
                current[k] = previous[k - 1] and _match_segment(pattern, segments[k - 1])
        previous = current
    return previous[-1]


def glob_match(pattern: str, path: str) -> str:
    """Return 'matched' | 'not_matched' | 'unknown' for one pattern against one normalized path."""
    if not _pattern_supported(pattern):
        return "unknown"
    psegs = [s for s in pattern.split("/") if s != ""]
    fsegs = [s for s in path.split("/") if s != ""]
    return "matched" if _match_segs(psegs, fsegs, 0, 0) else "not_matched"


def match_any(patterns, path: str) -> str:
    """OR over patterns. Any unsupported pattern makes the whole set unknown (spec 7.2)."""
    supported = True
    any_match = False
    for pat in patterns:
        st = glob_match(pat, path)
        if st == "unknown":
            supported = False
        elif st == "matched":
            any_match = True
    if not supported:
        return "unknown"
    return "matched" if any_match else "not_matched"


def _applyto_patterns(scope_spec: str) -> list[str]:
    return [p.strip() for p in scope_spec.split(",")]


def _source_scope(rule: Rule, changed: tuple[str, ...]) -> tuple[ScopeStatus, tuple[str, ...], tuple[str, ...]]:
    if rule.parse_uncertain:
        return ScopeStatus.UNKNOWN, changed, ("parse_uncertain",)

    if rule.source_kind == "agents":
        if rule.is_global_agents:
            # Root AGENTS is global; it always applies regardless of the changed list.
            return ScopeStatus.MATCHED, changed, ()
        d = posixpath.dirname(rule.source.path)
        if not changed:
            return ScopeStatus.UNKNOWN, (), ("empty_changed_files",)
        within = tuple(f for f in changed if is_within_dir(f, d))
        if within:
            return ScopeStatus.MATCHED, within, ()
        return ScopeStatus.NOT_MATCHED, (), ("source_scope_mismatch",)

    # instructions
    if not changed:
        return ScopeStatus.UNKNOWN, (), ("empty_changed_files",)
    if rule.scope_spec is None:
        return ScopeStatus.UNKNOWN, changed, ("no_applyto",)
    patterns = _applyto_patterns(rule.scope_spec)
    matched = []
    any_unknown = False
    for f in changed:
        st = match_any(patterns, f)
        if st == "unknown":
            any_unknown = True
        elif st == "matched":
            matched.append(f)
    if any_unknown:
        return ScopeStatus.UNKNOWN, changed, ("applyto_unknown",)
    if matched:
        return ScopeStatus.MATCHED, tuple(matched), ()
    return ScopeStatus.NOT_MATCHED, (), ("source_scope_mismatch",)


def resolve_scope(rules: tuple[Rule, ...], task: TaskSpec,
                  policies: dict[str, RulePolicy]) -> tuple[ScopedRule, ...]:
    changed = task.changed_files
    out = []
    for rule in rules:
        policy = policies.get(rule.id, RulePolicy())
        status, matched, reasons = _source_scope(rule, changed)
        out.append(ScopedRule(rule, policy, status, matched, reasons))
    return tuple(out)


def _falls_under(paths: tuple[str, ...], file: str) -> tuple[str, bool]:
    """Return (status, undecidable). status 'matched'/'not_matched'; undecidable True if any glob unknown."""
    undecidable = False
    matched = False
    for p in paths:
        st = glob_match(p, file)
        if st == "unknown":
            undecidable = True
        elif st == "matched":
            matched = True
    return ("matched" if matched else "not_matched"), undecidable


def classify_candidate(scoped_rule: ScopedRule, task: TaskSpec) -> CandidateEligibility:
    rule = scoped_rule.rule
    policy = scoped_rule.policy
    changed = task.changed_files
    matched = scoped_rule.matched_files

    # 1. Unknown / uncertain protects ahead of any filter (H06).
    if scoped_rule.scope_status is ScopeStatus.UNKNOWN:
        return CandidateEligibility(
            kind=CandidateKind.NEEDS_REVIEW,
            effective_files=changed,
            global_unfiltered=False,
            reason_codes=tuple(scoped_rule.reason_codes) + ("protected_unknown",),
        )

    # 2. Determined non-match excludes as out_of_scope.
    if scoped_rule.scope_status is ScopeStatus.NOT_MATCHED:
        return CandidateEligibility(
            kind=CandidateKind.OUT_OF_SCOPE,
            effective_files=(),
            global_unfiltered=False,
            reason_codes=("source_scope_mismatch",),
        )

    # 3. Scope matched. Required blocks are never filtered.
    is_global = rule.is_global_agents
    if not policy.optional:
        return CandidateEligibility(
            kind=CandidateKind.REQUIRED,
            effective_files=matched,
            global_unfiltered=(is_global and not policy.paths),
            reason_codes=(),
        )

    # 4. Optional block: task filter then path filter (AND with source scope; OR within each list).
    if policy.task_types and task.task_type.value not in policy.task_types:
        return CandidateEligibility(
            kind=CandidateKind.EXCLUDED_OPTIONAL,
            effective_files=(),
            global_unfiltered=False,
            reason_codes=("optional_task_mismatch",),
        )

    if policy.paths:
        if not changed:
            # Cannot judge a path filter against an empty list: keep conservatively (A13).
            return CandidateEligibility(
                kind=CandidateKind.NEEDS_REVIEW,
                effective_files=(),
                global_unfiltered=False,
                reason_codes=("optional_path_undecidable",),
            )
        undecidable = False
        kept = []
        for f in matched if matched else changed:
            st, und = _falls_under(policy.paths, f)
            undecidable = undecidable or und
            if st == "matched":
                kept.append(f)
        if undecidable:
            return CandidateEligibility(
                kind=CandidateKind.NEEDS_REVIEW,
                effective_files=changed,
                global_unfiltered=False,
                reason_codes=("optional_path_undecidable",),
            )
        if not kept:
            return CandidateEligibility(
                kind=CandidateKind.EXCLUDED_OPTIONAL,
                effective_files=(),
                global_unfiltered=False,
                reason_codes=("optional_path_mismatch",),
            )
        return CandidateEligibility(
            kind=CandidateKind.OPTIONAL,
            effective_files=tuple(kept),
            global_unfiltered=False,
            reason_codes=(),
        )

    # Optional, matched, no path filter.
    return CandidateEligibility(
        kind=CandidateKind.OPTIONAL,
        effective_files=matched,
        global_unfiltered=is_global,
        reason_codes=(),
    )


def classify_candidates(
    scoped_rules: tuple[ScopedRule, ...], task: TaskSpec
) -> tuple[RuleCandidate, ...]:
    """Apply task and path policies once for both checking and selection."""
    return tuple(RuleCandidate(rule, classify_candidate(rule, task)) for rule in scoped_rules)
