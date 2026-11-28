"""Read-only consistency verification; hashes bind a pair, not an author's identity."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from .errors import ContextForgeError
from .paths import assert_no_link_components, assert_regular_file
from .render import extract_bundle_rule_ids

MAX_ARTIFACT_BYTES = 32 * 1024 * 1024


def _read(path: Path) -> bytes:
    assert_no_link_components(path, "ARTIFACT_UNREADABLE")
    assert_regular_file(path, "ARTIFACT_UNREADABLE")
    try:
        with path.open("rb") as stream:
            data = stream.read(MAX_ARTIFACT_BYTES + 1)
    except OSError as exc:
        raise ContextForgeError("ARTIFACT_UNREADABLE", str(exc)) from exc
    if len(data) > MAX_ARTIFACT_BYTES:
        raise ContextForgeError("RESOURCE_LIMIT", "artifact exceeds 32 MiB")
    return data


def _expected_digest(integrity: dict) -> str:
    if integrity["algorithm"] != "sha256":
        raise ValueError("unsupported digest algorithm")
    expected = integrity["bundle_sha256"]
    if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
        raise ValueError("invalid bundle digest")
    return expected


def _validate_budget(report: dict) -> tuple[int, int]:
    budget = report["budget"]
    if budget["unit"] != "bytes":
        raise ValueError("unsupported budget unit")
    for key in ("limit", "bundle_bytes", "required_bundle_bytes", "overflow_bytes"):
        if type(budget[key]) is not int or budget[key] < 0:
            raise ValueError(f"invalid budget {key}")
    byte_count = budget["bundle_bytes"]
    if budget["required_bundle_bytes"] > byte_count:
        raise ValueError("required bytes exceed total bundle bytes")
    overflow = max(0, byte_count - budget["limit"])
    if budget["overflow_bytes"] != overflow:
        raise ValueError("inconsistent overflow byte count")
    if type(budget["within_budget"]) is not bool or budget["within_budget"] != (overflow == 0):
        raise ValueError("inconsistent within_budget flag")
    task = report["task"]
    if (
        type(task["budget"]) is not int
        or task["budget"] != budget["limit"]
        or task["budget_unit"] != "bytes"
    ):
        raise ValueError("task and report budgets disagree")
    return byte_count, overflow


def _validate_rules(entries: list) -> tuple[set[str], dict[str, int]]:
    if not isinstance(entries, list):
        raise ValueError("rules must be an array")
    ids: set[str] = set()
    included: set[str] = set()
    inclusion_by_state = {
        "included_required": True,
        "included_optional": True,
        "needs_review": True,
        "excluded_optional": False,
        "out_of_scope": False,
    }
    state_counts = {state: 0 for state in inclusion_by_state}
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("id"), str):
            raise ValueError("invalid rule entry")
        if type(entry.get("included")) is not bool:
            raise ValueError("invalid included flag")
        state = entry["state"]
        if state not in inclusion_by_state or entry["included"] != inclusion_by_state[state]:
            raise ValueError("inconsistent rule state and inclusion flag")
        state_counts[state] += 1
        ids.add(entry["id"])
        if entry["included"]:
            included.add(entry["id"])
    if len(ids) != len(entries):
        raise ValueError("duplicate rule IDs")
    return included, state_counts


def _count_diagnostics(diagnostics: list) -> dict[str, int]:
    if not isinstance(diagnostics, list):
        raise ValueError("diagnostics must be an array")
    severity_counts = {"info": 0, "warning": 0, "error": 0}
    for diagnostic in diagnostics:
        if not isinstance(diagnostic, dict) or diagnostic.get("severity") not in severity_counts:
            raise ValueError("invalid diagnostic severity")
        severity_counts[diagnostic["severity"]] += 1
    return severity_counts


def _validate_summary(
    report: dict, state_counts: dict[str, int], severity_counts: dict[str, int], overflow: int
) -> None:
    if overflow:
        derived_status = "overflow"
    elif state_counts["needs_review"] or severity_counts["warning"]:
        derived_status = "needs_review"
    else:
        derived_status = "ok"
    if report["status"] != derived_status:
        raise ValueError("compilation status contradicts the report contents")
    summary = report["summary"]
    expected_counts = {
        "rules_total": sum(state_counts.values()),
        "info_count": severity_counts["info"],
        "warning_count": severity_counts["warning"],
    }
    for key, expected_count in expected_counts.items():
        if type(summary[key]) is not int or summary[key] != expected_count:
            raise ValueError(f"inconsistent summary {key}")
    states = summary["states"]
    if not isinstance(states, dict) or set(states) != set(state_counts):
        raise ValueError("invalid summary states")
    if any(type(states[key]) is not int or states[key] != value for key, value in state_counts.items()):
        raise ValueError("inconsistent summary states")


def verify_pair(report_path: Path, bundle_path: Path) -> dict:
    """Require the v0.2 digest and check structural consistency, without writing.

    This does not authenticate the producer, reload source files or certify rule relevance.
    An attacker can forge a self-consistent pair; source metadata is not authenticated.
    """
    raw_report, bundle = _read(report_path), _read(bundle_path)
    try:
        report = json.loads(raw_report.decode("utf-8"))
        text = bundle.decode("utf-8")
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise ContextForgeError("ARTIFACT_INVALID", "invalid JSON or UTF-8 artifact") from exc
    try:
        if (
            not isinstance(report, dict)
            or type(report.get("schema_version")) is not int
            or report["schema_version"] != 1
        ):
            raise ValueError("unsupported report schema")
        if report["status"] not in {"ok", "needs_review", "overflow"}:
            raise ValueError("invalid report status")
        expected = _expected_digest(report["integrity"])
        byte_count, overflow = _validate_budget(report)
        included, state_counts = _validate_rules(report["rules"])
        severity_counts = _count_diagnostics(report["diagnostics"])
        _validate_summary(report, state_counts, severity_counts, overflow)
    except (KeyError, TypeError, ValueError) as exc:
        raise ContextForgeError("ARTIFACT_INVALID", f"invalid or legacy report: {exc}") from exc
    if hashlib.sha256(bundle).hexdigest() != expected:
        raise ContextForgeError("ARTIFACT_MISMATCH", "bundle SHA-256 does not match report")
    if len(bundle) != byte_count:
        raise ContextForgeError("ARTIFACT_MISMATCH", "bundle byte count does not match report")
    if extract_bundle_rule_ids(text) != included:
        raise ContextForgeError("ARTIFACT_MISMATCH", "included rule IDs do not match bundle")
    return {
        "verified": True,
        "bundle_bytes": len(bundle),
        "bundle_sha256": expected,
        "compilation_status": report["status"],
        "authenticated": False,
    }
