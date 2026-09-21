# Project Topic / 项目选题

> **Confirmed topic / 已确认选题:** Task-Aware Agent Instruction Compiler
>
> **Status / 状态:** Selected in Week 3; confirmation reported by the team leader on 2026-09-21 / 第三周已确认，组长于 9 月 21 日补充确认。

This is Xu Yixian's original second proposal, previously called **ContextForge**. The topic is confirmed. Detailed MVP choices, work-package assignments and NFR thresholds below remain proposals until explicitly agreed; no specific professor feedback or vote count has been provided.

已确认的是选题方向。以下功能细节、分工和非功能指标仍需落实；没有提供的教授原话或投票结果不代写。另见 [Week 3 record / 第三周记录](weekly/week-03.md) 和 [archived alternatives / 未采用方向归档](topic-archive.md)。

## What Would We Build? / 到底做什么？

An AI coding assistant may receive many project rules. For a specific task, some rules matter, some are unrelated, and some point to outdated files. We propose a small tool that prepares the relevant instructions and explains its choices.

例如：让 AI 修改登录接口时，它应看到后端规范、登录安全要求和测试要求，而不必同时阅读无关的页面配色说明。工具会整理出“这次任务要看的说明”，保留必须遵守的规则，并告诉使用者每条规则来自哪里、为什么保留或排除。

**English pitch:** We propose a local tool that compiles repository instructions into a task-specific context, preserves mandatory rules, and produces an auditable explanation of what was included, excluded or flagged for review.

## Rationale / 选题依据

- The Week 1 record tentatively favored the second proposal. Liu Bo's Week 1 and Week 3 notes support it, and the leader has now confirmed the Week 3 selection. No unanimous vote is implied.
- A Python command-line MVP can be developed and tested locally without training a model or building a large web application.
- The proposal has clear engineering work: parsing, scope selection, validation, budgeting, reporting and testing. Its contribution still needs to be demonstrated through comparison and evaluation.

第一周已有这个倾向，Liu Bo 的材料持续支持，组长已确认第三周定题。先做本地可测试原型；选题确认不等于创新效果已经得到证明。

See the [Week 1 record](weekly/week-01.md) and [Liu Bo's proposal](../week1_Liu%20bo.md).

## Proposed MVP / 建议的最小版本

1. Read AGENTS.md and GitHub .instructions.md files in a Python project; preserve source paths and line references.
2. Accept an explicit task type and changed-file list. Use documented scope rules and a small team-defined configuration, not unrestricted natural-language understanding.
3. Keep mandatory and uncertain rules conservatively; applicable rules are retained unless explicitly marked optional. Select optional relevant sections within a fixed context budget; if required content exceeds the budget, report overflow instead of silently dropping it.
4. Flag missing referenced files and a small set of explicitly structured conflicts. Unclear meaning requires human review; the tool does not execute commands found in instructions.
5. Produce a Markdown instruction bundle and a JSON explanation; add a simple GitHub Actions integration after the local version works.

第一版只做“读取说明 → 按任务筛选 → 检查明显问题 → 输出带来源的结果”。不自动改代码、不训练模型、不承诺能理解和解决所有自然语言冲突，也不做复杂网页。

Initially evaluate the generated bundle offline. Any later agent demo must document how the bundle is supplied without also loading all original instructions; a smaller generated file alone does not prove lower total token use or cost.

先独立测试生成结果。后续接入 AI 时，需要避免“原始说明全部加载，再额外加入精简说明”；生成文件变短不等于实际总 token 或费用下降。

Proposed architecture: separate the file readers, rule checks, selector and report writer. A deterministic local core keeps results reproducible and avoids a required paid model service.

建议将读取、检查、筛选、报告四部分分开，先用确定性的本地逻辑实现，便于分工和测试。

## Innovation and Evaluation / 创新点与验证方法

Repository-wide and path-specific instructions already exist in [GitHub Copilot](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/add-custom-instructions/add-repository-instructions). [VS Code also supports task-relevant instruction selection](https://code.visualstudio.com/docs/agent-customization/custom-instructions). Reading files or selecting by path alone is therefore not an innovation claim.

现有工具已经会读取说明、按路径或任务匹配，所以不能把这些功能本身称为原创。

The proposed contribution to evaluate is **budgeted selection with mandatory-rule preservation, conservative handling of uncertainty, and source-based explanations**. Whether this improves on existing approaches remains an open question.

拟验证的改进是：在有限长度内保留重要规则，遇到不确定情况不擅自删减，并清楚解释筛选结果。这是待验证的方案，不是已证明的成果。

Compare three approaches on fixed repository/task examples: load all instructions; select by path only; use the proposed compiler. Have two members independently label required rules and resolve disagreements. Measure required-rule retention, irrelevant content retained, output size, warning accuracy and runtime. Agent task-success claims require separate controlled agent runs; shorter output alone is not evidence of better coding.

Two **proposed**, not yet achieved, non-functional requirements:

- **Performance:** p95 end-to-end local processing time at most 1 second across 30 measured runs after 5 warm-ups, with up to 100 instruction files and 1 MiB total instruction text. Fix and report the machine, Python version, tokenizer and fixture before testing; no network or model calls.
- **Reproducibility and traceability:** identical repository snapshot, task, configuration and tool version produce byte-identical outputs in 30 repeats; every inclusion, exclusion and warning links to its source and reason.

两个初步非功能目标：限定规模与测试环境下的处理速度，以及相同输入下结果一致、每项判断能追溯来源。具体指标仍需小组明确确认，当前未实测。

## Current Supporting Material / 当前落实材料

- [Zheng Shitao: Week 3 implementation proposal](../week3_zheng%20shitao/ContextForge_待确认落实方案.md) — proposed scope, interfaces, six work packages, test cases and evaluation.
- [Liu Bo: Week 3 feasibility and module preparation](../week3_Liu%20bo.md) — supports this direction and expresses interest in work package B, reading and scope matching.
- [Original research and archived alternatives](topic-archive.md) — preserves all earlier topics and member contributions, including the EnvGuard research.

这些原文保持不变。其中“待定”等表述反映作者当时的状态；最新选题状态以本页和第三周记录为准。Liu Bo 的工作包意向不等于已经正式分派。

## Decisions Still Needed / 接下来需要落实

1. Confirm the exact input-format subset, task types and budget unit.
2. Agree on shared data structures and a small end-to-end example.
3. Confirm the two NFRs, baselines and acceptance cases.
4. Agree on the six work-package owners, reviewers, deadlines and estimates, then create the real development Issues.

下一步围绕已经选定的项目落实范围和分工，不继续同时推进多个候选项目。具体教授反馈如有补充，记入当周记录；不把定题推断为所有技术细节都已获批。
