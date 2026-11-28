# Validation — ContextForge 0.2.0

## Result and reproducibility

The final local acceptance run **passed all 14 checks**. It started at **2026-10-04 21:08:40 UTC** and finished at **21:09:12 UTC** (early 5 October in the operator's Cairo timezone). This is an actual current implementation run, not a reconstructed course-week record.

- **351 tests passed; 1 skipped** in 5.10 seconds. The skip concerns Windows junctions on a non-Windows system.
- **18 synthetic evaluation cases passed their expected outcomes**, including the deliberately invalid configuration that must fail safely.
- **10 CLI demonstration scenarios passed**, including required overflow, unknown scope, missing references, invalid configuration and refusal to overwrite an existing output.
- Package wheel and source distribution built; the wheel installed in a **fresh virtual environment**, outside the source import path, and successfully compiled and verified the README example.
- The executable/test input manifest was unchanged throughout the run.

Evidence: [summary](../evidence/summary.json), [actual commands and sanitized output](../evidence/commands.json), [source SHA-256 manifest](../evidence/source-manifest.json), [synthetic assertions](../evidence/assertions.json). Source hashes apply to source, tests, fixtures and executable tools, not later narrative documentation or generated evidence.

Run from `contextforge/`:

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

## Follow-up delivery — Windows validation and real-repository cases (2026-10-06)

Recorded by 72610903 (GitHub `cloudwallker`) with AI assistance, on the
`feature/cloudwallker-contextforge-followup` branch starting from PR #7 head
`3e8fef826c84479495530218d3de77ab90e9375e`. The macOS results above are kept
unchanged; this section adds independently run evidence, it does not replace
them.

### Windows acceptance run

Environment: CPython **3.12.12** (python-build-standalone build, UTF-8 mode
default), **Windows 11 / AMD64**, 20 logical CPUs; same locked dependency
versions (pytest 9.1.1, markdown-it-py 4.2.0, PyYAML 6.0.3, build 1.6.1).

- `python -m pytest -q`: **346 passed, 6 skipped, 0 warnings** in ~17–20 s.
  The 352-test total matches the macOS run (351 + 1). Skip reasons: 3× POSIX
  named-pipe fixtures, 2× POSIX symlink fixtures, 1× symlink privilege — all
  POSIX-only fixtures on Windows, none silent.
- `python tools/validate.py --output .contextforge-output/windows-20261006-01`
  returned 0: **14/14 checks passed** (source import, tests, dependency
  consistency, synthetic evaluation + NFR, selector benchmark, 10 CLI demo
  scenarios, quickstart build/verify, wheel/sdist build, clean-venv wheel
  install, installed-wheel compile + verify).
- NFR 1 on this machine: p50 684.758 ms, **p95 722.018 ms (contract
  ≤ 1000 ms — pass)**, min 658.824 / max 755.932 ms. Machine-specific; not a
  cross-platform guarantee.
- NFR 2: all 35 invocations produced one unique bundle hash and one unique
  report hash. Source manifest unchanged during the run.

One real defect was found and fixed: on a zh-CN Windows host with a UTF-8-mode
interpreter, the `mklink` test helper in `tests/test_remediation_r1.py` decoded
localized console output as UTF-8 and crashed its reader thread (unhandled
thread-exception warnings; assertions still passed because only the exit code
is consumed). Fixed by capturing bytes. Product source spawns no subprocesses;
other call sites already fix `encoding="utf-8"` or use `sys.executable` on
both sides.

### Real-repository evaluation

12 frozen cases from three pinned public repositories —
[vercel/next.js](https://github.com/vercel/next.js) `b22e5a29` (MIT),
[jaegertracing/jaeger](https://github.com/jaegertracing/jaeger) `e4fd10c9`
(Apache-2.0), [astral-sh/uv](https://github.com/astral-sh/uv) `d9598746`
(Apache-2.0) — 4 task cases each, tasks and changed paths taken from real
commits of the same repository. Sources, screening decisions, snapshot
fidelity and limits: [`evaluation/real_cases/SOURCES.md`](../evaluation/real_cases/SOURCES.md).

`python -m evaluation.run --cases evaluation/real_cases/real_cases.cases.json
--output .contextforge-output/real-eval-20261006-01` returned 0: **12/12
frozen assertions pass**; human-label metrics remain `null`
(`not_collected`). Totals on the frozen inputs: ContextForge **186,870**
bytes = baseline_path 186,870 < baseline_all **216,004** bytes (~13.5%
redundant instruction bytes from out-of-scope sources). With no
`.contextforge.toml` in the source repositories every parsed rule is
required, so ContextForge and the path-only baseline coincide here by
design. Byte counts are not token counts and imply nothing about model cost
or downstream coding success.

### Cross-platform CI

`.github/workflows/contextforge.yml` (adapted from the retained
`ci/verify.yml.example` template) adds per-OS compatibility jobs
(ubuntu/windows/macos, Python 3.12: pytest, synthetic evaluation without the
performance contract, wheel build, clean-venv wheel install with the
build/verify demo) plus the template's Python 3.11–3.13 version matrix. The
p95 contract is deliberately not asserted on shared runners; it is accepted
only in the designated reference environment above. `actionlint` 1.7.12
passes. **The workflow has not executed on GitHub yet** — activation awaits
an authorized push; until then CI status is "configured, run unverified".

### Demonstration reruns (2026-10-06)

Normal build (budget 4096) exit 0; `verify` exit 0 (`compilation_status:
ok`). Overflow build (budget 1) exit 1 as intended, both artifacts written
with required content intact (1,234 bytes); `verify` of the intact overflow
pair returns 0 while reporting `compilation_status: overflow`. Mismatch
demo: an independent copy of `bundle.md` with one same-length substitution
is rejected by `verify` with exit 2 (`ARTIFACT_MISMATCH`); the original pair
still verifies. The report viewer was not modified in this delivery; the
historical browser checks above still describe the unchanged page and were
not re-run.

See [course progress](COURSE_PROGRESS.md) for the remaining human work and
[provenance](PROVENANCE.md) for attribution.

## Week 6 remediation — 72610903 week6 (2026-10-07)

On Windows / CPython 3.12.12, the repaired builder passes eight new regression
checks after a recorded failing run (7 failed, 1 passed). It preserves source
bytes exactly, rejects pin/file/task provenance drift, and generates exclusions
for every non-expected instruction source. The complete suite now reports
**354 passed, 6 skipped, 0 warnings** in 20.10 seconds; the six skips retain
the Windows platform limitations listed above.

```bash
python -m pytest -q \
  --basetemp=.contextforge-output/pytest-tmp-real-cases-suite \
  -o cache_dir=.contextforge-output/pytest-cache-real-cases --tb=short
python -m evaluation.run \
  --cases evaluation/real_cases/real_cases.cases.json \
  --output .contextforge-output/real-eval-remediation-20261007-01
```

Both commands returned 0. The stronger real-case assertions pass on all 12
cases; byte totals remain 186,870 / 186,870 / 216,004 (ContextForge / path
baseline / all-source baseline), and human labels remain `not_collected`.
The frozen source strings and all 16 file hashes are unchanged. Upstream
license texts and Jaeger's NOTICE are now included under
[`third_party/`](../evaluation/real_cases/third_party/README.md).

The three OS/Python 3.12 CI jobs now execute both synthetic and real cases.
Together with Ubuntu's Python 3.11–3.13 jobs there are six jobs. Updated
actionlint and whitespace checks pass. After publication, [GitHub run 37505404589](https://github.com/hardwork-xu/cs5351-team-project/actions/runs/37505404589) completed successfully:
all six jobs passed, including both evaluations and the clean-wheel demo on
Ubuntu, Windows and macOS. It verifies code commit `2722e5c8cb7e7a1db812f616362555cf45cb3b9d`.
The earlier performance number and 14-check acceptance are historical runs,
not new measurements made during this remediation. Product `src/` is unchanged.

## Post-merge human-review preparation (2026-10-23, Asia/Shanghai)

Base: merged PR #7, commit `6dc003e93c40db9d2185090da7a660898f9f131b`,
including the teammate's real-case/CI work. This continuation changes preparation
tooling, tests and documentation only; production `src/` and the frozen real-case
corpus remain unchanged. The [pilot entrypoint](../evaluation/human_review/README.md)
contains three tasks, all 33 case-rule blocks, a blank response form and a
hash/ID manifest. No human study, meeting or teammate test is claimed as completed.

Fresh local checks on macOS 26.6.2 / arm64, Python 3.12.2:

| Check | Observed result |
| --- | --- |
| `python -m pytest -q` | **379 passed, 1 skipped**, 5.76 seconds; the skip is the Windows-only junction test. Includes 20 new packet tests. |
| Synthetic evaluation, 18 cases | Exit 0; zero assertion failures. |
| Frozen real-repository evaluation, 12 cases | Exit 0; zero assertion failures. Human metrics remain null / `not_collected`. |
| Packet regeneration | Byte-identical generated files, source-hash/rule-ID traceability and 33 blank responses checked by tests. |
| `python -m build --wheel` | Passed using the declared isolated setuptools build environment. |

Commands (run inside `contextforge/`, with the package and dev dependencies installed):

```bash
python -m pytest -q
python -m evaluation.run --cases evaluation/cases.json --output .contextforge-output/pilot-synthetic-01
python -m evaluation.run --cases evaluation/real_cases/real_cases.cases.json --output .contextforge-output/pilot-real-01
python tools/prepare_human_review.py --output .contextforge-output/human-review-final
python -m build --wheel
```

Use new output names when repeating runs. During preparation, independent review
found a symlink-plus-parent-traversal output-path bypass in the new packet tool.
It was fixed before publication, with read/write traversal regressions. An initial
`build --wheel --no-isolation` attempt failed because the clean dev environment did
not contain setuptools; the standard isolated build above succeeded. No package
dependency or production safety policy was weakened to obtain a pass.

This is software/preparation evidence only. It is not a new performance measurement,
browser usability result or human relevance score. The existing path baseline and
ContextForge coincide on these no-optional-config cases; do not turn this pilot
into a claim of budget-selector superiority or better downstream model output.
CI status for this continuation must be checked on its PR, separately from this
local result and the older successful CI runs above.
