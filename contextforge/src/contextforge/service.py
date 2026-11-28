"""End-to-end compilation orchestration (T7, spec sections 9 and 14).

Fixed processing order: validate/load config -> read inputs -> bind config -> resolve scope ->
reference + constraint checks -> byte-budget selection -> render bundle -> render report ->
cross-verify -> return. Fatal errors raise :class:`ContextForgeError` so the CLI never publishes a
half product. This function is pure I/O in: it reads files but writes nothing; publishing is the
caller's job via :func:`contextforge.output.write_outputs`.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .checks import check_candidates
from .config import bind_config, load_config
from .errors import ContextForgeError
from .models import (
    CompileResult,
    Diagnostic,
    ScopeStatus,
    Severity,
    SourceRef,
    TaskSpec,
)
from .readers import read_rules
from .render import extract_bundle_rule_ids, render_bundle
from .report import render_report
from .scope import classify_candidates, resolve_scope
from .selector import select_candidates


def _input_diagnostics(scoped, task: TaskSpec) -> tuple[Diagnostic, ...]:
    """Every undecided rule and an empty changed list must be visible as a review item (A13).

    Without these, a report could carry ``needs_review`` rules while the top-level status claimed
    success, which is exactly what an automated caller relies on.
    """
    diags: list[Diagnostic] = []
    if not task.changed_files:
        diags.append(Diagnostic(
            code="EMPTY_CHANGED_FILES",
            severity=Severity.WARNING,
            message="the changed-file list is empty; path-dependent scopes cannot be decided",
            source_refs=(),
            details={"changed_files": []},
        ))
    for sr in scoped:
        if sr.scope_status is not ScopeStatus.UNKNOWN:
            continue
        src = sr.rule.source
        diags.append(Diagnostic(
            code="SCOPE_UNDECIDED",
            severity=Severity.WARNING,
            message="scope could not be decided; rule conservatively kept for review "
                    f"({', '.join(sr.reason_codes)})",
            source_refs=(SourceRef(src.path, src.start_line, src.end_line),),
            rule_ids=(sr.rule.id,),
            details={"reason_codes": list(sr.reason_codes), "scope_spec": sr.rule.scope_spec},
        ))
    return tuple(diags)


def compile_repository(root: Path, task: TaskSpec, config_relpath: str | None = None) -> CompileResult:
    config = load_config(root, config_relpath)
    read = read_rules(root)
    policies = bind_config(read.rules, config)
    scoped = resolve_scope(read.rules, task, policies)
    candidates = classify_candidates(scoped, task)
    checks = check_candidates(candidates, root, config_path=config.rel_path)
    selection = select_candidates(candidates, task, checks)

    bundle = render_bundle(selection.included_rules)
    diagnostics = tuple(read.diagnostics) + _input_diagnostics(scoped, task) + tuple(checks.diagnostics)
    report = render_report(task, read, config, selection, diagnostics, bundle=bundle)

    # Cross-verify before returning (section 14): bundle size, report number and included set agree.
    if len(bundle) != selection.bundle_bytes:
        raise ContextForgeError("INTERNAL_ERROR", "bundle length disagrees with the selection byte count")
    report_obj = json.loads(report.decode("utf-8"))
    if report_obj["integrity"]["bundle_sha256"] != hashlib.sha256(bundle).hexdigest():
        raise ContextForgeError("INTERNAL_ERROR", "report digest disagrees with the rendered bundle")
    if report_obj["budget"]["bundle_bytes"] != len(bundle):
        raise ContextForgeError("INTERNAL_ERROR", "report bundle_bytes disagrees with the rendered bundle")
    bundle_rule_ids = extract_bundle_rule_ids(bundle.decode("utf-8"))
    included_ids = {r.id for r in selection.included_rules}
    if bundle_rule_ids != included_ids:
        raise ContextForgeError("INTERNAL_ERROR", "included rule set disagrees with the rendered bundle")
    if {e["id"] for e in report_obj["rules"] if e["included"]} != included_ids:
        raise ContextForgeError("INTERNAL_ERROR", "report included set disagrees with the rendered bundle")

    status = report_obj["status"]
    exit_code = 0 if status == "ok" else 1

    return CompileResult(
        task=task,
        read_result=read,
        config=config,
        scoped_rules=scoped,
        selection=selection,
        diagnostics=diagnostics,
        bundle=bundle,
        report=report,
        exit_code=exit_code,
    )
