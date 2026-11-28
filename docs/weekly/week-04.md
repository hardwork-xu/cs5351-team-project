# Week 04 / 第四周

> **Status / 状态:** In progress — Monday, 2026-09-21 / 周一进行中。

- Next standing meeting / 下次组会: **2026-09-22, Tuesday — planned, not yet held / 周二计划召开，尚未召开**。
- Attendance and decisions / 出席与决定: record after the meeting / 会后再填写。
- Focus / 重点: organize the confirmed project and prepare implementation decisions / 整理已选项目，准备落实开发。

## Monday: Actual Activity / 周一已发生的活动

- **72610560:** uploaded the Week 3-labelled EnvGuard scope/evaluation analysis / 上传标注第三周的范围与评估材料。[Commit](https://github.com/hardwork-xu/cs5351-team-project/commit/b898162309d6a84f2ba93d43a16c3f85a3fc87ca).
- **72610270:** uploaded the current Week 3-labelled EnvGuard report / 上传标注第三周的技术调研材料。[Commit](https://github.com/hardwork-xu/cs5351-team-project/commit/5b96a256a3e21c55a2ff5786b3d807204ea1a63d).
- **72610640:** submitted and revised the Week 3 ContextForge note; **72610903** merged it / 提交、修订个人分析，由72610903合并。[PR #4](https://github.com/hardwork-xu/cs5351-team-project/pull/4).
- **72610767:** supplied the Week 3 topic confirmation and Tuesday/all-six meeting details, and requested this repository organization / 补充选题与会议信息，要求整理仓库。[Confirmation update](https://github.com/hardwork-xu/cs5351-team-project/commit/49a62d0869af6432f1a4b99ec07f5864268ec82d).
- Repository organization was performed with AI assistance at the leader's request: moved 12 member documents, separated archived research from current-project notes, repaired links and added the activity index / 本次由组长提出、AI 协助整理，不记为六人各自完成了一次维护任务。

September 21 is Week 4 Monday. Original member reports may label their work Week 3 or include September 21 in that range; their prose is retained, while actual upload dates are recorded here. No new individual work is attributed to 72610374 without a source.

9 月 21 日按当前进度列入第四周。保留成员原文的周次标签，但不把上传日期倒填回第三周；没有依据的个人活动不补写。

## Tuesday: Proposed Discussion / 周二待讨论

1. Confirm the smallest end-to-end example, supported formats and budget unit / 确认最小演示、格式范围与预算单位。
2. Agree on Rule/TaskSpec interfaces and acceptance tests / 统一接口和验收测试。
3. Confirm A–F work-package owners and reviewers; B and F/D are currently preferences only / 落实六人分工，现有 B、F/D 只是个人意向。
4. Agree on NFRs, estimates and deadlines, then create real development Issues / 确认指标、估算与期限后创建真实任务。

These are agenda suggestions, not meeting outcomes or assigned tasks.

以上仅为议程建议，不是已召开的会议结果，也不是已生效分工。

## Evidence Status / 当前证据状态

Research documents and their submission history are available. Product code and executable tests are not yet committed, and [Sprint 1 burndown](../burndown/sprint-1-burndown.csv) has no measurements. Add code, test results and observed remaining work when produced.

已有真实调研与提交记录；代码、测试和燃尽图数据仍待实际产生后补充。

## Addendum — 2026-10-06 / 补充记录（2026-10-06）

> Appended by 72610903 without altering the original text above; the September 22 meeting remains unrecorded because it has not been documented as held / 由72610903追加，未改动上文；9 月 22 日组会未见召开记录，不补写。

Solo engineering follow-up completed and recorded in [`contextforge/docs/VALIDATION.md`](../../contextforge/docs/VALIDATION.md) and [`docs/solo-progress.md`](../solo-progress.md) / 单人技术续作，证据见验证记录与个人进度文件：

- Windows 11 full acceptance run: 14/14 checks, 346 passed / 6 skipped (reasons recorded), p95 722.018 ms / Windows 完整验收通过。
- 12 frozen real-repository evaluation cases (next.js, jaeger, uv; pinned commits, licenses and hashes recorded) / 12 个真实仓库冻结评估案例。
- `.github/workflows/contextforge.yml` cross-platform CI configured and statically checked; **not yet run on GitHub** — awaiting authorized push / CI 已配置并通过静态检查，尚未实际运行。
- Three demonstrations re-run (normal / intact overflow / mismatched copy) with exit codes / 三类演示复跑并有退出码记录。
- Still outstanding / 仍未完成：teammate review and PR approval, a documented standing meeting, whole-team burndown data, human relevance labels, final report / 同学评审、组会记录、团队燃尽数据、人工标注与最终报告。
