# Week 03 Work and Meeting Record / 第三周工作与会议记录

> **Outcome / 结果:** Task-Aware Agent Instruction Compiler selected / 已选定该方向，原名 ContextForge。

- Meeting / 组会: **2026-09-15, Tuesday / 周二**
- Participants / 参加人员: **All six members / 全体六人**
- Decision source / 决策依据: the leader confirmed on 2026-09-21 that this topic was selected in Week 3 / 组长于 9 月 21 日确认第三周已定题。
- Professor feedback / 教授反馈: detailed comments not provided / 尚未提供具体意见。

## Discussion and Decision / 讨论与决定

Following the feasibility and innovation comparisons in Weeks 1–2, the team selected **Task-Aware Agent Instruction Compiler**, corresponding to Xu Yixian's original second proposal.

前两周比较各方向后，第三周已选定原第二个选题。当前主线是：为 AI 编程任务整理相关项目说明，保留重要规则，并提供来源与处理理由。

Other topics are now [archived as inactive alternatives](../topic-archive.md), with the original documents intact. The confirmed topic does not automatically approve every MVP detail, NFR threshold or proposed personal assignment. No vote count, individual speech or specific professor endorsement is inferred.

其他方向只归档、不删除。已确定选题，不等于功能细节、指标和六人分工都已通过；未提供的投票、逐人发言和教授原话不补写。

## Six-Member Work and Asynchronous Discussion / 六人工作与异步讨论

These summaries come from the leader's report and member submissions. Documents uploaded after the meeting are later written contributions, not evidence that every detail was discussed on September 15.

以下区分组会结果与会后书面材料，不将后上传的方案倒写为 9 月 15 日已经讨论通过的内容。

- **Xu Yixian:** confirmed the Week 3 topic decision, coordinated the shared records, and merged the implementation-proposal [PR #3](https://github.com/hardwork-xu/cs5351-team-project/pull/3) / 确认选题、协调记录并合入落实方案文档。
- **Zheng Shitao:** documented the proposed MVP, interfaces, six work packages, risks and evaluation; later merged Liu Bo's [PR #4](https://github.com/hardwork-xu/cs5351-team-project/pull/4). His interest in package F or D is not an accepted assignment / 整理架构与落实方案，F 或 D 为个人意向。[Original proposal](../../week3_zheng%20shitao/ContextForge_待确认落实方案.md).
- **Liu Bo:** compared ContextForge with EnvGuard, supported the selected direction and proposed taking package B (reading/scope) with initial fixtures; implementation and task acceptance are not yet evidenced / 比较后支持已选方向，提出读取与作用域模块意向，尚不能写成已完成开发。[Original note](../../week3_Liu%20bo.md).
- **Chang Ming:** refined EnvGuard's detection-first scope and evaluation baseline, and described switching effort to ContextForge if selected / 收窄 EnvGuard 范围、提出对照验证方法，并说明定题后转入正式方向。[Original note](../../week3_chang%20ming).
- **Li Sihan:** submitted EnvGuard tool/literature research, a proposed pipeline and test cases; preserved as alternative-topic research / 提交环境冲突方向的调研、流程和测试设想，作为未采用方向材料保留。[Original report](../../week3_Li%20Sihan).
- **Ou Ziran:** attendance is leader-confirmed; no separate Week 3 individual deliverable is present in the reviewed repository / 已确认参加组会，当前仓库未见第三周个人成果，不代写。[Earlier contribution](../../week1_Ou%20ziran).

Li Sihan's report describes EnvGuard as selected, whereas the leader's latest confirmation selects ContextForge. The original report is unchanged; the discrepancy is explained in the [archive](../topic-archive.md).

Li Sihan 原文与最新定题信息不同，原文保留，统一状态以组长本次确认为准。

## Actual Repository Activity / 真实仓库活动

Dates below are publication/merge dates in Asia/Shanghai, not invented work sessions. Week 3-labelled submissions uploaded on September 21 retain that date.

以下为真实上传或合并日期，不是推测的工作时段；9 月 21 日上传的第三周材料仍按 9 月 21 日记录。

- **2026-09-15:** Liu Bo's Week 1 note merged via [PR #1](https://github.com/hardwork-xu/cs5351-team-project/pull/1); shared Week 1–2 documentation updated in [c18eae4](https://github.com/hardwork-xu/cs5351-team-project/commit/c18eae49233723ca864f89dad8da0049d3c5c3bf).
- **2026-09-20:** Zheng Shitao opened [Issue #2](https://github.com/hardwork-xu/cs5351-team-project/issues/2) and submitted the implementation proposal; [PR #3](https://github.com/hardwork-xu/cs5351-team-project/pull/3) was merged.
- **2026-09-21:** Chang Ming uploaded his [analysis](https://github.com/hardwork-xu/cs5351-team-project/commit/b898162309d6a84f2ba93d43a16c3f85a3fc87ca); Li Sihan uploaded the [current report](https://github.com/hardwork-xu/cs5351-team-project/commit/5b96a256a3e21c55a2ff5786b3d807204ea1a63d); Liu Bo submitted and revised his Week 3 note in [PR #4](https://github.com/hardwork-xu/cs5351-team-project/pull/4), subsequently merged.

These are documentation activities. A merged proposal is not proof of implementation, formal technical approval or passing product tests.

这些证明了真实的文档维护，不等于代码完成、方案全获批准或产品测试通过。

## Next Actions / 下一步计划

- Agree on a small end-to-end example and shared Rule/TaskSpec interfaces.
- Confirm the A–F owners and reviewers; Liu Bo's B and Zheng Shitao's F/D preferences are inputs, not assignments.
- Confirm the supported format subset, budget unit, NFR thresholds and acceptance tests.
- Create actual development tasks with owners, estimates and completion conditions; start recording real remaining work in [Sprint 1 burndown](../burndown/sprint-1-burndown.csv).

下一步是落实接口、分工和验收，再开始开发与记录真实进度。具体负责人、截止时间与估算尚未确认；本次不预填完成状态。
