# Offline evaluation

This harness evaluates deterministic software behavior. It makes no model calls,
collects no human labels by default, and does not measure AI coding success.
It builds on the team's earlier `week4_初版方案` harness; this copy adds safe fixture
materialization, input validation, an exact NFR corpus, and enforced performance
and determinism checks. Historical results are not results for this copy.

## Run from `contextforge/`

```bash
python -m evaluation.run --cases evaluation/cases.json \
  --performance evaluation/performance_case.json \
  --output .contextforge-output/evaluation-new

python tools/selector_benchmark.py \
  --output .contextforge-output/selector-benchmark-new.json
```

Install the project first as explained in the [main README](../README.md).
Output destinations must be new. Use another name on reruns. Omitting
`--performance` runs functional evaluation only. The selector benchmark is a
separate in-process comparison, not the end-to-end performance test.

## Functional contract and baselines

`cases.json` contains 18 synthetic repository fixtures. Each `synthetic_expected`
assertion is checked against the actual compiler output; mismatches are published
as failures, never copied into results as if they had passed.

| Method | Selection | Valid comparison |
| --- | --- | --- |
| `contextforge` | Full scope, optional filters, protection, and byte budget | Behavior assertions and rendered size |
| `baseline_all` | All discovered rules | Rendered size reference |
| `baseline_path` | Excludes only definite source-scope mismatches | Rendered size reference |

These baselines share the parser and renderer with the compiler. They are not
independent tools, do not run diagnostics, and do not provide a causal estimate of
agent quality. Their human-label metrics and overflow fields remain `null`.
The separate seeded tests in `tests/test_independent_contract.py` use an independent
renderer and reference selector to challenge the optimized selection contract.

Supported assertions: exit code, report status, included/excluded sources,
present/absent diagnostic codes, rule states, present/absent bundle text,
overflow, and within-budget status. Unknown expectation fields are rejected so
a misspelled assertion cannot silently pass. Expectations that need a report fail
if compilation stops before producing one.

## NFR performance contract

The performance fixture contains **100 discovered instruction files**: root
`AGENTS.md` plus 99 `.instructions.md` files. Deterministic ASCII padding is spread
across these files to make their raw content total **1,048,576 bytes (1 MiB)**.
One changed Python file matches the `mod07` scope; the other module instructions
are still discovered and parsed. This is one defined workload, not a worst-case
bound for every legal repository or filesystem.

The harness launches the real CLI 35 times into fresh temporary output directories:
5 warmups and 30 measured runs. Measurement includes process startup, discovery,
compilation, atomic paired output, and process exit. The p95 is nearest-rank sample
29 of the 30 sorted measured durations. On the recorded machine:

- p95 must be at most 1,000 ms;
- discovered instruction count and raw byte total must match the contract;
- all 35 bundle hashes and all 35 report hashes must be identical.

Any failed contract produces a failing evaluation, even if functional fixtures
pass. All raw durations, observed corpus dimensions, environment, and hashes are
recorded. Temporary bundles are removed; `artifact` is `null`, not a broken link
to a deleted file. Each child CLI has a 30-second timeout.

## Selector microbenchmark

`tools/selector_benchmark.py` compares the optimized selector to a full-render
priority-greedy reference with the same deterministic selection policy. Workloads
contain one required rule and 30, 100, or 300 optional rules, including Unicode
and fenced text. Both methods must produce identical selection and bundle hashes
before and after timing. The default is 2 warmups and 7 measured runs per method
and size, with alternating execution order.

The benchmark reports raw samples, median, p95, and the ratio of reference to
optimized median. It does not assert a minimum speedup, a global knapsack optimum,
or better model outputs. Its reference skips general scope classification because
the fixed corpus needs none; any speedup is not inflated by adding classifier work
only to the reference.

## Outputs and exit codes

| File | Contents |
| --- | --- |
| `metrics.json` | Rule counts, body/rendered bytes, ratios, optional label-derived metrics |
| `assertions.json` | Actual pass/fail result and every recorded mismatch |
| `performance.json` | Corpus, contract, environment, timings, determinism hashes |
| `perf_durations.json` | All 30 measured durations; warmups excluded |

Evaluation exits `0` when every assertion passes, `1` for completed evaluation
with assertion failures, or `2` for invalid input / an aborted run. The benchmark
refuses an existing output file. Neither tool fabricates successful results.

## Labels and honest interpretation

Without `--labels`, required-rule retention, irrelevant-body ratio, and diagnostic
precision/recall stay `null` with `human_labels_status: not_collected`.
These quantities cannot be inferred from byte reduction.

An optional labels file maps case IDs to objects containing `required_rule_ids`
and `irrelevant_rule_ids`. Optional `expected_diagnostics` entries are objects
with `code` and optional `source_refs: [{"path": "AGENTS.md"}]`, not bare strings.
See [labels.schema.json](labels.schema.json). Unknown IDs/cases, duplicate or
overlapping required/irrelevant IDs, malformed shapes, and case-ID mismatches
abort without publishing results.

Supplied labels may be synthetic. Annotator names are unverified metadata:
even two names do not prove independent human review. Supplied results carry
`annotation_review_status: unverified_supplied_labels`. The team must separately
collect and verify real annotations before claiming human-ground-truth evidence.

## Fixture safety boundary

Case IDs are bounded ASCII identifiers. Fixture paths must be relative POSIX paths
without traversal, backslashes, drive prefixes, empty components, or symlink
destinations. Different existing fixture content is never overwritten. Generated
templates support only a bounded integer `index` placeholder, and fixtures are
limited to 16 MiB; JSON inputs are limited to 32 MiB. A uniquely owned sibling
staging directory is used, leaving any preexisting staging directory untouched.

Inputs should still come from a reviewed source. This is a local test harness,
not a sandbox for executing untrusted code or a defense against a hostile process
concurrently modifying its temporary filesystem.
