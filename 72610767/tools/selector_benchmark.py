"""Reproducible selector microbenchmark against a full-render greedy reference.

No network, model calls, or human-quality claims. This deliberately measures the
selection kernel, not the whole CLI. The reference keeps the same priority-greedy
policy and renders each prospective bundle; the optimized implementation may
reuse exact per-rule costs. Timings are observations, never pass/fail thresholds.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import platform
import statistics
import sys
import time

from contextforge.models import (
    CheckResult, Rule, RuleDecision, RulePolicy, RuleState, ScopeStatus,
    ScopedRule, SelectionResult, SourceRef, TaskSpec, TaskType,
)
from contextforge.render import render_bundle
from contextforge.selector import select_rules


def _key(rule):
    return rule.source.path, rule.source.start_line, rule.id


def full_render_greedy(scoped, task):
    """Independent, deliberately unoptimized reference for this fixed corpus.

    All rules have matched source scope and no task/path filters or warnings.
    Unsupported inputs are refused, so this helper is not a second compiler.
    The reference builds the same decision objects but has no general classifier
    overhead; that makes any measured speedup a conservative kernel comparison.
    """
    assert all(item.scope_status is ScopeStatus.MATCHED and not item.policy.paths
               and not item.policy.task_types for item in scoped)
    required = [item for item in scoped if not item.policy.optional]
    candidates = sorted((item for item in scoped if item.policy.optional),
                        key=lambda item: (-item.policy.priority, *_key(item.rule)))
    kept = [item.rule for item in required]
    required_size = len(render_bundle(kept))
    decisions = [RuleDecision(item.rule, RuleState.INCLUDED_REQUIRED, True,
                              matched_files=item.matched_files, priority=item.policy.priority,
                              effective_files=item.matched_files) for item in required]
    for item in candidates:
        reason = ()
        if required_size > task.budget:
            accepted = False
            reason = ("optional_skipped_required_overflow",)
        elif len(render_bundle(kept + [item.rule])) <= task.budget:
            accepted = True
            kept.append(item.rule)
        else:
            accepted = False
            reason = ("optional_budget_exceeded",)
        decisions.append(RuleDecision(
            item.rule, RuleState.INCLUDED_OPTIONAL if accepted else RuleState.EXCLUDED_OPTIONAL,
            accepted, reason, item.matched_files if accepted else (), item.policy.priority,
            effective_files=item.matched_files,
        ))
    bundle_size = len(render_bundle(kept))
    return SelectionResult(tuple(decisions), tuple(sorted(kept, key=_key)), bundle_size,
                           required_size, max(0, bundle_size - task.budget), task.budget, "bytes")


def _corpus(optional_count):
    scoped = []
    for index in range(optional_count + 1):
        text = f"# Rule {index}\n" + ("Keep context explicit. 中文 café.\n" * (1 + index % 13))
        if index % 7 == 0:
            text += "```text\n## Rule embedded-decoy\n```\n~~~~\n"
        rule = Rule(f"bench-{index:04d}", SourceRef("AGENTS.md", index * 30 + 1, index * 30 + 29),
                    (f"Rule {index}",), text, "agents", None, False, True)
        scoped.append(ScopedRule(rule, RulePolicy(optional=index > 0, priority=(index * 7) % 19),
                                  ScopeStatus.MATCHED, ("src/main.py",)))
    # Deliberately reverse discovery order; deterministic sorting must still agree.
    scoped.reverse()
    all_bytes = len(render_bundle([item.rule for item in scoped]))
    return tuple(scoped), TaskSpec(TaskType.FIX, ("src/main.py",), all_bytes * 2 // 3)


def _signature(result):
    return {
        "ids": [rule.id for rule in result.included_rules],
        "bundle_bytes": result.bundle_bytes,
        "required_bundle_bytes": result.required_bundle_bytes,
        "overflow_bytes": result.overflow_bytes,
        "states": {item.rule.id: (item.state.value, item.included, list(item.reason_codes))
                   for item in result.decisions},
        "bundle_sha256": hashlib.sha256(render_bundle(result.included_rules)).hexdigest(),
    }


def _summary(durations):
    values = sorted(value / 1_000_000 for value in durations)
    return {"median_ms": statistics.median(values),
            "p95_ms": values[math.ceil(len(values) * 0.95) - 1],
            "samples_ms": [value / 1_000_000 for value in durations]}


def benchmark(optional_counts=(30, 100, 300), repetitions=7, warmups=2):
    records = []
    checks = CheckResult((), frozenset())
    for count in optional_counts:
        scoped, task = _corpus(count)
        methods = {"full_render_reference": lambda: full_render_greedy(scoped, task),
                   "optimized_selector": lambda: select_rules(scoped, task, checks)}
        signatures = {name: _signature(function()) for name, function in methods.items()}
        if signatures["full_render_reference"] != signatures["optimized_selector"]:
            raise RuntimeError(f"reference and optimized selection differ for {count} optional rules")
        timings = {name: [] for name in methods}
        for iteration in range(warmups + repetitions):
            order = list(methods) if iteration % 2 == 0 else list(reversed(methods))
            for name in order:
                start = time.perf_counter_ns()
                result = methods[name]()
                elapsed = time.perf_counter_ns() - start
                # Equality checks are deliberately outside the timed interval.
                if _signature(result) != signatures[name]:
                    raise RuntimeError("selection changed during benchmark")
                if iteration >= warmups:
                    timings[name].append(elapsed)
        summaries = {name: _summary(values) for name, values in timings.items()}
        ratio = (summaries["full_render_reference"]["median_ms"]
                 / summaries["optimized_selector"]["median_ms"])
        records.append({"optional_rules": count, "required_rules": 1, "budget_bytes": task.budget,
                        "selected_rule_count": len(signatures["optimized_selector"]["ids"]),
                        "selection_identical": True,
                        "bundle_sha256": signatures["optimized_selector"]["bundle_sha256"],
                        "timings": summaries, "reference_over_optimized_median_ratio": ratio})
    return {
        "schema_version": 1,
        "scope": "in-process selection kernel; not end-to-end CLI or LLM task quality",
        "reference": "same priority-greedy policy with complete rendering for each candidate",
        "method": "fixed synthetic corpus, alternating method order, independent output equality check",
        "repetitions": repetitions, "warmups_per_size_and_method": warmups,
        "environment": {"python": platform.python_version(), "platform": platform.platform(),
                        "machine": platform.machine(), "implementation": platform.python_implementation()},
        "results": records,
        "limitations": ["machine-specific timings", "no model calls or semantic relevance labels",
                        "not a global knapsack optimum", "no speedup threshold asserted"],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="new JSON file; existing files are never overwritten")
    parser.add_argument("--repetitions", type=int, default=7)
    parser.add_argument("--warmups", type=int, default=2)
    args = parser.parse_args(argv)
    if not 1 <= args.repetitions <= 100 or not 0 <= args.warmups <= 10:
        parser.error("repetitions must be 1..100 and warmups 0..10")
    if args.output is not None and (args.output.exists() or args.output.is_symlink()):
        parser.error("output already exists; choose a new file")
    payload = benchmark(repetitions=args.repetitions, warmups=args.warmups)
    encoded = (json.dumps(payload, indent=2, sort_keys=True) + "\n").encode("utf-8")
    if args.output is None:
        sys.stdout.write(encoded.decode("utf-8"))
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("xb") as stream:
            stream.write(encoded)
        print(f"Saved selector microbenchmark to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
