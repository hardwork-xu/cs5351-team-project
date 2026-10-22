"""report.json construction and stable serialization (T4, spec section 13)."""

from __future__ import annotations

import hashlib
import json

from . import __version__
from .models import Diagnostic, RuleState, Severity
from .render import render_bundle

TOOL = {
    "name": "contextforge",
    "version": __version__,
    "parser_profile": "commonmark-subset-v1",
    "meter_version": "utf8-bytes-v1",
    "renderer_version": "excerpt-v1",
}

_CHECKS_SCOPE = "eligible_rules_before_budget"


def _diag_payload(d: Diagnostic) -> dict:
    return {
        "code": d.code,
        "severity": d.severity.value,
        "message": d.message,
        "source_refs": [
            {"path": r.path, "start_line": r.start_line, "end_line": r.end_line}
            for r in sorted(d.source_refs, key=lambda r: r.sort_key())
        ],
        "rule_ids": sorted(d.rule_ids),
        "details": d.details,
    }


def _diag_identity(d: Diagnostic) -> str:
    """Identity includes message and details: two different targets or two different constraint keys
    are two diagnostics even when they share a code, severity and source (spec 13 / A23)."""
    return json.dumps(_diag_payload(d), ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), default=str)


def _sort_key(d: Diagnostic) -> tuple:
    refs = tuple(sorted(r.sort_key() for r in d.source_refs))
    return (d.severity.value, d.code, refs, tuple(sorted(d.rule_ids)), _diag_identity(d))


def dedupe_diagnostics(diagnostics) -> list[Diagnostic]:
    """Stable de-duplication: identical payloads collapse, distinct problems are all kept."""
    by_identity: dict[str, Diagnostic] = {}
    for d in diagnostics:
        by_identity.setdefault(_diag_identity(d), d)
    return sorted(by_identity.values(), key=_sort_key)


def top_status(deduped: list[Diagnostic], selection) -> str:
    if selection.overflow_bytes > 0:
        return "overflow"
    has_warning = any(d.severity is Severity.WARNING for d in deduped)
    has_review = any(dc.state is RuleState.NEEDS_REVIEW for dc in selection.decisions)
    return "needs_review" if (has_warning or has_review) else "ok"


def render_report(task, read_result, config, selection, diagnostics, *, bundle=None) -> bytes:
    if bundle is None:
        bundle = render_bundle(selection.included_rules)
    final_diags = dedupe_diagnostics(diagnostics)
    status = top_status(final_diags, selection)

    state_counts = {s.value: 0 for s in RuleState}
    rule_entries = []
    for decision in sorted(selection.decisions,
                           key=lambda dc: (dc.rule.source.path, dc.rule.source.start_line, dc.rule.id)):
        state_counts[decision.state.value] += 1
        rule_entries.append({
            "id": decision.rule.id,
            "source": {
                "path": decision.rule.source.path,
                "start_line": decision.rule.source.start_line,
                "end_line": decision.rule.source.end_line,
            },
            "heading_path": list(decision.rule.heading_path),
            "state": decision.state.value,
            "included": decision.included,
            "reason_codes": list(decision.reason_codes),
            "matched_files": list(decision.matched_files),
            "effective_files": list(decision.effective_files),
            "priority": decision.priority,
            "body_bytes": len(decision.rule.text.encode("utf-8")),
        })

    files = []
    for f in read_result.files:
        metadata = {
            "encoding": f.encoding,
            "had_bom": f.had_bom,
            "newline_normalized": f.newline_normalized,
            "size_bytes": f.size_bytes,
            "normalized_size_bytes": f.normalized_size_bytes,
        }
        entry = {"source_path": f.path, "raw_sha256": f.raw_sha256, "metadata": metadata}
        if f.frontmatter_text is not None:
            entry["frontmatter"] = {
                "text": f.frontmatter_text,
                "start_line": f.frontmatter_start_line,
                "end_line": f.frontmatter_end_line,
            }
        files.append(entry)

    report = {
        "schema_version": 1,
        "integrity": {
            "algorithm": "sha256",
            "bundle_sha256": hashlib.sha256(bundle).hexdigest(),
        },
        "tool": dict(TOOL),
        "status": status,
        "task": {
            "task_type": task.task_type.value,
            "changed_files": list(task.changed_files),
            "budget": task.budget,
            "budget_unit": task.budget_unit,
        },
        "inputs": {
            "files": files,
            "config": {
                "present": config.present,
                "rel_path": config.rel_path,
                "raw_sha256": config.raw_sha256,
            },
            "discovery_policy": list(read_result.discovery_policy),
        },
        "budget": {
            "unit": selection.budget_unit,
            "limit": selection.budget,
            "bundle_bytes": selection.bundle_bytes,
            "required_bundle_bytes": selection.required_bundle_bytes,
            "overflow_bytes": selection.overflow_bytes,
            "within_budget": selection.overflow_bytes == 0,
        },
        "summary": {
            "rules_total": len(rule_entries),
            "states": state_counts,
            "info_count": sum(1 for d in final_diags if d.severity is Severity.INFO),
            "warning_count": sum(1 for d in final_diags if d.severity is Severity.WARNING),
        },
        "checks_scope": _CHECKS_SCOPE,
        "rules": rule_entries,
        "diagnostics": [_diag_payload(d) for d in final_diags],
    }

    text = json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2)
    return (text + "\n").encode("utf-8")
