# Task-Aware Agent Instruction Compiler

CS5351 Software Engineering · Six-member team project / 六人小组项目

ContextForge compiles repository instructions for an AI coding task. It preserves required rules, selects optional rules within a byte budget, and produces a report that traces each rule to its source.

ContextForge 按编程任务整理仓库指令，保留必需规则，在字节预算内选择可选规则，并在报告中标明每条规则的来源。

English | [中文](README_ZH.md)

![Offline viewer with the synthetic login example](docs/final/viewer.png)

Actual local viewer output; synthetic demonstration data.

## Run and submit

The active package is **contextforge/**. Use Python 3.11+:

```bash
cd contextforge
python -m pip install -e ".[dev]"
python -m contextforge build --repo examples/login_demo --task fix --changed src/auth/login.py --budget 4096 --out-dir .contextforge-output/quickstart
python -m contextforge verify --report .contextforge-output/quickstart/report.json --bundle .contextforge-output/quickstart/bundle.md
```

Open the [offline viewer](contextforge/tools/report_viewer/index.html) and select both generated files. Existing output directories are refused.

```mermaid
flowchart LR
  A[Instructions and policies] --> C[Read and resolve scope]
  B[Task and changed paths] --> C
  C --> D[Preserve required and uncertain rules]
  D --> E[Select optional rules within byte budget]
  E --> F[Bundle and digest-bound report]
  F --> G[Verify and inspect offline]
```

- [Course report](docs/final/REPORT.md), [PDF](docs/final/REPORT.pdf), [offline slides](docs/final/PRESENTATION.html) and [seven-minute script](docs/final/PRESENTATION.md)
- [Actual demonstration video and evidence](docs/final/DEMO_VIDEO.md)
- [Submission instructions](docs/SUBMISSION.md) and [Chinese course checklist](docs/final/SUBMISSION_ZH.md)
- [Local tests and CI scope](tests/README.md)
- [Final integration verification](contextforge/docs/FINAL_VALIDATION.md)
- [Human-review forms and result collection](contextforge/evaluation/human_review/README.md)
- [Team inputs still required](docs/final/TEAM_INPUTS.md) and [record corrections](docs/final/RECORD_CORRECTIONS.md)

The integration completes submission tooling and technical materials. Genuine sprint records, independent human responses, contribution agreement, individual reflections and final human approval remain separate course requirements. No absent results are represented as collected.

Current local verification: **442 tests pass; 14/15 acceptance checks pass**. The fixed-workload p95 is **1126.808 ms**, exceeding the original 1000 ms target; the mean is 897.578 ms. See the fresh verification record for all raw samples and remaining limitations.

## Historical progress / 历史进展

- Topic confirmed in Week 3 / 第三周已确认选题。
- **72610903 week6 — 2026-10-07 / 72610903, Week 6.** The personal follow-up extends [PR #7](https://github.com/hardwork-xu/cs5351-team-project/pull/7), retaining the team's implementation and attribution. [`contextforge/`](contextforge/README.md) is the **single active code entry**. The follow-up adds the Windows test fix, compatibility CI, 12 frozen real-repository cases, byte-exact source validation, complete scope exclusions, and upstream license/NOTICE copies. [GitHub CI](https://github.com/hardwork-xu/cs5351-team-project/actions/runs/37505404589) passes all six jobs, including real cases on Ubuntu, Windows and macOS with Python 3.12. See [Week 6 contribution](docs/members/week-06-72610903.md), [validation](contextforge/docs/VALIDATION.md), and [progress](docs/solo-progress.md) / 个人续作继承团队实现及署名，补齐 Windows 测试修复、跨平台 CI、真实案例及来源校验、许可材料。六个 CI jobs 已真实运行通过，包含三系统真实案例评估；人工评审及真实团队活动仍待完成。

### Historical snapshot / 历史快照

- **Week 4, Monday — 2026-09-21 / 第四周周一。**
- Research and implementation planning are documented; product implementation has not yet been committed / 已有调研与落实方案，尚未提交产品实现。
- Next standing meeting: Tuesday, September 22; not yet held / 下次组会为 9 月 22 日周二，尚未召开。

The three lines above describe the September 21 snapshot. A subsequent meeting record has not been supplied / 以上三条为 9 月 21 日当时状态，后续组会记录尚未提供。

## Start Here / 常用入口

- [Project brief / 当前项目说明](docs/project.md)
- [Team activity and weekly meetings / 六人活动总览与每周组会](docs/weekly/README.md)
- [Week 6 — 72610903个人续作](docs/members/week-06-72610903.md)
- [Week 4 — historical record / 第四周历史记录](docs/weekly/week-04.md)
- [GitHub guide / 组员操作指南](GITHUB-GUIDE.md)

## Repository Layout / 仓库结构

Member records use student IDs. The active package lives in `contextforge/`. 成员材料按学号标识，项目源码位于 `contextforge/`。

```text
contextforge/          Active ContextForge implementation and tests / 活跃实现与测试
src/               Pointer to the active implementation / 实现入口指引
tests/             Pointer to the active tests / 测试入口指引
docs/
  project.md       Current project / 当前项目
  weekly/          Work and meeting records / 每周工作与组会
  members/         Current-project personal notes / 当前项目个人材料
  solo-progress.md Personal follow-up evidence / 个人续作证据
  archive/         Earlier topics and reference material / 历史选题与参考材料
  burndown/        Sprint data / 冲刺数据
```

Member documents have been moved into the appropriate folders, not discarded. Read the [archive index](docs/archive/README.md) for earlier proposals. New contributions belong in docs/members/, not the repository root.

成员文件已分类归位，历史选题不再夹在主页。新个人材料放入 docs/members/，不要继续上传到根目录。

## Working Together / 协作方式

**Issue → Branch → Commit and Test → PR → Review → Merge → Weekly Record**

Team / 成员: 72610767 (leader), 72610903, 72610270, 72610374, 72610560 and 72610640.

Confirm module ownership and acceptance criteria before development. Keep actual work, tests and remaining-work observations in the weekly record; the burndown files currently have no measured data.

开发前确认分工和验收标准；按实际发生的工作更新记录。燃尽图目前尚无实测数据。
