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

After real submissions, possible analysis includes completion and uncertainty counts, pre-discussion agreement, required-block retention, and the proportion of emitted body bytes labeled irrelevant. Report per-case numerators and denominators; keep uncertainty visible and preserve dissent. These analyses and conversion of four-state responses into evaluation labels are **future work, not implemented by packet preparation**. Existing evaluation labels accept required/irrelevant IDs only, and existing baseline human-label metrics remain null. Do not drop useful/uncertain answers or claim fair cross-method relevance metrics without an explicit validated analysis step.

## Reproduce the prepared packet — optional

With the package installed, run from `XuYixian/`:

```bash
python tools/prepare_human_review.py --output .contextforge-output/human-review-01
```

Use a new output directory on each run. Generation prepares cases, blank response forms, and provenance only; it does not collect or infer human judgments. Keep submitted forms outside regenerated packet directories. Reading the committed packet above requires no setup.

Use the committed corpus and recorded dependency versions (`requirements-dev.lock`). Generated text uses UTF-8/LF; tracked code/JSON fingerprints normalize checkout line endings, while embedded upstream source hashes preserve exact bytes. Hashes detect drift, not authorship or authenticity of a replacement corpus. Packet generation is offline; opening pinned source/license links requires repository access and a network connection. Output paths containing `..` are refused; use a direct path to a new directory.
