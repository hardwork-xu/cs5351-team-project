# Project Topic / 项目选题

> **Recommendation / 推荐方案:** Task-Aware Agent Instruction Compiler  
> **Status / 状态:** Provisional — pending Week 3 professor consultation / 暂定，第三周与教授交流后确认。

This is the current recommendation prepared after reviewing the repository. It is not a final team vote or professor approval. Earlier notes call this direction **ContextForge**, Xu Yixian's second proposal; this page uses a descriptive working title.

本页是检查仓库后整理的推荐方案，不代表已最终投票通过或获教授批准。它对应原来的第二个选题 ContextForge，现用描述性标题说明项目内容。

## What Would We Build? / 到底做什么？

An AI coding assistant may receive many project rules. For a specific task, some rules matter, some are unrelated, and some point to outdated files. We propose a small tool that prepares the relevant instructions and explains its choices.

例如：让 AI 修改登录接口时，它应看到后端规范、登录安全要求和测试要求，而不必同时阅读无关的页面配色说明。工具会整理出“这次任务要看的说明”，保留必须遵守的规则，并告诉使用者每条规则来自哪里、为什么保留或排除。

**English pitch:** We propose a local tool that compiles repository instructions into a task-specific context, preserves mandatory rules, and produces an auditable explanation of what was included, excluded or flagged for review.

## Why This Direction? / 为什么推荐它？

- The original Week 1 minutes tentatively favor Xu Yixian's second proposal; Liu Bo's submission also supports it. This recommendation follows that documented preference, without claiming unanimous agreement.
- A Python command-line MVP can be developed and tested locally without training a model or building a large web application.
- The proposal has clear engineering work: parsing, scope selection, validation, budgeting, reporting and testing. The innovation still needs to be justified to the professor.

第一周已有这个倾向，Liu Bo 的材料也明确支持；实现可以从小型本地工具开始。相比依赖大量外部数据或用户实验的方向，它更适合先做出可重复演示的原型，但“创新是否足够”仍需要教授确认。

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

两个初步非功能目标：限定规模与测试环境下的处理速度，以及相同输入下结果一致、每项判断能追溯来源。是否采用这些具体指标，第三周再确认。

## Original Proposals / 组员原始材料

These are research inputs, not meeting transcripts or implemented features. Original files are preserved; upload dates do not necessarily equal the week when the work was done.

以下是讨论依据，不是逐字会议记录，也不代表功能已实现；原文件保持不变，上传时间不等于实际工作时间。

- **Xu Yixian:** [original three candidates](https://github.com/hardwork-xu/cs5351-team-project/blob/0c26de519927a5adc47f5201ccc9f87e4c433b20/docs/topic-selection.md) — dependency provenance (SlopFence), task-aware instructions (ContextForge), and test quality through mutation testing (MutantGate).
- **Li Sihan:** [proposal file](../week%201_Li%20Sihan) — contribution/activity dashboard, commit/PR writing helper, and documentation–code consistency.
- **Chang Ming:** [proposal file](../week1_Chang%20ming) — code-change risk review and development-environment compatibility.
- **Liu Bo:** [proposal file](../week1_Liu%20bo.md) — support for the second original topic, with a bounded Python/Markdown/CLI implementation.
- **Ou Ziran:** [proposal file](../week1_Ou%20ziran) — prioritizing technical debt using code metrics and change history.
- **Zheng Shitao:** [initial research](../week1_zheng%20shitao/CS5351项目选题调研报告.md), [recent-tool investigation](../week1_zheng%20shitao/CS5351近期GitHub创新项目补充调查.md), [eight candidate directions](../week1_zheng%20shitao/CS5351_八领域选题讨论_2026-09-05.md), and [implementation notes](../week1_zheng%20shitao/CS5351_八议题实现策略与基础知识.md) — review-evidence budgeting, requirement-evidence freshness, change-aware API testing, performance regressions, contextual code smells, technical debt, sprint risk and architecture exceptions.

Other directions remain research references, not parallel project commitments. No new scoring table is used to make the recommendation.

其他方向保留为调研参考，不同时开展多个项目；本次推荐不采用评分表。

## Week 3 Professor Consultation / 第三周与教授交流

1. Is this contribution sufficiently distinct from existing instruction tools?
2. Is the bounded MVP substantial enough for six members and the remaining course time?
3. Are the baselines, two proposed NFRs and evaluation cases appropriate?

After feedback, confirm the topic and scope, divide tasks among the six members, and record owners, deadlines and sprint estimates. No individual assignments or professor feedback have been recorded yet.

交流后再确认选题、范围和六人分工，补上负责人、截止时间和冲刺估算；目前不预填这些决定。
