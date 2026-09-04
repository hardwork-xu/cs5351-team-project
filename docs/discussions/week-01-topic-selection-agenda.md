# Week 01 Topic Selection Agenda / 第 1 周选题确认议程

> **Status / 状态:** Planned for team discussion / 计划讨论  
> **Decision / 决定:** **TBD — no project topic has been selected / 待确认——尚未选定项目主题**  
> **Purpose / 目的:** Compare five candidate topics and confirm one bounded, innovative, and evaluable software-engineering project.

> **Integrity note / 记录说明:** This is pre-meeting material. It is not evidence that the meeting occurred, that the team approved a topic, or that implementation started.  
> 本文件是会前材料，不代表会议已经举行、团队已经确认选题或项目已经开始实施。

## 1. Recommended Discussion Scope / 建议讨论范围

Discuss the top three candidates in depth and keep Candidates 4–5 as strong backups:

1. **SlopFence**
2. **ContextForge**
3. **MutantGate**
4. **RefactorProof** — backup / 备选
5. **ActionSculptor** — backup / 备选

The order above is a previous research recommendation, not a team vote. The final result must come from the Week 1 team discussion.

以上顺序仅代表前期调研建议，并非小组投票结果；最终选题必须由第一周小组讨论确认。

## 2. Candidate Overview / 候选选题概览

| Rank | Candidate / 候选 | Proposed Tool / 拟开发工具 | Core Innovation / 核心创新 | Bounded MVP / 可控 MVP | Main Risk / 主要风险 |
| ---: | --- | --- | --- | --- | --- |
| 1 | **SlopFence** | A temporal and provenance-aware dependency gate for AI-generated Python code | Remembers whether a package previously did not exist and checks provenance instead of relying only on current availability | Python and PyPI; scan changed dependency declarations; CLI plus GitHub Action; never install packages | Historical package metadata may be incomplete |
| 2 | **ContextForge** | A compiler for minimal, task-specific, and verifiable repository instructions for coding agents | Executable rule verification, task-adaptive context selection, freshness tracking, conflict resolution, and provenance | Python repositories; support AGENTS.md plus one GitHub instruction format; CLI plus GitHub Action | Agent experiments may be costly and nondeterministic |
| 3 | **MutantGate** | A change-aware quality gate for AI-generated tests | Diff-aware and budget-aware mutation analysis that mechanically checks whether generated tests detect faults | Python and pytest; changed functions only; surviving-mutant report; optional validated test suggestion | Equivalent mutants and CI runtime may complicate evaluation |
| 4 | **RefactorProof** | A semantic-regression gate for human- and AI-written refactorings | Differentially executes old and new code, then reduces behavioural differences to understandable counterexamples | Selected Python functions with controlled inputs, outputs, exceptions, and side effects | General behavioural equivalence is difficult to establish |
| 5 | **ActionSculptor** | A least-privilege analyser and repair assistant for GitHub Actions | Infers required permissions, identifies excessive privileges, and proposes explainable minimal-permission patches | Selected GitHub Actions syntax and common API operations; patch plus evidence report | Dynamic or third-party actions may hide required permissions |

## 3. Candidate Details / 候选选题详情

### Candidate 1 — SlopFence

**Proposed title:** SlopFence: A Temporal and Provenance-Aware Dependency Gate for AI-Generated Code

- **Problem / 问题:** AI coding tools may suggest package names that do not exist. An attacker may later register one of those names, so a check that asks only “does it exist now?” can miss the original warning signal.
- **What we would build / 拟开发内容:** A CLI and GitHub Action that extracts newly added Python dependencies, checks PyPI metadata, tracks first-observed state, inspects package provenance, compares suspiciously similar names, and returns evidence-based PASS, WARN, UNKNOWN, or BLOCK results.
- **Innovation / 创新点:** Temporal memory, provenance-aware verification, explicit reason codes, and an UNKNOWN outcome when evidence is insufficient.
- **MVP boundary / MVP 边界:** Python and PyPI only; changed dependency files only; metadata inspection only; never install or execute an untrusted package.
- **Possible evaluation / 可评估方式:** Precision, recall, F1, detection of later-registered names, false-positive rate, evidence completeness, triage time, and p50/p95 latency.
- **Candidate NFRs / 候选非功能需求:** Security and performance.
- **Possible six-person split / 六人拆分参考:** Dependency parser; registry adapter; provenance analyser; risk engine; GitHub integration; benchmark, testing, and evaluation.

