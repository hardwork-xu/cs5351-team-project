# Validation — ContextForge 0.2.0

## Result and reproducibility

The final local acceptance run **passed all 14 checks**. It started at **2026-10-04 21:08:40 UTC** and finished at **21:09:12 UTC** (early 5 October in the operator's Cairo timezone). This is an actual current implementation run, not a reconstructed course-week record.

- **351 tests passed; 1 skipped** in 5.10 seconds. The skip concerns Windows junctions on a non-Windows system.
- **18 synthetic evaluation cases passed their expected outcomes**, including the deliberately invalid configuration that must fail safely.
- **10 CLI demonstration scenarios passed**, including required overflow, unknown scope, missing references, invalid configuration and refusal to overwrite an existing output.
- Package wheel and source distribution built; the wheel installed in a **fresh virtual environment**, outside the source import path, and successfully compiled and verified the README example.
- The executable/test input manifest was unchanged throughout the run.

Evidence: [summary](../evidence/summary.json), [actual commands and sanitized output](../evidence/commands.json), [source SHA-256 manifest](../evidence/source-manifest.json), [synthetic assertions](../evidence/assertions.json). Source hashes apply to source, tests, fixtures and executable tools, not later narrative documentation or generated evidence.

Run from `XuYixian/`:

```bash
python -m pip install -r requirements-dev.lock
python -m pip install -e .
python tools/validate.py --output .contextforge-output/my-new-run
```

Use a new output directory. The complete runner downloads installation/build dependencies for the clean-environment smoke test; the installed compiler, unit tests and synthetic comparisons do not call a model or remote API. Measured durations vary; they are not byte-reproducible outputs.

## Environment

CPython **3.12.14**, **macOS 26.6.2 / arm64**, 10 logical CPUs reported by the operating system. Dependencies: markdown-it-py **4.2.0**, PyYAML **6.0.3**, pytest **9.1.1**, build **1.6.1**. No cross-platform pass is claimed. CI has **not** run: `ci/verify.yml.example` is deliberately inactive because all changes are confined to this folder.

## NFR 1: end-to-end latency

The fixed corpus contains **exactly 100 instruction files, 1,048,576 raw UTF-8 bytes, and 496 parsed blocks**. The harness independently counts the materialized files and bytes before measuring. Task: `fix`; changed file: `src/mod07/app.py`; budget: 262,144 bytes. The corpus is synthetic and intentionally bounded.

Measurement includes starting a fresh Python process, discovery, parsing, checking, selection, rendering, paired output writing and process exit. Five warm-up runs are discarded; 30 measured runs follow. The predeclared p95 threshold is **1,000 ms**; nearest-rank p95 uses the 29th sorted observation.

| Metric | Final run |
| --- | ---: |
| p50 | 279.149 ms |
| p95 | **336.518 ms — pass** |
| Mean | 287.076 ms |
| Minimum / maximum | 267.184 / 341.583 ms |

[Performance result](../evidence/performance.json) and [all measured durations](../evidence/perf-durations.json). A preceding complete run measured p95 308.106 ms; the final run is reported above, not selected for the fastest number. This is a machine-specific result, not a universal latency guarantee.

## NFR 2: determinism and traceability

All **35** performance invocations (five warm-ups plus 30 measured runs) produced exactly one unique bundle hash and one unique report hash. The separate test suite repeats the demo 30 times and checks different output paths and Python hash seeds.

Every decision reports its source path and original line range, stable ID, inclusion state and policy-relevant scope. Raw source hashes identify the input bytes. SHA-256 binds each report to its bundle; the verifier also checks budget arithmetic, status and rule consistency. Neither deterministic output nor a matching digest proves source authenticity or semantic correctness.

## Baseline comparison

The 18-case corpus is a regression set with declared synthetic expectations, **not human relevance ground truth**. Seventeen cases produce artifacts; the intentionally invalid eighteenth case is correctly rejected and excluded from size aggregation.

| Same parsed inputs, 17 non-fatal cases | Total rendered bundle bytes |
| --- | ---: |
| Include every discovered rule | 6,006 |
| Source-path-only filtering | 5,656 |
| ContextForge task-aware selection | **5,386** |

The difference comes from explicit optional task/path policies and source applicability. These small synthetic totals include wrapper bytes and are not a prediction of token savings on real repositories. Cases with uncertainty or required content intentionally show no reduction. Required retention relative to *human* labels, irrelevance rates and diagnostic precision/recall remain `null` because no genuine labels were collected. The two structural baselines do not implement diagnostics; their diagnostic/quality fields are not comparable. [Per-case data](../evidence/metrics.json).

## Compatible selector optimization

A second experiment isolates the selection kernel. The reference uses the same priority-greedy policy but repeatedly renders each prospective whole bundle. The new implementation computes exact additive rule-block byte costs. For each fixed corpus it uses two warm-ups, seven measured runs and alternating method order; equality is checked outside the timed interval.

| Optional rules | Reference median | New median | Identical selection and bundle? |
| ---: | ---: | ---: | --- |
| 30 | 2.377 ms | 0.247 ms | Yes |
| 100 | 25.700 ms | 0.795 ms | Yes |
| 300 | 216.079 ms | 2.395 ms | Yes |

These are **kernel timings**, not whole-CLI speedups or improved model task success. No speedup threshold is asserted. The 50 seeded independent oracle cases additionally test boundary budgets, permutation invariance, required/unknown retention, Unicode and fence accounting. [Benchmark samples and output hashes](../evidence/selector-benchmark.json).

## Browser and negative-case validation

Actual local browser interactions verified valid-pair display, rule filtering/search, clear behavior, an invalid report structure (JSON null), visible required overflow, and **rejection of a same-length changed bundle**. No page error-level log entry was observed. Imported text is not executed or rendered as HTML. The final layout was inspected at the default desktop viewport. [Observed checks and limits](../evidence/browser-checks.json).

Other regression cases cover source/config/changed-list nonregular files, links and traversal, unsupported patterns, long/deep glob inputs, malformed frontmatter, conflicting declared constraints, missing local references, protocol-relative remote references, repeated output protection and unsafe evaluation fixtures. These are static-snapshot defenses, not a sandbox against concurrent malicious filesystem mutation.

## Failures found, not concealed

The starting member upload produced **7 failures** because demo instruction inputs were absent. Those inputs were restored as explicitly synthetic fixtures.

The first complete acceptance attempt passed 350 tests and clean installation, but evaluation aborted because macOS represented its owned temporary directory through the `/var` alias; the compiler correctly refused a linked output ancestor. The harness now canonicalizes only the temporary directory it just created. A new regression covers that path and cleanup behavior. The compiler's link protections were **not disabled**. Subsequent full runs passed.

Historical Windows results in the original team prototype are not represented as results of this copy. The original source and reports remain unchanged in their original location.

## What this evidence does not establish

- It is local automated and AI-assisted review evidence, **not human approval, active GitHub CI, or a completed semester submission**.
- No genuine two-person relevance labeling, real-repository generalization study, or downstream coding-agent experiment has been completed.
- Three real sprints, recurring group meetings, six people's contribution records and reflections cannot be inferred from this run.
- Byte budgets are not tokenizer budgets. Required overflow is an intentional outcome, not a failure to keep important rules.
- Source and output paths must remain stable during a run; concurrent hostile replacement and portable exclusive-directory publication are not guaranteed.

See [course progress](COURSE_PROGRESS.md) for the remaining human work and [provenance](PROVENANCE.md) for attribution.
