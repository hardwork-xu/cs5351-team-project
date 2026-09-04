# CS5351 Team Project / CS5351 团队项目

Private collaboration repository for the CS5351 Software Engineering team project.
本仓库是用于 CS5351 软件工程团队项目的私有协作仓库。

## Current Status / 当前状态

* Team size: 6
  团队人数：6 人

* Project topic: To be selected
  项目选题：待确定

* Default branch: `main`
  默认分支：`main`

* Development approach: Agile, with at least three sprints
  开发方法：采用敏捷开发，至少完成三个冲刺周期

## Working Agreement / 团队协作约定

1. Create or reference a GitHub Issue for every planned task, user story, bug, and non-functional requirement.
   每一项计划任务、用户故事、软件缺陷和非功能性需求，都必须新建或关联一个 GitHub Issue。

2. Work on a short-lived branch; do not commit feature work directly to `main`.
   所有开发工作都应在短期分支上完成；不要将功能开发代码直接提交到 `main` 分支。

3. Open a Pull Request and request at least one teammate review before merging.
   合并代码前必须创建 Pull Request，并邀请至少一名团队成员进行代码审查。

4. Add or update tests for every behavior change.
   每当软件行为发生改变时，都必须添加或更新相应的测试。

5. Record the weekly standing meeting, sprint progress, burndown data, and evidence links.
   团队必须记录每周例会、冲刺进度、燃尽图数据以及相关工作证据的链接。

6. Keep all final-report claims traceable to commits, tests, Issues, Pull Requests, meeting records, or design decisions.
   最终报告中的所有工作说明和成果都必须能够追溯到相应的代码提交、测试、Issues、Pull Requests、会议记录或设计决策。

## Repository Structure / 仓库结构

| Path                 | Purpose                                          | 中文用途                  |
| -------------------- | ------------------------------------------------ | --------------------- |
| `src/`               | Product source code                              | 存放项目产品的源代码            |
| `tests/`             | Automated and manual test assets                 | 存放自动化测试和人工测试材料        |
| `docs/requirements/` | Functional requirements, user stories, and NFRs  | 存放功能需求、用户故事和非功能性需求    |
| `docs/decisions/`    | Architecture Decision Records (ADRs)             | 存放架构决策记录（ADRs）        |
| `docs/meetings/`     | Weekly standing-meeting minutes                  | 存放每周团队例会的会议纪要         |
| `docs/sprints/`      | Sprint goals, plans, reviews, and retrospectives | 存放各冲刺周期的目标、计划、评审和回顾记录 |
| `docs/burndown/`     | Burndown data and exported charts                | 存放燃尽图数据和导出的图表         |
| `docs/evidence/`     | Weekly evidence index for the final report       | 存放用于最终报告的每周工作证据索引     |

## Evidence Rule / 工作证据记录规则

Evidence should be added continuously, not reconstructed near the deadline.
工作证据应在项目进行过程中持续记录，而不应在临近截止日期时重新拼凑。

At the end of every week, create one evidence record linking to the relevant Issues, Pull Requests, commits, test results, meeting minutes, burndown snapshot, and architectural decisions.
每周结束时，应创建一份工作证据记录，并在其中关联相关的 Issues、Pull Requests、代码提交、测试结果、会议纪要、燃尽图快照和架构决策。

## Technology Stack / 技术栈

The stack, license, `.gitignore`, CI workflow, and deployment configuration will be added after the team selects the project topic.
团队确定项目选题后，将补充技术栈、软件许可证、`.gitignore`、持续集成工作流和部署配置。