### Candidate 2 — ContextForge

**Proposed title:** ContextForge: Compiling Minimal, Task-Specific and Verifiable Repository Instructions for Coding Agents

- **Problem / 问题:** Coding agents may receive long, stale, irrelevant, or conflicting repository instructions, increasing cost and causing incorrect actions.
- **What we would build / 拟开发内容:** A tool that reads repository instruction files, normalises their rules, validates paths and commands, detects conflicts and staleness, selects only task-relevant instructions, and produces a token-bounded context capsule with provenance.
- **Innovation / 创新点:** Executable verification, task-adaptive instruction compilation, freshness tracking, conflict resolution, and an explanation for every kept or dropped rule.
- **MVP boundary / MVP 边界:** Python repositories; AGENTS.md plus one GitHub instruction format; deterministic CLI and GitHub Action; no model training and no full coding agent.
- **Possible evaluation / 可评估方式:** Task success, instruction-violation rate, irrelevant-context ratio, token cost, execution steps, completion time, and rule-detection precision/recall.
- **Candidate NFRs / 候选非功能需求:** Efficiency, trustworthiness, and reproducibility.
- **Possible six-person split / 六人拆分参考:** File parsers; rule normaliser; executable verifier; relevance selector/compiler; GitHub integration; task benchmark and evaluation.

### Candidate 3 — MutantGate

**Proposed title:** MutantGate: A Change-Aware Quality Gate for AI-Generated Tests

- **Problem / 问题:** A generated test suite may look convincing or reach high coverage while still failing to detect realistic faults.
- **What we would build / 拟开发内容:** A Python and pytest quality gate that identifies changed functions, generates targeted mutants, runs tests, reports surviving mutants, explains missing behaviours, and optionally accepts a suggested test only when execution proves that it passes the original code and fails the mutant.
- **Innovation / 创新点:** Diff-aware mutation, budget-aware mutant selection, concern-specific mutants, test-of-tests validation, and equivalent-mutant suppression.
- **MVP boundary / MVP 边界:** Python and pytest only; changed functions only; fixed CI time budget; CLI plus GitHub Action.
- **Possible evaluation / 可评估方式:** Mutation-score uplift, real-bug detection, concern-mutant kill rate, equivalent-mutant rate, flaky-test rate, CI latency, and optional API cost.
- **Candidate NFRs / 候选非功能需求:** Reliability, performance, and reproducibility.
- **Possible six-person split / 六人拆分参考:** Diff/impact analyser; mutation engine; test runner; flaky/equivalent-mutant handling; GitHub integration; benchmark and evaluation.

### Candidate 4 — RefactorProof

**Proposed title:** RefactorProof: A Counterexample-Generating Semantic Regression Gate for Human- and AI-Written Refactorings

- **Problem / 问题:** A refactoring or optimisation may claim to preserve behaviour while existing tests miss a regression.
- **What we would build / 拟开发内容:** A gate that compares old and new behaviour, including return values, exceptions, and selected object mutations; searches for differences; minimises a counterexample; and generates an executable pytest regression test.
- **Innovation / 创新点:** Counterexample search and reduction turn an abstract semantic difference into a small, reproducible test case.
- **MVP boundary / MVP 边界:** Selected Python functions and controlled data types; pull requests labelled as refactoring or optimisation; isolated execution.
- **Possible evaluation / 可评估方式:** Regression-detection precision/recall, real-bug revelation, counterexample size and reproducibility, and analysis runtime.
- **Candidate NFRs / 候选非功能需求:** Reliability, safety, and performance.
- **Possible six-person split / 六人拆分参考:** Old/new build runner; input generator; differential oracle; counterexample reducer; test generator and CI integration; benchmark and evaluation.

