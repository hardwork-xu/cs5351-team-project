"""Reference existence and structured-constraint conflict checks (T5, spec section 10).

Only rules still eligible for the bundle (required / optional / needs_review) are examined;
determined out_of_scope / excluded_optional blocks are not checked (report says checks_scope=
eligible_rules_before_budget). Checks never hit the network and never stat or read a target that is
not provably inside the repository and link-free (spec 10.1 / A40).
"""

from __future__ import annotations

import posixpath
import urllib.parse
from pathlib import Path

from markdown_it import MarkdownIt

from . import paths
from .errors import ContextForgeError
from .models import (
    CandidateKind,
    CheckResult,
    Diagnostic,
    RuleCandidate,
    ScopedRule,
    Severity,
    SourceRef,
    TaskSpec,
)
from .scope import classify_candidates

_ELIGIBLE = {CandidateKind.REQUIRED, CandidateKind.OPTIONAL, CandidateKind.NEEDS_REVIEW}

# Characters that Windows treats as separators but POSIX does not: rejecting them conservatively
# keeps a reference such as ``..%5Coutside%5Cguide.md`` from being read on any platform.
_UNSAFE_REF_MARKERS = ("\\",)


def _link_targets(text: str) -> list[str]:
    """Inline links, images and link-reference definition hrefs, in stable order, decoded once."""
    env: dict = {}
    tokens = MarkdownIt("commonmark").parse(text, env)
    hrefs: list[str] = []
    stack = list(tokens)
    while stack:
        t = stack.pop(0)
        if t.children:
            stack = list(t.children) + stack
        if t.type == "link_open":
            href = t.attrs.get("href")
            if href:
                hrefs.append(href)
        elif t.type == "image":
            src = t.attrs.get("src")
            if src:
                hrefs.append(src)
    refs = env.get("references") or {}
    for label in sorted(refs):
        entry = refs[label]
        href = entry.get("href") if isinstance(entry, dict) else None
        if isinstance(href, str):
            hrefs.append(href)
    return hrefs


def _classify_href(href: str) -> tuple[str, str]:
    """Return (category, path) where category is anchor, remote, nonlocal or relative.

    ``path`` is percent-decoded exactly once with backslashes treated as separators, but it is not
    resolved yet: the caller joins it with the referencing file's directory, so a legitimate
    ``../`` reference that stays inside the repository is kept while encoded traversal is refused.
    """
    if href == "" or href.startswith("#"):
        return "anchor", ""
    parsed = urllib.parse.urlsplit(href)
    if parsed.scheme in ("http", "https") or (not parsed.scheme and parsed.netloc):
        # A network-path URI such as //example.com/guide inherits its scheme;
        # its URL authority must not be discarded and mistaken for a local path.
        return "remote", ""
    if parsed.scheme not in ("", None):  # file, mailto, javascript and friends: never followed
        return "nonlocal", ""
    raw = parsed.path if parsed.path else href.split("#", 1)[0].split("?", 1)[0]
    path = urllib.parse.unquote(raw)
    return "relative", path.replace("\\", "/")


def _resolve_relative(base_dir: str, path: str) -> str:
    return posixpath.normpath(posixpath.join(base_dir, path)) if path else base_dir


def _relative_target_ok(root: Path, resolved: str) -> tuple[bool, str]:
    """True only when the in-repo target and every component below the root are link-free."""
    candidate = root / resolved
    try:
        paths.assert_no_link_components(candidate, "REFERENCE_UNSAFE_PATH", stop_after=root)
    except ContextForgeError as exc:
        return False, exc.message
    except OSError as exc:
        return False, str(exc)
    return True, ""


def _ref(rule: ScopedRule) -> SourceRef:
    src = rule.rule.source
    return SourceRef(src.path, src.start_line, src.end_line)


def _check_references(scoped: ScopedRule, root: Path) -> list[Diagnostic]:
    rule = scoped.rule
    ref = _ref(scoped)
    rid = (rule.id,)
    diags: list[Diagnostic] = []
    base_dir = posixpath.dirname(rule.source.path)
    for href in _link_targets(rule.text):
        cat, path = _classify_href(href)
        if cat == "anchor":
            diags.append(Diagnostic("ANCHOR_NOT_CHECKED", Severity.INFO,
                                    "in-document anchor; content not verified", (ref,), rid, {"href": href}))
        elif cat == "remote":
            diags.append(Diagnostic("REMOTE_REFERENCE_UNCHECKED", Severity.INFO,
                                    "remote link; no network request is made", (ref,), rid, {"href": href}))
        elif cat == "nonlocal":
            diags.append(Diagnostic("NONLOCAL_REFERENCE_UNCHECKED", Severity.INFO,
                                    "non-local scheme; not executed or followed", (ref,), rid, {"href": href}))
        else:  # relative
            if posixpath.isabs(path) or (len(path) >= 2 and path[1] == ":"):
                diags.append(Diagnostic("REFERENCE_OUTSIDE_REPO", Severity.WARNING,
                                        "absolute reference; target not read", (ref,), rid,
                                        {"href": href, "resolved_target": path}))
                continue
            resolved = _resolve_relative(base_dir, path)
            if resolved == ".." or resolved.startswith("../"):
                diags.append(Diagnostic("REFERENCE_OUTSIDE_REPO", Severity.WARNING,
                                        "reference resolves outside the repository; target not read",
                                        (ref,), rid, {"href": href, "resolved_target": resolved}))
                continue
            safe, why = _relative_target_ok(root, resolved)
            if not safe:
                diags.append(Diagnostic("REFERENCE_UNCHECKED", Severity.WARNING,
                                        f"reference target not safely verifiable ({why}); not read",
                                        (ref,), rid, {"resolved_target": resolved}))
                continue
            try:
                exists = (root / resolved).exists()
            except OSError as exc:
                diags.append(Diagnostic("REFERENCE_UNCHECKED", Severity.WARNING,
                                        f"reference target not safely verifiable ({exc}); not read",
                                        (ref,), rid, {"resolved_target": resolved}))
                continue
            if exists:
                kind = "directory" if (root / resolved).is_dir() else "file"
                diags.append(Diagnostic("REFERENCE_OK", Severity.INFO,
                                        "local reference exists", (ref,), rid,
                                        {"resolved_target": resolved, "target_kind": kind}))
            else:
                diags.append(Diagnostic("REFERENCE_MISSING", Severity.WARNING,
                                        "local reference does not exist in the repository",
                                        (ref,), rid, {"resolved_target": resolved}))
    return diags


