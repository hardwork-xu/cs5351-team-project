# Topic Archive / 未采用选题归档

> **Status / 状态:** Inactive alternatives, archived after the Week 3 topic decision / 第三周定题后，以下方向不作为本项目主线。

The selected project is [Task-Aware Agent Instruction Compiler](topic-selection.md), originally ContextForge. This archive preserves the other ideas through short summaries and links to their full original documents. No member file has been deleted, moved or rewritten.

本文件是“索引式归档”：保留选题内容与原始文件入口，原件仍在原位置。未采用不代表调研无价值，也不代表小组对每个选题做过正式投票。

## Xu Yixian: Original Alternatives / 组长原候选

- **SlopFence — dependency provenance gate:** check suspicious Python dependencies using package history and provenance evidence; proposed output was PASS, WARN, UNKNOWN or BLOCK with reasons. The bounded idea used PyPI, a CLI and CI integration without installing scanned packages.
- **MutantGate — mutation-testing quality gate:** introduce small faults into changed Python code and check whether tests catch them; the proposal focused on changed functions and a fixed time budget rather than coverage alone.

中文：分别是“检查 AI 推荐的依赖是否可疑”和“检查测试是否真的能发现错误”。两者均归档，不再与已选项目并行开发。

[Full original three-topic document / 原三选题全文](https://github.com/hardwork-xu/cs5351-team-project/blob/0c26de519927a5adc47f5201ccc9f87e4c433b20/docs/topic-selection.md). The second topic in that historical document is the selected project, not an archived alternative.

## Li Sihan / 李思翰的调研

- **GroupDev Insights:** contribution/activity dashboard and weekly-report generation.
- **CommitPilot:** assistance with commit messages, PR descriptions and contribution conventions.
- **DocSync:** detect inconsistencies between documentation and code.
- **EnvGuard:** Week 3 research on environment-conflict detection, configuration parsing and possible validation cases.

Originals / 原件: [Week 1](../week%201_Li%20Sihan) · [Week 3 EnvGuard report](../week3_Li%20Sihan).

The Week 3 report says EnvGuard had been selected. This conflicts with the leader's latest confirmation of ContextForge. The original wording is preserved as the author's record; it does not override the current team topic.

第三周原文有“确定 EnvGuard 方向”的表述，与组长本次确认不同。原文不改写，统一项目状态以已确认的 ContextForge 为准。报告中的技术与文献结论未在此次归档中独立核验，不作为本项目已验证结果。

## Chang Ming / 常铭的调研

- **RepoGuard:** identify code-change and review risks.
- **EnvGuard:** detect and explain Python/dependency/environment conflicts before attempting broader environment automation.

Originals / 原件: [Week 1](../week1_Chang%20ming) · [Week 3 comparison and scope discussion](../week3_chang%20ming).

The Week 3 note compares EnvGuard with ContextForge and states that work should switch to the selected project if ContextForge is chosen. Its problem-definition and evaluation ideas remain useful references, not implemented features.

第三周已明确比较两个方向，并提出若最终选 ContextForge，就不再单独推进 EnvGuard；这些调研作为比较依据保留。

## Ou Ziran / 欧子然的调研

**Technical Debt Prioritizer:** prioritize maintenance work using code metrics, change history and related debt indicators.

Original / 原件: [Technical Debt Prioritizer proposal](../week1_Ou%20ziran).

## Zheng Shitao / 郑世涛的调研

- [Initial research](../week1_zheng%20shitao/CS5351项目选题调研报告.md): ReviewFocus, DiffLens, HookPilot, UpdateWeaver, TestBudget and LeakTrace — review assistance, checks, dependencies, tests and security.
- [Follow-up investigation](../week1_zheng%20shitao/CS5351近期GitHub创新项目补充调查.md): EvidenceBudget, FindingLineage and Adaptive Verification Planner — evidence-based review selection, finding tracking and verification planning.
- [Eight directions](../week1_zheng%20shitao/CS5351_八领域选题讨论_2026-09-05.md): TraceFresh, ReviewBudget, ChangeBudget, PerfDelta, ContextSmell, DebtBudget, SprintRisk and ArchException.
- [Implementation background for those eight directions](../week1_zheng%20shitao/CS5351_八议题实现策略与基础知识.md).

这些是保留的历史候选材料。原文中的推荐、评分、拟议日程与技术判断不等于当前决定，本次不新建评分表。

Zheng Shitao's [Week 3 ContextForge implementation proposal](../week3_zheng%20shitao/ContextForge_待确认落实方案.md) supports the selected topic and remains active discussion material; it is not a rejected proposal.

## Supporting Records, Not Rejected Topics / 支持已选方向的材料

Liu Bo's [Week 1](../week1_Liu%20bo.md) and [Week 3](../week3_Liu%20bo.md) notes support the selected direction. They remain available here for a complete research trail and are not classified as rejected work.

For the state before this update, see the [pre-confirmation topic page](https://github.com/hardwork-xu/cs5351-team-project/blob/2974a0bd03a0cc506b4edb558612d90928144fbf/docs/topic-selection.md). Original upload history is retained; archiving does not change contribution dates or authorship.

历史原件、作者和上传时间全部保留。归档只是明确“当前不做什么”，不抹掉任何成员的工作。
