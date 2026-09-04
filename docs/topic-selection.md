# Week 01 Topic Selection / 第一周选题确认

> **Status / 状态:** Pending team discussion / 待小组讨论  
> **Final topic / 最终选题:** **TBD / 待确认**

This file contains three candidates only. It is discussion material, not a completed team decision.

本文件只保留三个候选选题；它是讨论材料，不代表小组已经作出决定。

## Three Candidates / 三个候选选题

| Candidate / 候选 | Problem and Tool / 问题与工具 | Innovation / 创新点 | Bounded MVP / 可控范围 | Evaluation / 评估方式 |
| --- | --- | --- | --- | --- |
| **1. SlopFence** | Detect suspicious Python dependencies suggested by AI coding tools | Remember whether a package previously did not exist and verify provenance, not only current availability | Python and PyPI only; scan changed dependency files; CLI plus GitHub Action; never install packages | Detection accuracy, false positives, evidence completeness, and latency |
| **2. ContextForge** | Compile long or conflicting repository instructions into a small task-specific context for coding agents | Verify rules, detect conflicts and staleness, and explain why each rule is kept or removed | Python repositories; support two instruction-file formats; CLI plus GitHub Action | Task success, rule violations, token reduction, and processing time |
| **3. MutantGate** | Check whether AI-generated tests can detect real faults instead of merely increasing coverage | Apply targeted mutation testing only to changed code and validate suggested tests through execution | Python and pytest; changed functions only; fixed CI time budget | Mutation-score improvement, bug detection, flaky-test rate, and CI time |

## Short Descriptions / 简短说明

### 1. SlopFence

**Full title:** SlopFence: A Temporal and Provenance-Aware Dependency Gate for AI-Generated Code

The tool checks a newly added package’s history, publisher or source evidence, and name similarity. It returns PASS, WARN, UNKNOWN, or BLOCK with clear reasons.

该工具检查新增依赖的历史、发布者或源码证据以及名称相似度，并给出带理由的 PASS、WARN、UNKNOWN 或 BLOCK 结果。

### 2. ContextForge

**Full title:** ContextForge: Compiling Minimal, Task-Specific and Verifiable Repository Instructions for Coding Agents

The tool reads files such as AGENTS.md and GitHub instruction files, verifies their rules, resolves conflicts, and produces only the context needed for the current task.

该工具读取仓库中的 AI 编程说明文件，验证规则、处理冲突，并只输出当前任务真正需要的上下文。

### 3. MutantGate

**Full title:** MutantGate: A Change-Aware Quality Gate for AI-Generated Tests

The tool creates small faults called mutants in changed code. A useful test should fail on the mutant but pass on the original code.

该工具在变更代码中生成小型故障（mutants）。有效测试应在原代码上通过，并在 mutant 上失败。

## Simple Team Scoring / 简单小组评分

Each member scores every criterion from 1 to 5. Add the five scores for a total out of 25.

每位成员对每项标准打 1–5 分，五项相加，满分 25 分。

| Candidate | Innovation / 创新 | Feasibility / 可行性 | Evaluation / 可评估性 | Architecture and NFRs / 架构与 NFR | Six-person split / 六人分工 | Total /25 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SlopFence | TBD | TBD | TBD | TBD | TBD | TBD |
| ContextForge | TBD | TBD | TBD | TBD | TBD | TBD |
| MutantGate | TBD | TBD | TBD | TBD | TBD | TBD |

## Questions to Answer / 讨论时需要回答

1. Who is the target user and what exact problem do they face?
2. What is the smallest MVP we can finish in three sprints?
3. What is genuinely innovative compared with existing tools?
4. Which two measurable non-functional requirements should we use?
5. How will the six members divide the work and evaluate the result?

## Final Decision / 最终决定

Complete this section only after the meeting.

本部分只在会议结束并确认结果后填写。

- Meeting date / 会议日期: TBD
- Participants / 参与成员: TBD
- Selected topic / 最终选题: **TBD**
- Reason / 选择理由: TBD
- MVP / 最小可行产品: TBD
- Two initial NFRs / 两个初步非功能需求: TBD
- Next action and owner / 下一步行动与负责人: TBD
- Meeting record / 会议记录: TBD
