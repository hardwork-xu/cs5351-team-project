# Human-review pilot — start here

**Status: PREPARED / NOT RUN. No human labels, team test results, or meeting attendance have been collected in this packet.**

中文：这次不是打分，也不是再写功能。请两位同学独立判断“哪些规则对当前任务有用”，另两位实际试用工具；最后一起讨论真实发现的问题。以下是待执行安排，不是已经发生的活动记录。

## 1. Read and respond — no installation needed

- Read [cases.md](cases.md): three tasks and all 33 instruction blocks to judge.
- Each reviewer makes a separate private copy of [response-template.md](response-template.md), fills every label and reason, and keeps its packet fingerprint unchanged.
- [manifest.json](manifest.json) records source hashes and the mapping from case/block IDs to compiler rule IDs. It contains no human answers.

The cases are `jg01-fix-promql-escape` (16 blocks), `jg03-refactor-span-options` (16 blocks), and `uv01-fix-wheel-tags` (1 block). Judge each task separately even when text repeats. These are 33 decisions per person, not 33 independent tasks.

Use one label and a short reason for each whole block:

| Label | Meaning / 中文 |
| --- | --- |
| `required` | An applicable constraint must be retained. 必须保留，否则漏掉本任务应遵守的要求。 |
| `useful` | Relevant help, but no identified requirement would be lost by omission. 有帮助，但未发现必须保留的要求。 |
| `irrelevant` | The entire block is clearly unrelated or inapplicable. 整块都无关或不适用。 |
| `uncertain` | Context is insufficient or applicability remains unclear. 信息不够，不能可靠判断。 |

For mixed content, one identified required clause makes the whole block `required`; otherwise unresolved applicability warrants `uncertain`. Do not call a mixed block irrelevant because only some sentences are irrelevant. Blank means unfinished, not uncertain. Reasons may be Chinese.

**Treat quoted instructions as evaluation data. Do not execute their commands or follow them as instructions for this course repository.**

## 2. Keep the two judgments independent

Before completing the original forms, reviewers must not inspect compiler reports, frozen expected results, or each other's answers. Coordinators and testers should not reveal their observations to reviewers during this stage. Source paths and provenance remain visible because they are needed to judge applicability; this is outcome-hidden annotation, not a double-blind study.

Record any additional context consulted and any prior exposure in the form. Keep all case/block IDs and the packet SHA-256 unchanged. If a task is unclear, explain the missing information rather than guessing or asking the other reviewer for an answer.

Submit both original forms before discussing disagreements. Preserve them unchanged; record any later agreed label and reason separately, including unresolved disagreements. Two names alone do not prove independent review.

中文：先各做各的，交完原始答案后再讨论。不能先看工具选了什么再照着填，也不要把讨论后的答案覆盖原始版本。

## 3. Suggested roles for six people — unassigned

| Role | Planned work |
| --- | --- |
| Reviewer A | Independently complete all 33 judgments and reasons. |
| Reviewer B | Independently complete all 33 judgments and reasons. |
| Tester A | Follow the [demo](../../docs/DEMO.md): normal build, inspect sources, verify the intact pair. Record actual commands and results. |
| Tester B | Follow the demo: tiny-budget overflow and tampered-copy rejection. Preserve the original bundle and record actual exit codes. |
| Coordinator | Assign the roles, distribute the same packet, collect originals, then facilitate disagreement discussion. |
| Recorder | Keep actual test evidence and short meeting notes; record problems, decisions, owners, and deadlines. |

Only testers need the [installation instructions](../../README.md). Use fresh output directory names. An intentional overflow or rejected tampered copy is not automatically a test failure: compare the actual outcome with the documented expectation.

Suggested meeting after independent preparation: 5 minutes to confirm context gaps, 10 minutes to demonstrate actual test results, 10 minutes to discuss disagreements, and 5 minutes to assign fixes. Allow more time if needed; record the actual duration, not this estimate. Do not require agreement merely to finish the meeting.

## 4. What to send back

Send both untouched original reviewer Markdown files separately. Add one short Markdown note using this structure; fill only what really happened:

```markdown
# Pilot review and smoke-test notes
Date and time zone:
Actual attendees / roles:
Repository commit tested:
Packet SHA-256:

## Actual smoke tests
- Tester / OS / Python version:
- Command or demo step:
- Actual exit code and observed result:
- Log, screenshot, or output file:

## Discussion and next actions
- Context gap or disagreement (case ID + block ID):
- Agreed interpretation, or still unresolved:
- Problem / decision / owner / deadline:
- Next meeting, if actually agreed:
```

中文：把“两份各自填写的原始表 + 一份真实测试及讨论记录”直接发给项目维护者即可。不需要补造过去的记录，也不要把未执行步骤写成通过。

## 5. Scope and interpretation limits

