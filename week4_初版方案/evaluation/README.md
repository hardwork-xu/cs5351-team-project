# ContextForge v0.1 — offline evaluation harness

Local, deterministic, no network, no model. It compiles the same synthetic repositories with three
methods, **asserts** every recorded expectation, and adds a separate CLI-level performance log.

## Methods

| method | behaviour |
| --- | --- |
| `contextforge` | the full pipeline (discovery + scope + optional task/path filter + byte budget). |
| `baseline_all` | every discovered rule (upper size bound). |
| `baseline_path` | rules whose source scope is not a determined mismatch (ignores optional filtering). |

`select_baseline(method, read_result, scoped_rules)` accepts only `all` or `path`.
Baselines are size references only: their `diagnostics.status` is `not_applicable` and their
human-label metrics stay `null`, because the labels describe the ContextForge bundle.

## Run

```bash
python -m evaluation.run --cases evaluation/cases.json \
        --performance evaluation/performance_case.json \
        --output .contextforge-output/eval-<new-dir> \
        [--labels labels.json]
```

`--output` must not exist; the harness stages next to the destination and renames once, so a
completed run publishes atomically and never leaves a half-written directory. `--performance` is
optional (omit it and no performance files are written). Exit code: `0` all assertions passed,
`1` at least one expectation failed, `2` bad input (missing cases/labels file, unknown label case,
existing output directory).

Outputs:

* `metrics.json` — `schema_version: 2`, one record per case with all three methods and
  `size_ratio_vs_all` / `reduction_vs_all` / `included_body_bytes` / `included_rule_count` /
  `over_budget` plus the human-label fields.
* `assertions.json` — `passed`, `failure_count`, and one entry per mismatch. A wrong expectation
  fails the run; expectations are never echoed back as "results".
* `performance.json` — environment, `warmup_runs: 5`, `measured_runs: 30`, `timing_ms`
  (`min/p50/mean/p95/max/stdev`), and a determinism block comparing the SHA-256 of the bundle and
  report across all 35 CLI invocations.
* `perf_durations.json` — the raw 30 measured durations in seconds (`warmup_discarded: 5`).

## Cases and asserted expectations

`cases.json` holds **18** synthetic repositories, materialised into a fresh temp directory per run.
Each case carries `synthetic_expected`, and every key below is checked by the harness:

| key | meaning |
| --- | --- |
| `exit_code` | process exit code (0 / 1 / 2) |
| `status` | `report.status`: `ok` \| `needs_review` \| `overflow` |
| `codes_present` / `codes_absent` | diagnostic codes that must all appear / must not appear |
| `included_sources` / `excluded_sources` | source paths that must / must not have an included rule |
| `states_present` | rule states that must appear |
| `bundle_contains` / `bundle_absent` | literal strings that must / must not appear in `bundle.md` |
| `over_budget` | `report.budget.overflow_bytes > 0` |
| `within_budget` | `report.budget.within_budget` |

These are program-checkable invariants about our own code — **not** double-annotated ground truth,
and they are never reported as human agreement.

## Metrics and human labels

Mechanical numbers (counts, body bytes, `size_ratio_vs_all`, `reduction_vs_all`) are always
computed. `required_retention`, `irrelevant_body_ratio` and the diagnostic precision/recall block
need double-annotated labels: v0.1 collects none, so they stay `null` and
`human_labels_status` is `not_collected` (`human_labels_source: null`).

`labels.schema.json` defines the shape of a future `--labels` file: a JSON object mapping
`case_id -> {required_rule_ids, irrelevant_rule_ids, expected_diagnostics?, annotator,
second_annotator}`. When labels are supplied:

* ids that do not exist in that case's discovered rules, or a label entry for an unknown case,
  abort the run with exit code 2 and publish nothing (bad input is not a result);
* `required_rule_ids` is the denominator of `required_retention`, `irrelevant_rule_ids` feeds
  `irrelevant_body_ratio`, and `expected_diagnostics` is compared against `report.diagnostics`.

## Performance measurement

`--performance` runs the real CLI end to end (`python -m contextforge build`, `shell=False`) 5 times
as warmup and 30 times measured, so the number covers process start, discovery, compile, the paired
atomic write and process exit — not an in-process function call. Each measured invocation writes
into its own `perf-runs/run-NN` directory inside the temp work root; an existing directory makes the
run refuse rather than reuse. The 35 artifacts' SHA-256 values are compared to prove the pipeline
stayed deterministic while being timed. Durations are non-deterministic by nature: only the machine
recorded in `performance.json.environment` can be claimed, and the temp run directories are cleaned
with the temp root (the recorded `artifact` path is a pointer to that run, not a kept file).

Reference values from this machine (Windows-10-10.0.26200-SP0, CPython 3.11.14, AMD64):
`.contextforge-output/eval-r7-20260921/performance.json` — p50 `742.638 ms`, p95 `1025.507 ms`,
mean `780.09 ms`, min `540.844`, max `1898.137`, stdev `253.544`, determinism `identical: true`
over 35 runs. An earlier run, `.contextforge-output/eval-r5b-20260921/`, measured p50 `716.51 ms` /
p95 `924.615 ms`; the spread between the two is machine noise, not an improvement.
