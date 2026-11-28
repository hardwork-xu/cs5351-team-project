# CS5351 近期 GitHub 创新项目补充调查

> 用途：周六组会决策稿  
> 调研快照：2026-09-02  
> “近期”口径：主要考察 2025 年以后创建或 2026 年仍活跃的仓库；Star 会变化  
> 与课程文件的关系：课程 PDF 是约束与评分依据；本报告中的选题、比较和建议是针对用户请求所做的外部调研，不是老师原话

## 1. 结论先行

近期低 Star 项目里确实有真创新，而且它们改变了原来的选题判断：

1. **不能再把“多工具接入 + SARIF 归一化 + 去重 + 风险排序 + Top-K”本身当创新。** `Crosscheck`、`Adjudge`、`codegenie`、`P1 SAST+DAST Triage`、`revmux` 等已覆盖其中大部分。
2. **“代码图 + blast radius + 受影响测试 + 风险分”也已拥挤。** `CodeDecay`、`Augur`、`code-review-graph`、`OpenLore` 等已经做得较完整。
3. 仍有清晰空档：**在固定的人类审查时间/注意力预算内，怎样保守地合并异构 findings，并选择覆盖面广、重复少、期望收益最高的一组结果。** 现有项目通常只是按严重度截断、固定 `maxFindings`，或限制模型调用次数，并没有把最终人工审查集合建模为可复现的预算优化问题。
4. 因此首选应从宽泛的 ReviewFocus 收窄为：

> **EvidenceBudget：面向异构静态分析 findings 的证据约束、可拒答、预算感知多样性选择工具。**

这个方向不是做新扫描器，也不是训练模型；它把现成扫描器的结果变成一个有明确目标函数、基线、消融实验和端到端交付的开发者工具。它更符合老师“从可运行开源项目出发，实现原创/改进算法解决具体软件开发问题”的建议。

## 2. 老师的四条红线与 fork 边界

`Course Project` 第 9 页列出的四个反例是：

1. 电商系统；
2. 图书借阅系统；
3. 单独开发一个机器学习模型；
4. 开发训练机器学习模型的脚本。

第 10 页同时建议：从可运行的开源项目或允许插件开发的项目起步，最好有论文支撑，然后实现原创或改进算法，解决一个具体的软件开发问题。因此，**fork/插件/外置 sidecar 是允许甚至被鼓励的起点，但“换皮、接 API、加聊天界面”不是足够的技术创新。** 第 6 页还明确说明，没有技术创新与创造力不能获得 A+/A/A-；反过来，有创新也不自动保证 A，系统设计、实现、测试、评估、报告和团队过程仍要成立。

| 红线 | EvidenceBudget 检查 | 结论 |
|---|---|---|
| 电商系统 | 用户是 PR 作者、代码评审者和安全工程师 | 不涉及 |
| 图书借阅系统 | 交付物是 CLI/GitHub Check/SARIF sidecar | 不涉及 |
| 单独的 ML 模型 | 核心为确定性证据门控、保守聚类和约束优化 | 不涉及；不要把学习排序器设为核心 |
| 训练模型脚本 | 主路径无需训练；LLM 至多作为可替换输入分析器或解释层 | 不涉及；不要把 `bandit-triage` 式训练流程直接改成主项目 |

安全表述应是：“系统可以接收 AI 工具输出，但即使完全关闭 LLM，核心算法、演示和评测仍然成立。”

## 3. 近期低 Star 项目：最值得在组会上讨论的候选

以下 Star 是 2026-09-02 快照。公开可读不等于允许复制；没有完整许可证的仓库只应作为相关工作和思想来源。