### Candidate 5 — ActionSculptor

**Proposed title:** ActionSculptor: Explainable Least-Privilege Repair for GitHub Actions

- **Problem / 问题:** GitHub Actions workflows may grant broader token permissions than their jobs actually require.
- **What we would build / 拟开发内容:** A workflow analyser that parses jobs and steps, infers the minimum permissions it can justify, identifies excessive privileges, and produces a reviewable patch with evidence and an explicit UNKNOWN result for unsupported actions.
- **Innovation / 创新点:** Explainable permission inference and conservative, evidence-backed repair rather than a simple static warning.
- **MVP boundary / MVP 边界:** Selected workflow syntax and a documented set of common official actions and API operations; no automatic merge or deployment.
- **Possible evaluation / 可评估方式:** Permission reduction, patch correctness, false-positive rate, workflow compatibility, explanation completeness, and analysis latency.
- **Candidate NFRs / 候选非功能需求:** Security, explainability, compatibility, and performance.
- **Possible six-person split / 六人拆分参考:** YAML parser; permission knowledge base; inference engine; patch generator; GitHub integration; dataset, testing, and evaluation.

## 4. Previous Research Snapshot / 前期调研参考

These preliminary judgements help start the discussion. They are **not** member scores, a vote, or a final decision.

以下评分只用于启动讨论，不属于成员评分、投票结果或最终决定。

| Candidate | Frontier Relevance | Innovation | 12-Week Feasibility | Evaluation Strength | Risk |
| --- | ---: | ---: | ---: | ---: | --- |
| SlopFence | 5/5 | 4.5/5 | 5/5 | 5/5 | Low–Medium |
| ContextForge | 5/5 | 5/5 | 4/5 | 4.5/5 | Medium |
| MutantGate | 5/5 | 4.5/5 | 4.5/5 | 5/5 | Medium |
| RefactorProof | 4.5/5 | 4.5/5 | 4/5 | 5/5 | Medium |
| ActionSculptor | 4/5 | 4/5 | 5/5 | 5/5 | Low |

## 5. Team Evaluation Criteria / 小组评估标准

Score each criterion independently from **1 (very weak / 很弱)** to **5 (excellent / 很强)** before discussing the results.

| Criterion / 评估项 | Weight | Question for Discussion / 讨论问题 |
| --- | ---: | --- |
| Software-engineering relevance / 软件工程相关性 | 10% | Does it solve a specific problem faced by developers or development teams? |
| Innovation and differentiation / 创新性与差异化 | 20% | Is the contribution more than an ordinary wrapper or clone? |
| MVP feasibility / 十二周可行性 | 15% | Can six students deliver a bounded, demonstrable MVP within three sprints? |
| Evaluation and testability / 可评估性 | 15% | Can we define baselines, datasets, acceptance tests, and measurable outcomes? |
| Architecture and NFR depth / 架构与非功能需求深度 | 15% | Can we compare design options for at least two measurable NFRs? |
| Six-person work decomposition / 六人任务拆分 | 10% | Can every member own meaningful, traceable, and interdependent work? |
| Demo clarity and user value / 演示效果与用户价值 | 10% | Can the problem and improvement be demonstrated clearly? |
| Risk, cost, and dependencies / 风险、成本与依赖 | 5% | Are data, API, compute, security, and schedule risks controllable? |
| **Total / 总计** | **100%** | |

**Weighted total / 加权总分:** sum of each criterion score divided by 5, then multiplied by its weight.

## 6. Team Scoring Matrix / 小组评分表

Enter the six members’ independent scores first, then record the team average below. Do not copy the research snapshot as the team result.

请先收集六位成员的独立评分，再把平均分填入下表；不要直接把前期调研评分当作小组结果。

| Candidate | SE Relevance 10 | Innovation 20 | Feasibility 15 | Evaluation 15 | Architecture & NFR 15 | Team Split 10 | Demo Value 10 | Risk 5 | Total /100 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| SlopFence | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD |
| ContextForge | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD |
| MutantGate | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD |
| RefactorProof | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD |
| ActionSculptor | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD |

