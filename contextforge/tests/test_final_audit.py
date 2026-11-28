"""Final independent regression cases: remote URI classification and report consistency."""

import json

import pytest

from contextforge.checks import check_rules
from contextforge.errors import ContextForgeError
from contextforge.models import Rule, RulePolicy, ScopedRule, ScopeStatus, SourceRef, TaskSpec, TaskType
from contextforge.service import compile_repository
from contextforge.verify import verify_pair


@pytest.mark.parametrize("href", ["//example.com/guide", "//example.com", "//example.com/guide?mode=1#topic"])
def test_network_path_uri_is_remote_and_does_not_protect_optional(tmp_path, href):
    rule = Rule("id", SourceRef("AGENTS.md", 1, 1), (), f"[Remote]({href})", "agents", None, False, True)
    task = TaskSpec(TaskType.FIX, ("src/app.py",), 4096)
    scoped = ScopedRule(rule, RulePolicy(optional=True), ScopeStatus.MATCHED, task.changed_files)
    checked = check_rules((scoped,), tmp_path, task)
    assert [(d.code, d.severity.value) for d in checked.diagnostics] == [("REMOTE_REFERENCE_UNCHECKED", "info")]
    assert not checked.protected_rule_ids


def make_pair(tmp_path, *, budget=4096, text="# Rules\nKeep tests.\n"):
    root = tmp_path / "repo"
    root.mkdir()
    (root / "AGENTS.md").write_text(text, encoding="utf-8")
    result = compile_repository(root, TaskSpec(TaskType.FIX, ("app.py",), budget))
    report = tmp_path / "report.json"
    bundle = tmp_path / "bundle.md"
    report.write_bytes(result.report)
    bundle.write_bytes(result.bundle)
    return report, bundle


def test_status_only_tampering_cannot_hide_real_overflow(tmp_path):
    report, bundle = make_pair(tmp_path, budget=1)
    data = json.loads(report.read_bytes())
    assert data["status"] == "overflow"
    data["status"] = "ok"
    report.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ContextForgeError, match="compilation status contradicts"):
        verify_pair(report, bundle)


def test_genuine_warning_pair_verifies_without_claiming_success(tmp_path):
    report, bundle = make_pair(tmp_path, text="# Rules\n[Missing](missing.md)\n")
    verified = verify_pair(report, bundle)
    assert verified["verified"] is True
    assert verified["compilation_status"] == "needs_review"
    assert verified["authenticated"] is False


@pytest.mark.parametrize("mutation", [
    "schema_bool", "unit_tokens", "negative_limit", "bool_limit", "task_disagrees",
    "required_exceeds_total", "negative_overflow", "wrong_overflow", "wrong_within_budget",
    "bool_within_budget", "unknown_state", "inclusion_disagrees", "summary_total",
    "summary_info", "summary_warning", "summary_states", "summary_bool", "status_only",
])
def test_verifier_rejects_internal_report_contradictions(tmp_path, mutation):
    report, bundle = make_pair(tmp_path)
    data = json.loads(report.read_bytes())
    if mutation == "schema_bool":
        data["schema_version"] = True
    elif mutation == "unit_tokens":
        data["budget"]["unit"] = "tokens"
    elif mutation == "negative_limit":
        data["budget"]["limit"] = -1
    elif mutation == "bool_limit":
        data["budget"]["limit"] = False
    elif mutation == "task_disagrees":
        data["task"]["budget"] += 1
    elif mutation == "required_exceeds_total":
        data["budget"]["required_bundle_bytes"] = data["budget"]["bundle_bytes"] + 1
    elif mutation == "negative_overflow":
        data["budget"]["overflow_bytes"] = -1
    elif mutation == "wrong_overflow":
        data["budget"]["overflow_bytes"] = 1
    elif mutation == "wrong_within_budget":
        data["budget"]["within_budget"] = False
    elif mutation == "bool_within_budget":
        data["budget"]["within_budget"] = 1
    elif mutation == "unknown_state":
        data["rules"][0]["state"] = "invented"
    elif mutation == "inclusion_disagrees":
        data["rules"][0]["state"] = "out_of_scope"
    elif mutation == "summary_total":
        data["summary"]["rules_total"] += 1
    elif mutation == "summary_info":
        data["summary"]["info_count"] += 1
    elif mutation == "summary_warning":
        data["summary"]["warning_count"] += 1
    elif mutation == "summary_states":
        data["summary"]["states"]["included_optional"] += 1
    elif mutation == "summary_bool":
        data["summary"]["rules_total"] = True
    else:
        data["status"] = "needs_review"
    report.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ContextForgeError) as exc:
        verify_pair(report, bundle)
    assert exc.value.code == "ARTIFACT_INVALID"