| 项目 | 创建 / 最近 push；Star；许可 | 真正做了什么 | 对我们的意义 |
|---|---|---|---|
| [codegenie](https://github.com/0xPolygon/codegenie) | 2026-06-15 / 2026-09-01；7★；MIT | tree-sitter 符号索引、risk packet、并行 review、独立 verify，最后做 root-cause dedupe、rank、cap；有 typed artifacts、预算与阶段损失 telemetry | 最直接的撞题对象。简单“合并+排序+限额”不新；空档是确定性的效用/成本/覆盖优化 |
| [Crosscheck](https://github.com/applesnort/crosscheck) | 2026-08-05 / 2026-08-29；1★；MIT | 多 review lens、确定性 fan-out/dedupe/score/SARIF、BLOCK 复核、baseline、模糊行匹配、独立共识、校准与调用上限 | 证明“多源共识排序”已存在；其上限是 dispatch cost，不是最终人类审查集合的价值优化 |
| [Adjudge](https://github.com/takoneko8/adjudge) | 2026-06-26 / 2026-06-26；16★；MIT | 导入 Nuclei/SARIF/Trivy/Gitleaks/httpx，归一化、去重、跨工具关联、LLM FP triage、受控工具验证，并区分工具确认/AI 推断/无法验证 | 多扫描器 triage 已相当完整；单日提交使成熟度需要复核，适合作竞品而非首选基座 |
| [codeflow-solver](https://github.com/thomsonreuters/codeflow-solver) | 2025-09-26 / 2026-04-29；7★；README 称 MIT 但无 LICENSE | 把 SARIF `codeFlows` 的位置映射为 set cover，用 OR-Tools SCIP/CP-SAT 求覆盖所有数据流的最少候选修复点 | 低星项目中算法味最强。可借鉴“把工程痛点形式化为优化问题”；许可澄清前不可直接 fork |
| [bandit-triage](https://github.com/federicacurrodossi/bandit-triage) | 2026-07-18 / 2026-08-17；0★；无许可证 | 特征可解释的逻辑回归 + 小型 AST 反向污点分析，对 Bandit finding 估计 TP 概率；公开小规模留出评测 | 研究方法值得学，但范围和数据都小；直接围绕训练器开发还会靠近老师第 3、4 条红线 |
| [P1 SAST+DAST Triage](https://github.com/PyHackSecGP/p1-sast-dast-triage) | 2026-05-23 / 2026-09-01；0★；包元数据写 MIT、无完整 LICENSE | Semgrep/Bandit/ZAP/Trivy/Nuclei 统一 schema；精确行去重；跨工具加分；Ollama 标记疑似 FP 且失败时保留 finding | 是很好的简单基线；弱点是 exact-line identity 和启发式打分。许可补齐前不复制代码 |
| [tc-json-triage](https://github.com/craslaw/tc-json-triage) | 2026-03-09 / 2026-03-23；0★；Apache-2.0 | 将 CWE→STRIDE，再把 finding 与 Threat Composer 的威胁、资产、缓解状态做确定性相关性评分，并显式标 coverage gap | 机制窄、可审计、许可干净；若团队偏安全，可 fork 后做“缓解措施的代码路径验证” |
| [ca9](https://github.com/duriantaco/ca9) | 2026-02-28 / 2026-09-01；8★；MPL-2.0 | 结合 Python import/call graph、依赖层级、vulnerable API 和 coverage，输出 reachable/unreachable/inconclusive 证据 | “可达性+拒答”值得借鉴；当前主要是 Python SCA，不应宣称已解决通用 SAST 误报 |
| [Docker Agent Action](https://github.com/docker/docker-agent-action) | 2026-06-11 / 2026-08-25；7★；Apache-2.0 | PR review 用 commit SHA 维护生命周期；rebase/force-push 降级；path + 行号 ±3 + 标题相似度去重；重新评估 outdated thread | finding 的时态身份与增量评审很成熟；仍没有跨工具 root-cause identity 或硬人工预算优化 |
| [revmux](https://github.com/umputun/revmux) | 2026-07-26 / 2026-08-24；61★；MIT | 并行 find、集中 synthesize、分目录独立 verify；位置邻近合并；保留来源、模型、token 和 degraded 状态 | 产品工程扎实，但合成依赖模型、等价判定偏位置化；可作为“模型合成”基线 |
| [dxkit](https://github.com/vyuh-labs/dxkit) | 2026 年活跃；10★；MIT | deterministic stop-gate、旧债 baseline、graph impact、git-aware finding identity、证据纪元和不完整状态 | 证明“稳定身份+net-new gate”也已有实现；若做 lineage，必须覆盖跨工具/规则版本及 split/merge |
| [CodeDecay](https://github.com/SubmuxHQ/CodeDecay) | 2026-06-22 / 2026-08-23；7★；Apache-2.0 | 本地确定性 PR red-team；符号影响图；区分 runtime-covered、static-only、mocked、unproven test evidence；输出 SARIF | 适合当高价值上游信号和强基线；“多规则+SARIF+风险图”不能再当创新 |
| [Axiom Pentest Core](https://github.com/HQ-Axiom/axiom-pentest-core) | 2026-06-07 / 2026-08-31；0★；Apache-2.0 | 导入 SARIF/Burp/Nuclei/ZAP/GHAS/GitLab；五键去重、跨次 triage、hash-chain 审计、风险和报告 | 说明聚合、去重、状态沿用与审计已经产品化；可借 provenance receipt，不宜复制整体题目 |
| [Assay](https://github.com/emoss08/assay) | 2026 年活跃；1★；MIT | Go 包/行级 test-impact、共享进程 mutation testing、以代码指纹记录 flaky evidence、风险 = churn × uncovered lines，失败时安全回退 | 很好的验证思想矿：用定向测试/突变验证 finding；若纳入本项目，只做可选验证动作，避免范围失控 |
| [testless](https://github.com/itaywol/testless) | 2026-07-22 / 2026-08-02；3★；MIT | tree-sitter 函数图、结构 diff、保守测试超集；无法证明时退回全测并明确失败码 | “宁可保留，不猜测”的安全契约可迁移到 finding 合并和选择 |
| [Augur](https://github.com/CorvidLabs/augur) | 2026-06-09 / 2026-07-13；1★；MIT | 无模型：敏感路径、覆盖、churn、co-change、ownership、事故历史形成透明 prior，并按仓库历史校准 | 可作为 finding utility 的仓库级先验；不能让 file-risk 单项垄断预算 |
| [Safe MarketUniverses](https://github.com/pazare/safe-market-universes) | 2026-04-12 / 2026-07-09；1★；MIT | 在另一个领域研究“固定人工复核预算下该检查哪些决策”，用同预算 hindsight oracle 的 regret 评估；还公开撤回受 harness 泄漏影响的旧指标 | 不复用其金融/模型部分，只借鉴 **review-budget regret** 与诚实负结果方法 |
| [RPC-Triage](https://github.com/talha-nazeef-ahmed/RPC-Triage) | 2026-08-15 / 2026-08-26；12★；MIT | 从 Ghidra 无符号 NDR/RPC 证据构造两轴 AHP 排序，并为分数生成可追溯 receipt | 领域很窄，但展示了“每个分数都有证据收据”；可迁移到排序解释 |
| [better-code-review-graph](https://github.com/n24q02m/better-code-review-graph) | 2026-03-20 / 2026-09-02；66★；Apache-2.0 | 明确从 `code-review-graph` fork，修搜索、调用解析、模型体积、分页、hooks 和 CI | 证明 fork 的工程增强可以有价值；但仅做产品加固不足以单独支撑本课的“原创算法”要求 |

另有两类项目只适合作反例：只有 persona prompt + summarizer、缺少确定性 finding 引擎的 reviewer wrapper；以及没有许可证的仓库。它们可以帮助写 related work，却不应成为可分发 fork 的代码来源。

## 4. 最重要的查重结论

### 4.1 已经拥挤的主张

以下表述不要再写进 proposal 的“创新点”：

- “我们支持多个静态分析工具并统一成 SARIF”；
- “我们会对重复告警去重”；
- “多个模型/扫描器都认为有问题时提高分数”；
- “我们按 severity、confidence、changed lines 或 blast radius 排序”；
- “我们只显示 Top-K，节省 token 或评论数”；
- “我们给 finding 加 fingerprint，并跟踪 open/resolved/regressed”；
- “我们让 LLM 验证告警是否为误报”。

这些都能做，但只能算基础设施、基线或产品特性，不能作为唯一原创贡献。

### 4.2 仍然清晰的空档

现有近期项目很少同时回答下面四个问题：

1. 两个异构工具的结果在什么**证据条件**下才允许合并？
2. 证据不足时，系统是否可以**拒绝合并/拒绝下结论**，并把不确定性显式留给人？
3. 预算不是“10 条评论”而是“8 分钟或 4,000 字上下文”时，应该挑哪一组 findings？
4. 怎样用同预算 oracle、消融和人工裁决数据证明选择确实更好，而非只让界面看起来更整洁？

这正是 EvidenceBudget 的可防撞位置。

## 5. 推荐主项目：EvidenceBudget

### 5.1 一句话问题陈述

给定来自多个分析器的 findings 和固定的人类审查预算，选择一组**证据可信、根因重复少、风险覆盖广、审查成本可承受**的结果，同时对无法安全合并或判断的项明确 abstain。

### 5.2 原创核心

1. **Evidence-family gate**：先检查规则/CWE、AST symbol、source/sink、路径和版本证据是否兼容；证据冲突时禁止仅因文本相似而合并。
2. **Conservative clustering with abstention**：输出 confirmed merge、possible duplicate、distinct、unresolved 四态。置信不足时保留两条，防止过度合并吞掉真实问题。
3. **Human-budget optimizer**：为 finding cluster 建模期望效用、审查成本与冗余，在预算约束下最大化风险收益与组件/规则族/分析器/信任边界覆盖。首版可用贪心子模优化；若团队能力允许，再加入 ILP 对照。
4. **Decision receipt**：每次合并、拒绝合并、入选和被预算挤出都记录来源、证据、算法版本、成本与边际收益，可离线回放。

一个可放进 proposal 的简化目标是：

> 在 `Σ review_cost ≤ B` 的条件下，最大化 `expected_defect_utility + coverage_bonus − redundancy_penalty`。

其中 `review_cost` 用试测得到的阅读时间、上下文行数或评论字符估计，而不是让模型凭空报一个数。

### 5.3 为什么比简单 Top-K 更像研究贡献

- 固定 `K` 假设每条 finding 审查成本相同；现实中一条跨文件数据流可能比一条局部 lint 贵很多。
- 单分数排序不能表达“前五条全来自同一文件/同一规则”的冗余；组合优化可以表达覆盖和边际收益。
- 强制聚类会制造危险的 false merge；可拒答机制让系统错误可观察、可评估。
- regret 对比的是“相同预算下离最优选择差多少”，比展示一个漂亮风险分更有说服力。

### 5.4 最小可行系统

- 输入：Semgrep + Bandit + 至多一个额外 SARIF 工具；首版只支持 Python。
- 输出：CLI HTML/JSON 报告；Sprint 3 再接 GitHub Check。不要一开始做完整 Web 平台。
- 数据：约 25–40 个真实或人工注入缺陷的 PR，人工标注 root-cause cluster、是否真实、审查时间和风险类别；开发集与冻结盲测集分离。
- 核心 baselines：原始顺序、severity sort、confidence sort、exact-line dedupe + Top-K、普通相似度聚类 + Top-K、MMR/简单最大覆盖；可运行时再加入 Crosscheck/P1 输出。
- 去重指标：pairwise precision/recall/F1、cluster F1、false-merge rate、abstention coverage。
- 预算指标：weighted recall@minutes、utility@budget、oracle regret、规则族/组件覆盖、重复率。
- 工程指标：P95 时延、峰值内存、同输入输出稳定性、解析失败与降级行为。
- 必须有消融：去掉 evidence gate、去掉 abstention、去掉多样性、把时间预算换成固定 K，分别看损失。

### 5.5 三个 Sprint 的控制范围

**Sprint 1：证据和基线。** 跑通两种扫描器、统一 schema、精确去重 baseline；冻结标注规范、预算定义、数据切分和 stop rule。

**Sprint 2：唯一核心创新。** 完成 evidence gate、保守聚类和一个预算选择算法；做单元测试、属性测试和第一次消融。此时不要加聊天 UI。

**Sprint 3：可信交付。** GitHub Check/报告、盲测、8–12 人小型交叉用户实验、错误分析、复现实验脚本和 7 分钟演示。

建议 stop/re-scope 条件：Week 4 前若人工标注显示两个工具的重叠过少，放弃“跨工具去重”，保留预算选择；Week 7 前若时间成本无法稳定估计，改用上下文字符/行数作为预注册成本代理，不临时改主要指标。

## 6. 两个可接受的备选创新

### 6.1 FindingLineage：跨重构与工具版本的 finding 身份

目标是追踪 finding 在行移动、文件 rename、函数 rename/extract/inline、规则升级和工具更换后的连续性，并表示一对一、split、merge、unknown。比较 exact line、SARIF fingerprint、Crosscheck 的行号 ±3/Jaccard、Heimdall 的行 bucket 等基线。创新必须超过 `dxkit`：加入跨工具/规则版本实体对齐和 split/merge benchmark。

优点是完全确定性、红线风险最低、指标很清楚；缺点是 AST/Git 映射难度较高，最好只支持 Python 和 3–4 种重构。

### 6.2 Adaptive Verification Planner：预算内选择下一步验证

不是“让 LLM 再看一遍”，而是在 CPU/时间预算内选择重跑某规则、运行受影响测试、做安全 mutation/counterexample 或请求人工检查，并按边际信息价值决定下一步和停止时机。可借 `Adjudge`、`Assay`、`dsh-review` 的验证动作，但原创点必须是调度与停止策略。

该方向演示很强，但涉及不可信代码执行、沙箱和多种验证器，12 周风险最高，只有团队测试基础强时才选。

| 方向 | 防撞性 | 12 周可行性 | 评测清晰度 | 红线风险 | 建议 |
|---|---:|---:|---:|---:|---|
| EvidenceBudget | 5 | 4 | 5 | 1 | **首选** |
| FindingLineage | 5 | 3 | 5 | 1 | 最稳的算法型备选 |
| Adaptive Verification Planner | 4 | 2 | 4 | 2 | 强队高风险备选 |

## 7. fork 与“包装创新”的具体建议

### 7.1 最推荐的实现策略

**新建一个小型 SARIF sidecar，把现有仓库当依赖、输入源和 baseline，而不是直接 fork 一个大型 AI reviewer。** 这样最容易向老师展示原创模块、代码边界、消融和团队贡献。可用 [Microsoft SARIF Tools](https://github.com/microsoft/sarif-tools) 做格式处理参考，并把 Crosscheck、P1、CodeDecay 等作为对照。

### 7.2 如果一定要 fork

| 起点 | 适合度 | 必须新增的实质贡献 | 风险 |
|---|---:|---|---|
| Crosscheck（MIT） | 中高 | 替换其简单 score/cap，为人工时间预算实现可拒答聚类与约束选择，并做独立 benchmark | 与原项目重叠最高，必须清楚展示 upstream 与原创 diff |
| tc-json-triage（Apache-2.0） | 高，若选安全方向 | 验证 threat mitigation 是否真的覆盖 finding 的代码/数据流，再做 fail-closed 预算排序 | 范围会偏 AppSec，而非通用代码评审 |
| Docker Agent Action（Apache-2.0） | 中 | 只复用增量 review/lifecycle 层，原创做跨工具 identity 与预算选择 | 仓库功能广，容易被集成工作淹没 |
| dxkit（MIT） | 中，若选 lineage | 新增跨工具、跨规则版本、split/merge 与公开变换基准 | 现有 git-aware identity 已形成直接 prior art |
| ca9（MPL-2.0） | 中 | 将 `codeFlows`、测试覆盖与保守 abstention 扩到窄语言/漏洞族 | MPL 有文件级 copyleft；通用化容易失控 |

下列项目不要直接 fork：无 LICENSE 的 `bandit-triage`；LICENSE 文件缺失的 `codeflow-solver` 和 P1（除非作者补齐/授权）；PolyForm Noncommercial 的项目不应被称为标准开源基座；大型图平台和完整 AI reviewer 会让原创边界难以证明。

### 7.3 什么包装可以计入工程贡献，但不能冒充算法创新

- 新的 SARIF adapter、GitHub Check、缓存、失败恢复、配置和报告 UI；
- 更好的安装、跨平台、性能、测试和文档；
- 将上游模块组合成可运行端到端流程。

这些对课程的系统实现、NFR 和展示很重要，但要拿 A，仍需至少一个可独立评测的原创/改进机制。最保险的证据是：独立模块、设计文档、三个以上 baseline、冻结盲测集、消融、失败案例和可复现实验。

## 8. 组会上可以直接使用的提案

> 我建议把原来的 ReviewFocus 收窄为 EvidenceBudget。近期 GitHub 查重发现，多工具聚合、语义去重、共识评分、风险图和简单 Top-K 都已有 0 到几十 Star 的新项目，继续做通用 reviewer 很容易撞题。我们的核心问题是：在固定八分钟人工审查预算下，应该展示哪一组异构静态分析 findings？系统先用规则、CWE、AST symbol 和 source/sink 证据限制哪些结果可以合并；证据不足时拒绝强行聚类。然后把风险收益、审查成本、重复和组件覆盖建模为预算约束选择，并为每次合并和入选生成可回放收据。我们比较 severity、confidence、exact-line dedupe、普通 Top-K 和最大覆盖基线，用 false-merge rate、weighted recall at minutes 与 oracle regret 评估。核心不依赖模型训练，四条红线全部避开；现有 SARIF 工具只作为输入和基线，原创边界清楚。

组会要做的唯一关键决策：在 `EvidenceBudget` 与 `FindingLineage` 中选一个作为唯一主创新，不要把两者、验证调度、代码图和完整 Web 平台一次全做。

## 9. 周六前建议准备的五张证据图

1. 一张竞品能力矩阵：聚合、去重、验证、生命周期、风险图、固定 K、人工时间预算、abstain、regret。
2. 一个真实 PR：原始 30 条告警，精确去重后 22 条，证据聚类候选和冲突案例各 1 个。
3. 一个预算例子：同为 Top-5，但五条长数据流超过 15 分钟；预算算法选择 3 条局部问题 + 1 条高风险数据流，总计 8 分钟。
4. 一张目标函数与数据流图，明确上游开源模块和原创模块边界。
5. 一张四红线/NFR/三 Sprint 对照表，让老师一眼看到合规与可交付性。

## 10. 最终建议

- **选题：** EvidenceBudget。
- **实现形态：** 新建 SARIF sidecar + CLI/GitHub Check；不要先 fork 大型 reviewer。
- **唯一主创新：** 证据约束、可拒答的聚类，加上按人工时间预算的多样性选择；若必须再砍范围，保留预算选择，把去重降为保守 baseline。
- **相关工作重点：** codegenie、Crosscheck、codeflow-solver、Docker Agent Action、dxkit、CodeDecay、Safe MarketUniverses。
- **许可策略：** 只复制 MIT/Apache-2.0 许可清楚的代码并保留声明；无许可证项目只引用思想；建立 `UPSTREAM.md` 和第三方组件清单。
- **拿 A 的证据链：** 明确 gap → 原创机制 → 冻结实验 → 多 baseline → 消融/负结果 → 可运行端到端工具 → 三 Sprint 仓库证据。不能保证 A，但这条路线与老师明确的评分门槛最一致。
