"""Offline baselines and metrics for the local evaluation harness (T8, spec section 16).

No network, no model. The ContextForge pipeline is compared against two structural baselines over
the *same* parsed rules: ``all`` (every discovered rule) and ``path`` (rules whose source scope is
not a determined mismatch, ignoring optional task/path filtering). Human-labelled metrics stay null
until labels are actually collected.
"""

from __future__ import annotations

from contextforge.models import ReadResult, Rule, RuleState, ScopeStatus, ScopedRule
from contextforge.render import render_bundle


def select_baseline(method: str, read_result: ReadResult,
                    scoped_rules: tuple[ScopedRule, ...]) -> tuple[Rule, ...]:
    if method not in ("all", "path"):
        raise ValueError(f"unsupported baseline method: {method!r}")
    if method == "all":
        return tuple(read_result.rules)
    # path: keep rules whose source scope is matched or unknown; drop determined non-matches.
    scope_by_id = {sr.rule.id: sr.scope_status for sr in scoped_rules}
    kept = []
    for rule in read_result.rules:
        status = scope_by_id.get(rule.id, ScopeStatus.UNKNOWN)
        if status is not ScopeStatus.NOT_MATCHED:
            kept.append(rule)
    return tuple(kept)


def contextforge_selection_included_ids(selection) -> set[str]:
    """Rule ids the full ContextForge pipeline placed in the bundle."""
    return {d.rule.id for d in selection.decisions if d.state in
            (RuleState.INCLUDED_REQUIRED, RuleState.INCLUDED_OPTIONAL, RuleState.NEEDS_REVIEW)}


def calculate_metrics(included_ids: set[str], body_bytes: dict[str, int],
                      bundle_bytes: int, all_bundle_bytes: int,
                      human_labels: dict | None) -> dict:
    metrics = {
        "included_rule_count": len(included_ids),
        "included_body_bytes": sum(body_bytes.get(rid, 0) for rid in included_ids),
        "bundle_bytes": bundle_bytes,
        "all_bundle_bytes": all_bundle_bytes,
        # Mechanical size ratio is comparable without human judgement.
        "size_ratio_vs_all": (None if all_bundle_bytes == 0
                              else round(bundle_bytes / all_bundle_bytes, 6)),
        "reduction_vs_all": (None if all_bundle_bytes == 0
                             else round(1.0 - bundle_bytes / all_bundle_bytes, 6)),
    }
    if human_labels is None:
        metrics.update({
            "required_retention": None,
            "irrelevant_body_ratio": None,
            "human_labels_status": "not_collected",
            "human_labels_reason": "no double-annotated ground truth collected for this evaluation",
        })
    else:
        required = set(human_labels.get("required_rule_ids", []))
        retained = required & included_ids
        metrics["required_retention"] = (None if not required else round(len(retained) / len(required), 6))
        irrelevant = set(human_labels.get("irrelevant_rule_ids", []))
        # Denominator is what actually shipped in this bundle, not the whole corpus: the metric
        # answers "how much of what we emitted was labelled irrelevant".
        included_body = sum(body_bytes.get(rid, 0) for rid in included_ids)
        irrelevant_body = sum(body_bytes.get(rid, 0) for rid in (irrelevant & included_ids))
        metrics["irrelevant_body_ratio"] = (None if included_body == 0
                                            else round(irrelevant_body / included_body, 6))
        metrics["human_labels_status"] = "provided"
        metrics["human_labels_reason"] = ""
    return metrics


def _diag_key(code: str, source_refs) -> tuple:
    paths = sorted({str(r.get("path", "")).replace("\\", "/") for r in source_refs or []})
    return (str(code), tuple(paths))


def diagnostic_match_metrics(expected: list | None, actual: list) -> dict:
    """TP/FP/FN over (code, normalized source paths). ``expected=None`` means no labels collected."""
    if expected is None:
        return {"status": "not_collected", "true_positives": None, "false_positives": None,
                "false_negatives": None, "precision": None, "recall": None}
    exp = {_diag_key(e.get("code"), e.get("source_refs")) for e in expected}
    act = {_diag_key(a.get("code"), a.get("source_refs")) for a in actual}
    tp = len(exp & act)
    fp = len(act - exp)
    fn = len(exp - act)
    return {
        "status": "provided",
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "precision": None if fp + tp == 0 else round(tp / (fp + tp), 6),
        "recall": None if fn + tp == 0 else round(tp / (fn + tp), 6),
    }