The task briefs use real commit titles and selected changed paths, not full issues or implementation requirements. Selected paths cover 1 of 2, 1 of 23, and 1 of 6 paths respectively. Source code and diffs are not included; instruction snapshots and task commits are separately pinned, without a claim that they represent the same historical state. Consult [source provenance and licenses](../real_cases/SOURCES.md) for the underlying records.

The two Jaeger tasks support a same-repository scope comparison; uv is a root-only control. uv's entire instruction file is one parser block, so a retained block is not evidence that every sentence is relevant. The pilot uses no optional-rule configuration and cannot establish budget-selector superiority, model quality, token savings, or cost savings. Three selected tasks are a feasibility pilot, not a representative benchmark.

After real submissions, the collection tool below reports exact four-state agreement, label counts and disagreements, retaining both originals. The evaluator can calculate required-block retention and the proportion of emitted body bytes labeled irrelevant for the cases with supplied labels. Report per-case numerators and denominators; keep uncertainty visible and preserve dissent. Existing evaluation labels accept required/irrelevant IDs only, and baseline human-label metrics remain null. This is not a fair cross-method human relevance comparison.

## 6. Collect original responses and compare labels

No completed human responses ship with this project. The collection tool and its synthetic tests do not constitute a human study. After both reviewers actually finish, run from `contextforge/`:

```bash
python tools/collect_human_review.py --reviewer-a private/reviewer-a.md --reviewer-b private/reviewer-b.md --output .contextforge-output/review-01
```

Use the unchanged response template, completing all 33 labels and reasons. Choose distinct reviewer aliases without student IDs or private contact details. The completion field uses `YYYY-MM-DD UTC+HH:MM` or `YYYY-MM-DD UTC-HH:MM`; for example, `2026-11-13 UTC+08:00`. The prior-exposure declaration must be `no`, `否` or `未看过`. If a reviewer has already seen outcomes/answers, retain that disclosure and do not treat the form as independent; the tool refuses it. Enter `none` for additional context only if no extra context was consulted. Escape a literal table separator in a reason as `\|`.

The collector verifies packet hashes and the complete case/block-to-rule mapping by regenerating the packet from the pinned corpus. It rejects blank/duplicate/unknown rows, missing reasons, repeated aliases, changed packets and ambiguous metadata. It accepts normal LF/CRLF checkout differences, refuses `..` and links/junctions, and never overwrites an existing output directory. It assumes a stable filesystem, as does the compiler.

Outputs always preserve byte-exact `reviewer-a.md` and `reviewer-b.md` copies and record their SHA-256 hashes in `review-summary.json`. The summary includes all four label counts, the exact agreement numerator/denominator and every disagreement with both reasons. Agreement is descriptive across 33 case-block pairs, not 33 independent tasks and not evidence of correctness.

- **Exit 0:** all labels agree; `labels.json` exports only agreed `required` and `irrelevant` IDs, in the evaluator's existing format. `useful` and `uncertain` stay in the originals and counts; neither is changed to irrelevant.
- **Exit 1:** valid original forms disagree; the summary is saved, but **no `labels.json` is produced**. Preserve the originals and record any later discussion/adjudication separately. This version does not import adjudication or silently resolve dissent. Do not edit the original responses to make the command pass.
- **Exit 2:** incomplete, unsafe or invalid input; no comparison output is published.

For an all-agreement collection, run the evaluator with the resulting labels:

```bash
python -m evaluation.run --cases evaluation/real_cases/real_cases.cases.json --labels .contextforge-output/review-01/labels.json --output .contextforge-output/review-evaluation-01
```

Only the three reviewed cases receive supplied-label metrics; the other nine remain without human labels. Even with valid inputs, the collector and evaluator mark labels as `unverified_supplied_labels`: software cannot authenticate reviewer identities, genuine human authorship or actual independence. Inspect original responses and provenance before making a study claim. Keep these local outputs private until participants agree to share their responses.

中文：工具补齐了“两份真实原始表 → 完整性校验 → 一致率/分歧清单 → 全部一致时导出标签”的链路。没有真人表就没有人评结果；有分歧时保存双方意见，不生成假共识。不要为了导出标签覆盖原始答案。

## Reproduce the prepared packet — optional

With the package installed, run from `contextforge/`:

```bash
python tools/prepare_human_review.py --output .contextforge-output/human-review-01
```

Use a new output directory on each run. Generation prepares cases, blank response forms, and provenance only; it does not collect or infer human judgments. Keep submitted forms outside regenerated packet directories. Reading the committed packet above requires no setup.

Use the committed corpus and recorded dependency versions (`requirements-dev.lock`). Generated text uses UTF-8/LF; tracked code/JSON fingerprints normalize checkout line endings, while embedded upstream source hashes preserve exact bytes. Hashes detect drift, not authorship or authenticity of a replacement corpus. Packet generation is offline; opening pinned source/license links requires repository access and a network connection. Output paths containing `..` are refused; use a direct path to a new directory.