## 7. Go/No-Go Questions / 必答问题

Before confirming a topic, the team should be able to answer **yes** to all of these:

- Is there a specific target user and an observable software-development problem?
- Can we build a demonstrable MVP within three sprints?
- Is the innovation clearly distinguishable from existing tools?
- Can we define at least two measurable NFRs and compare architectural options?
- Can we evaluate against a baseline using repeatable tests?
- Can six members receive meaningful and traceable work?
- Can we avoid unsafe execution, unlawful data use, and uncontrolled API cost?
- Can we state explicit non-goals to prevent scope creep?

确认选题前，小组应能对上述所有问题给出明确的肯定答案。

## 8. Suggested Meeting Procedure / 建议会议流程

1. Reconfirm the course constraints and decision criteria.
2. Give each candidate a short problem-and-MVP explanation.
3. Discuss Candidates 1–3 in depth and Candidates 4–5 as backups.
4. Let all six members score independently.
5. Average the scores and investigate any large disagreement.
6. Apply the go/no-go questions to the leading candidates.
7. Confirm one topic by the team’s agreed decision method.
8. Complete the decision record below before the meeting ends.

## 9. Meeting Decision Record / 会议决策记录

- **Meeting date / 会议日期:** TBD
- **Participants / 参与成员:** TBD
- **Recorder / 记录人:** TBD
- **Decision method / 决策方式:** TBD
- **Selected topic / 最终选题:** **TBD — no decision recorded / 待确认——尚无决定**
- **Runner-up / 第二选择:** TBD
- **Final rationale / 最终理由:** TBD
- **Rejected alternatives and reasons / 未选方案及理由:** TBD
- **Target users / 目标用户:** TBD
- **Initial MVP boundary / 初始 MVP 边界:** TBD
- **Explicit non-goals / 明确不做的内容:** TBD
- **At least two candidate NFRs / 至少两个候选 NFR:** TBD
- **Proposed evaluation baseline / 初步评估基线:** TBD
- **Dissent or unresolved concerns / 不同意见或未解决问题:** TBD

## 10. Follow-up Actions / 后续任务

Create Issues only after the team confirms the topic and the action.

只有在小组确认选题和具体行动后，再创建相应 Issues。

| Planned Action / 计划行动 | GitHub Issue | Owner | Due Date | Status |
| --- | --- | --- | --- | --- |
| Confirm the project problem statement | TBD | TBD | TBD | Not started |
| Validate related work and closest competing tools | TBD | TBD | TBD | Not started |
| Define MVP and explicit non-goals | TBD | TBD | TBD | Not started |
| Define at least two measurable NFRs | TBD | TBD | TBD | Not started |
| Prepare the Sprint 1 backlog | TBD | TBD | TBD | Not started |

## 11. Starting References / 初步参考资料

These links are starting points for team review, not a completed literature review.

- SlopFence: [USENIX Security 2025 research](https://www.usenix.org/conference/usenixsecurity25/presentation/spracklen) and [PyPI digital attestations](https://docs.pypi.org/attestations/)
- ContextForge: [Repository-level coding-agent context study](https://arxiv.org/abs/2602.11988), [context-file study](https://arxiv.org/abs/2606.15828), and [GitHub Copilot custom instructions](https://docs.github.com/en/copilot/concepts/prompting/response-customization)
- MutantGate: [mutation-testing study](https://arxiv.org/abs/2605.22175), [AI-generated test study](https://arxiv.org/abs/2506.02954), and [mutmut documentation](https://mutmut.readthedocs.io/en/latest/)
- RefactorProof: [semantic-regression research starting point](https://arxiv.org/abs/2410.16092)

## 12. Evidence Links / 证据链接

- Raw discussion record / 讨论原文: TBD
- Formal meeting minutes / 正式会议纪要: TBD
- Topic-confirmation Issue / 选题确认 Issue: TBD
- Week 1 record / 第一周记录: [week-01.md](../weekly/week-01.md)