def _constraint_entries(candidates: tuple[RuleCandidate, ...]):
    entries = []
    for candidate in candidates:
        sr = candidate.scoped
        for key, value in sorted(sr.policy.constraints_map().items()):
            entries.append((key, value, sr.rule, sr.policy, candidate.eligibility))
    return entries


def _conflict_identity(key: str, r1, r2) -> tuple:
    return (key,) + tuple(sorted((r1.id, r2.id)))


def _check_structured_conflicts(
    candidates: tuple[RuleCandidate, ...], config_path: str | None
) -> list[Diagnostic]:
    entries = _constraint_entries(candidates)
    diags: list[Diagnostic] = []
    reported: set[tuple] = set()

    for i in range(len(entries)):
        for j in range(i + 1, len(entries)):
            k1, v1, r1, p1, e1 = entries[i]
            k2, v2, r2, p2, e2 = entries[j]
            if k1 != k2 or v1 == v2 or r1.id == r2.id:
                continue
            identity = _conflict_identity(k1, r1, r2)
            if identity in reported:
                continue
            # One diagnostic per (rule pair, constraint key): two keys produce two conflicts, while
            # one key covering many common paths stays a single conflict.
            reported.add(identity)

            certain_common = e1.global_unfiltered and e2.global_unfiltered
            s1 = set(e1.effective_files)
            s2 = set(e2.effective_files)
            e1_definite = e1.kind in (CandidateKind.REQUIRED, CandidateKind.OPTIONAL)
            e2_definite = e2.kind in (CandidateKind.REQUIRED, CandidateKind.OPTIONAL)
            both_definite = e1_definite and e2_definite

            refs = tuple(sorted((_src_ref(r1), _src_ref(r2)), key=lambda r: r.sort_key()))
            rule_ids = tuple(sorted((r1.id, r2.id)))
            locations = [_config_loc(p1, r1, config_path), _config_loc(p2, r2, config_path)]

            if certain_common and both_definite:
                overlap_files: tuple[str, ...] = ()
                conflict = True
            elif both_definite and (s1 & s2):
                overlap_files = tuple(sorted(s1 & s2))
                conflict = True
            elif both_definite:
                conflict = False
            else:
                diags.append(Diagnostic(
                    "CONSTRAINT_SCOPE_UNKNOWN", Severity.INFO,
                    f"cannot determine whether constraint {k1!r} scopes overlap",
                    refs, rule_ids,
                    {"key": k1, "values": [v1, v2], "config_refs": locations},
                ))
                conflict = False

            if conflict:
                diags.append(Diagnostic(
                    "STRUCTURED_CONFLICT", Severity.WARNING,
                    f"constraint {k1!r} has conflicting values {v1!r} vs {v2!r} for a common target",
                    refs, rule_ids,
                    {"key": k1, "values": [v1, v2], "config_refs": locations,
                     "overlap_files": list(overlap_files)},
                ))
    return diags


def _src_ref(rule) -> SourceRef:
    return SourceRef(rule.source.path, rule.source.start_line, rule.source.end_line)


def _config_loc(policy: "object", rule, config_path) -> dict:
    """Where this rule's policy came from: the real config file plus its rules[i] position."""
    ref = getattr(policy, "config_ref", None)
    return {
        "config_path": config_path if ref else None,
        "config_ref": ref,
        "source_path": rule.source.path,
    }


def check_rules(scoped_rules: tuple[ScopedRule, ...], root: Path | None, task: TaskSpec,
                config_path: str | None = None) -> CheckResult:
    return check_candidates(classify_candidates(scoped_rules, task), root, config_path)


def check_candidates(
    candidates: tuple[RuleCandidate, ...], root: Path | None, config_path: str | None = None
) -> CheckResult:
    eligible = tuple(candidate for candidate in candidates if candidate.eligibility.kind in _ELIGIBLE)
    diags: list[Diagnostic] = []
    protected: set[str] = set()

    if root is not None:
        root_path = Path(root)
        for candidate in eligible:
            sr = candidate.scoped
            for d in _check_references(sr, root_path):
                diags.append(d)
                if d.severity is Severity.WARNING:
                    protected.add(sr.rule.id)

    for d in _check_structured_conflicts(eligible, config_path):
        diags.append(d)
        if d.severity is Severity.WARNING:
            protected.update(d.rule_ids)

    return CheckResult(diagnostics=tuple(diags), protected_rule_ids=frozenset(protected))
