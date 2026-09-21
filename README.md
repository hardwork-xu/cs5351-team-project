# CS5351 Team Project

Private repository for our six-person CS5351 Software Engineering project.

本仓库用于六人小组完成 CS5351 软件工程项目。

## Current Status / 当前状态

- **Selected topic / 已确认选题: Task-Aware Agent Instruction Compiler** (originally ContextForge).
- **Decision / 决策:** confirmed in Week 3, as reported by team leader Xu Yixian on 2026-09-21 / 组长于 9 月 21 日确认：第三周已定题。
- Team / 成员: Xu Yixian, Zheng Shitao, Li Sihan, Ou Ziran, Chang Ming and Liu Bo.
- Meetings / 例会: Tuesdays; Weeks 1–3 attendance confirmed by the leader as all six members / 每周二；组长确认前三周全员参加。
- Progress / 进度: topic research and implementation planning; no product code or executable tests committed yet / 已有调研和落实方案，尚未提交产品代码或可执行测试。

## Start Here / 从这里开始

1. [Confirmed topic and proposed scope / 已确认选题与建议范围](docs/topic-selection.md)
2. Weekly work and meetings / 每周工作与组会: [Week 1](docs/weekly/week-01.md) · [Week 2](docs/weekly/week-02.md) · [Week 3](docs/weekly/week-03.md)
3. [Archived alternatives and original research / 未采用选题归档与原始材料](docs/topic-archive.md)
4. [Simple GitHub guide / 简明 GitHub 操作指南](GITHUB-GUIDE.md)

## Keep It Simple / 保持简单

- One file per week in [docs/weekly/](docs/weekly/), combining the meeting summary, personal contributions and evidence links / 每周只写一份，包含组会、个人工作和材料链接。
- The [topic archive](docs/topic-archive.md) marks unselected directions as inactive and links their original documents. Member uploads remain unchanged in their original locations / 归档采用索引方式，原文件不删除、不移动、不改写。
- [src/](src/) and [tests/](tests/) hold implementation and tests when available / 开发后存放代码和测试。
- [docs/burndown/](docs/burndown/) holds the three sprint data files / 存放三个冲刺的燃尽图数据。
- Copy [week-template.md](docs/weekly/week-template.md) only when needed; no duplicate meeting file is required / 按需复制周模板，不重复建会议文件。

## Team Workflow / 团队工作流程

**Issue → Branch → Commit and Test → Pull Request → Review → Merge → Weekly Record**

**任务 → 分支 → 提交与测试 → 请求合并 → 组员审核 → 合并 → 周记录**

Agree on a task, owner and completion conditions; work on a branch, request a teammate's review, and link the actual PR, commit and test results in the weekly record.

先确定任务、负责人和完成标准，再分支开发、请组员审核，并把真实的提交和测试结果链接记入周记录。

## Next Step / 下一步

Use the [Week 3 implementation proposal](week3_zheng%20shitao/ContextForge_待确认落实方案.md) to agree on the MVP, module interfaces, six work-package owners and estimates. Topic confirmation does not automatically approve every detail of that individual proposal.

以第三周落实方案为基础，接下来确定最小功能、模块接口、六人分工和工作量。选题已确认，不等于方案中的所有细节和分工已经确认。

Burndown files still contain headers only. Start recording agreed estimates and observed remaining work; missing historical measurements stay missing.

燃尽图目前只有表头；后续记录真实估算和剩余工作，不补造过去的数据。
