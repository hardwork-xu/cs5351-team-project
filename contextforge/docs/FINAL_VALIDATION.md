# Final integration validation / 最终集成验证

Date: 2026-11-13. This is actual local acceptance evidence, not human approval or a course-platform submission. The current result is **14 of 15 checks passing**: functionality, distribution builds and clean installation pass; the fixed-workload **p95 latency target is not met on this machine**.

本轮功能测试、构建和干净环境安装已通过；性能均值低于一秒，但 p95 为 **1126.808 ms**，高于原定 1000 ms。没有修改门槛、删去慢样本或把历史数据当作当前通过结果。

## Source and environment

The integration starts from main commit `f53d55f469fb605ea01014f9c8e14e2e8959e456`, incorporates the human-review packet proposed in PR #9, and preserves five PR #11 member records with corrections and student identifiers removed. New work adds response collection, reproducible submission packaging, course materials, actual demonstration evidence, a frozen-real-case acceptance step, and compatible reader optimization. Existing authorship and third-party licenses are retained.

- CPython 3.12.12, Windows 11 build 26200, AMD64, 20 logical CPUs.
- pytest 9.1.1, markdown-it-py 4.2.0, PyYAML 6.0.3, build 1.6.1.
- Final run: `2026-11-13T13:31:23.481379+00:00` to `2026-11-13T13:33:43.624576+00:00`.
- [Source manifest](../evidence/final/source-manifest.json) hashes implementation, tests, tools, examples and evaluation inputs. It was unchanged throughout the run. Later report/layout/evidence additions do not change those tested source bytes.
- [Summary](../evidence/final/summary.json) and [commands](../evidence/final/commands.json) retain actual outcomes; checkout, home and temporary paths are redacted. No local environment or raw temporary directories are distributed.

## Observed outcomes

| Check | Actual outcome |
| --- | --- |
| Tests | **442 passed, 6 skipped, 2 subtests passed** in 57.06 s; skips retain their platform-specific conditions |
| Source import and dependency consistency | Pass |
| 18 synthetic functional cases | Expected outcomes match; the combined evaluator returns 1 solely for the latency assertion |
| Fixed 100-file / 1,048,576-byte corpus | 496 parsed rules; 5 warm-ups, 30 measured independent CLI processes |
| Latency | Mean 897.578 ms; p50 882.480 ms; **p95 1126.808 ms**; maximum 1145.908 ms; NFR fails |
| Determinism | All 35 bundle hashes and all 35 report hashes identical, including warm-ups |
| 12 frozen real-repository cases | Pass; no human ground truth collected |
| Selector comparison | Same selections and bundle bytes as the full-render reference |
| Ten CLI demonstration scenarios | Expected exit codes and outputs pass |
| Documented quickstart and verify | Pass |
| Wheel and source distribution | Build succeeds; frozen upstream LICENSE/NOTICE texts included |
| Fresh virtual environment and wheel installation | Installation, version, compilation and verification pass |

The real cases total 216,004 bytes for the all-source baseline and 186,870 bytes for both path-only and ContextForge. This is approximately 13.49% source-scope reduction; there is no improvement over path-only in this corpus and no measured downstream coding benefit.

## Performance investigation, including unsuccessful runs

| Integration run | Tests | Mean / p95 (ms) | Interpretation |
| --- | --- | --- | --- |
| Initial restricted run | 422 passed, 8 skipped, 2 subtests | 1252.388 / 1390.774 | Restricted execution also blocked sdist extraction; source changed during that exploratory run, so it is not final acceptance |
| Normal execution before reader optimization | 424 passed, 6 skipped, 2 subtests | 1159.182 / 1299.076 | Build and clean-install checks pass; latency still fails |
| Final optimized source | 442 passed, 6 skipped, 2 subtests | 897.578 / 1126.808 | 14/15 checks pass; p95 remains above the original threshold |

The previous values are retained in [attempts.json](../evidence/final/attempts.json), with each run's original summary and raw performance samples. A fresh CommonMark configuration was being constructed repeatedly, and the reader parsed ordinary documents twice to detect references and split headings. The optimized reader reuses immutable parser configuration, uses a fresh environment for every parse, and reuses tokens when appropriate. The fixed corpus's reader parse count falls from 200 to 100. Reference definitions, conservative degradation, physical source lines and exact output bytes remain covered by regression tests.

The final mean is about 22.6% lower and p95 about 13.3% lower than the immediately preceding normal-execution run. These are observed local measurements, not a universal speedup. The unchanged threshold and all raw samples remain visible. Follow-up profiling found only about 6.5 ms in reference checking and about 19.7 ms in inline parsing; further edits there were not justified as a solution to the remaining tail latency. Storage, process startup and parsing all contribute. No second final run was selected merely because it happened to pass.

## Human review, demonstration and privacy

The pilot has 3 cases and 33 judgments per reviewer. The new collector checks both complete original response forms, validates the frozen packet, records supplied aliases and hashes, computes agreement and disagreements, and exports labels only for full agreement. Its output explicitly says independence is unverified. Synthetic test responses are test fixtures, not real participant responses.

The [demonstration](../../docs/final/DEMO_VIDEO.md) uses actual CLI output with exit codes `0, 0, 1, 0, 2, 0` and the real offline viewer. Same-length tampering is applied only to a copy; the original pair verifies again. The video is identified as a silent output replay. Browser checks found no page errors or network requests while inspecting the synthetic pair. Source code, final PDF/HTML, image metadata and outgoing Git content receive a separate publication privacy check.

The report uses IEEEtran's Computer Society journal layout, with editable Markdown and LaTeX. The eight-slide offline HTML and seven-minute speaking script are supplied separately from the short demonstration video. Genuine sprint records, whole-team burndown, independent review responses, contribution agreement, biographies, reflections and a private team cover remain participant-owned inputs. The user explicitly deferred these inputs. Repository student identifiers are excluded; only the private course cover should contain any required identifiers.

## Reproduction

From `contextforge/`, install the declared dependencies in Python 3.11+ and use a new output directory:

```text
python -m pip install -r requirements-dev.lock
python -m pip install -e .
python tools/validate.py --output .contextforge-output/acceptance-new
```

The full validator intentionally returns 1 when the fixed performance contract fails. Read each check and the actual `summary.json`; do not turn a latency failure into a passing claim. [Packaging instructions](../../docs/SUBMISSION.md) describe a separate source-integrity check. Passing packaging does not make the NFR pass, establish human approval, or submit anything to the course portal.

GitHub CI is a separate compatibility result tied to the pull-request commit. Consult the PR checks for its actual status; this local record does not predeclare a CI or review outcome.
