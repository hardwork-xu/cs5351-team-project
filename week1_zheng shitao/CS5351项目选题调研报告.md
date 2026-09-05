# CS5351 Software Engineering 项目选题调研报告

> 用途：周六组会讨论稿  
> 调研日期：2026-09-02  
> 资料范围：课程 Introduction（35 页）、Course Project（30 页）及 GitHub 开源仓库

> **重要更新：** 近期 GitHub 查重发现，多分析器归一化、语义去重、共识排序、风险图和简单 Top-K 已经相当拥挤。本报告中宽泛的“ReviewFocus”不应原样立项。请以配套的《CS5351近期GitHub创新项目补充调查》为最新结论：首选已收窄为“证据约束、可拒答、按人工时间预算进行多样性选择”。

## 1. 一页结论

这门课的基调是：**代码生成越来越便宜，真正的工程难点是让变更可靠、可解释、可验证、可追踪，并由团队对结果负责。** 老师不把“功能做出来”本身视为充分成果，而是看团队能否围绕一个开发者痛点，完成需求、架构、实现、测试、评审、迭代、风险管理和实证评估的闭环。

因此，项目应满足下面的选题公式：

> 一个明确的开发者角色 + 一个可观察的工作流失败 + 一个窄而可实现的新算法/机制 + 一个可运行工具 + 冻结的基线、数据、指标和验收测试。

**首选方向：ReviewFocus——面向 Pull Request 的上下文感知静态分析结果排序与去重工具。**

- 复用 [Semgrep](https://github.com/semgrep/semgrep)、[ast-grep](https://github.com/ast-grep/ast-grep) 产生静态分析结果，用 [reviewdog](https://github.com/reviewdog/reviewdog) 接入 PR。
- 原创模块不是“再写一个 linter”，而是根据变更影响范围、危险 API、调用/依赖关系、测试覆盖和规则置信度，对发现项聚类、排序并解释。
- 可直接比较“原始工具输出”和“ReviewFocus 输出”，指标清楚：Precision@K、误报率、重复评论减少率、审查时间、问题发现率、运行时延。
- 6 人团队可以拆成分析适配器、影响图、排序算法、PR 集成、评测平台、过程与文档六条工作线。

备选优先级：

1. **ReviewFocus：PR 风险排序与去重**——创新与可实施性最均衡。
2. **DiffLens：重构感知的语义 Diff/评审助手**——研究味最强，算法难度更高。
3. **HookPilot：变更感知的 pre-commit 检查调度器**——最稳妥，创新上限略低。
4. **UpdateWeaver：兼容性/风险感知的依赖升级分组器**——产品价值高，但需避开 Renovate/Dependabot 已有分组功能。
5. **TestBudget：变更感知、预算受限的测试生成器**——论文基础强，但实验成本和不确定性较高。

## 2. 课程基调：老师真正想看什么

### 2.1 从“编程”转向“工程判断”

Introduction 第 4、8-13、28-35 页反复强调：软件工程不是个人凭直觉完成 MVP，而是用系统化、标准化、可量化的方法控制规模、复杂度、协作与质量。尤其在 AI/Vibe Coding 背景下，瓶颈不再是生成更多代码，而是规格、评审、测试、部署、反馈、恢复和问责。

课程学习方式也很明确：每个主题从一个可能失败的决策开始，用概念、例子和证据论证变更，并通过团队协作、沟通、评审和反思训练专业判断。仓库而不是聊天窗口是事实记录；AI 生成的 PR 只是提案，最终合并责任属于明确的人。

### 2.2 对项目的直接含义

- 不能把项目理解成普通 App 开发或“做一个模型”。工具必须服务软件开发者或开发团队的技术任务。
- 创新应落在一个具体的软件工程任务、算法、决策或工作流上，而不是堆功能。
- 演示必须呈现从输入到结果的完整端到端用法；“未来会实现”不算已完成演示。
- 实验必须先冻结任务、数据、基线、指标、阈值和测试用例，不能看到结果后改目标。
- 周报、Issue、PR、测试、架构决定、技术债和风险记录都是评分证据，不是附属文档。

## 3. 老师要求清单

### 3.1 项目性质与规模

- 5-8 人一组；建议不要组太小。
- 每位学生预计投入 30-40 小时；6 人团队的体量约等于一个单人本科毕业设计。
- 必须是 **code-based、team-based、developer-facing software engineering tool**。
- 明确禁止：电商系统、图书借阅系统、单独的机器学习模型、训练模型的脚本。
- 推荐从可运行的开源项目或允许插件开发的项目起步；最好有研究论文解释核心算法，然后实现原创或改进算法解决一个窄问题。
- 允许形态：独立 CLI、Web 服务、App、浏览器扩展、IDE 插件或大工具中的组件。

### 3.2 过程要求

- 至少 3 个 Agile 周期：Sprint 1（第 2-5 周）、Sprint 2（第 6-9 周）、Sprint 3（第 10-13 周）。
- 每周至少一次站会，并使用 burndown chart。
- Sprint 1：用户故事、面向非功能需求的架构草图、编码、测试、评审、技术债跟踪与解决。
- Sprint 2：延续 Sprint 1，并显式处理代码质量。
- Sprint 3：再加入自动化测试、调试、维护支持和项目收尾。
- GitHub 等代码仓库必须保留每周活动证据，并在最终报告中引用。
- 需求要能追踪到 Issue、PR、测试、评审和关闭记录。
- 建立风险登记表和 stop/re-scope 规则；记录风险、触发条件、概率、影响、负责人、缓解措施和决策日期。

### 3.3 非功能需求（NFR）

- 5-6 人：至少 2 项 NFR。
- 7-8 人：至少 3 项 NFR。
- 每一项 NFR 都必须有相应的架构设计选项及选择理由。

对本报告首选题，建议选择：

1. **性能**：中型 PR（例如 1,000 行改动）在 60 秒内给出排序结果；采用增量分析、并行适配器和缓存。
2. **可靠性/可解释性**：相同输入与配置输出稳定；每个排序结果提供可审查的特征和来源；采用确定性管线、结构化日志和回放测试。
3. 若为 7-8 人，再加 **安全/隐私**：默认本地或 CI 内分析，源代码不发送到外部服务；采用最小权限 GitHub App、日志脱敏和沙箱执行。

### 3.4 评分与交付

- 总评分表中团队代码项目占 25 个百分点；项目细分为 Presentation & Demo Video 5% 和 Final Report 20%。Project 讲义第 3 页称“25% of coursework component”，与 Introduction 的总评拆分措辞略有歧义，但两项分值合计为 25，建议课上再确认一次。
- 没有技术创新/创造力，不能获得 A+/A/A-。
- 评分还看：报告质量；系统设计、实现、测试和评估；高级软件工程过程/技术/工具；个人反思；仓库每周证据。
- Week 12：提交展示材料，7 分钟内让听众全面理解关键方面，格式不限。
- Week 13：提交约 10,000 词最终报告和 GitHub 源码。
- 报告采用 IEEE Transactions on Software Engineering 格式，含摘要、引言、相关工作、预备知识、方案、软件过程、评估、结论、个人简介/反思、相对贡献和参考文献。
- 报告页数建议：引言 1-1.5 页、相关工作 1 页、预备知识 1-2 页、方案 2-3 页、每个 Sprint 2 页、评估 2-5 页、结论 1 页。
- 贡献可按有效工时或 story points 衡量，成绩可能按相对贡献折算；困难任务应获得合理权重。
- Milestone 0：Week 1 组队并确定组长；Week 2 前将成员名单、项目组编号、团队名和项目名发给教师及助教。

## 4. GitHub 开源项目调查

Star 数为 2026-09-02 页面显示值，会随时间变化。前八个均为 5k+ 的高星项目；最后两个虽 Star 较少，但与软件工程研究论文直接关联，适合做算法基线。

| 项目 | Star | 核心能力 | 可利用接口/切入点 | 对课程项目的意义 | 风险 |
|---|---:|---|---|---|---|
| [gitleaks/gitleaks](https://github.com/gitleaks/gitleaks) | 29.1k | 在 Git 历史、目录、stdin 中检测密钥 | CLI、JSON/SARIF、规则与 baseline | 数据集易构造、误报与召回可量化 | 官方称主体功能已完整，直接改核心不易；应做外置增强器 |
| [semgrep/semgrep](https://github.com/semgrep/semgrep) | 16.5k | 30+ 语言的模式/语义静态分析 | CLI、规则、JSON/SARIF、CI | 多语言、输入输出规范、适合作为检测基线 | Community Edition 跨文件能力有限，正好可定义窄改进，但勿声称替代商业版 |
| [ast-grep/ast-grep](https://github.com/ast-grep/ast-grep) | 15.7k | 基于 tree-sitter 的结构化搜索、lint、重写 | YAML 规则、CLI、Node API | 快、可写规则与 codemod，适合原型 | Rust 核心学习成本较高，建议通过 API/规则扩展 |
| [pre-commit/pre-commit](https://github.com/pre-commit/pre-commit) | 15.5k | 管理多语言提交前 hooks | 配置、hook 协议、CLI | 工作流明确、开发者实验容易 | 单纯做 GUI/配置生成器创新不足 |
| [SonarSource/sonarqube](https://github.com/SonarSource/sonarqube) | 10.9k | 持续代码质量/安全检查 | 插件、Web API、质量门 | 相关工作和工业基线很强 | 本体庞大，不应尝试完整 fork；许可和插件边界需确认 |
| [github/codeql](https://github.com/github/codeql) | 10.0k | 语义代码查询库和安全规则 | QL 查询、测试、VS Code 集成 | 论文/算法味强，适合写新查询 | CLI 单独许可；查询语言和数据库构建学习曲线高 |
| [reviewdog/reviewdog](https://github.com/reviewdog/reviewdog) | 9.6k | 将任意分析器结果发布为 PR 评论/Checks | RDFormat、SARIF、diff filter、reporter | 是理想的 PR 集成层，可避免重造平台 | 它解决“投递”，不解决“排序质量”，创新要放在上游 |
| [dependabot/dependabot-core](https://github.com/dependabot/dependabot-core) | 5.7k | 生成依赖升级 PR 的核心逻辑 | 多生态更新器、GitHub PR 工作流 | 依赖升级的工作流痛点真实 | Ruby/Bazel 多生态单仓很大；已有分组功能，选题需再做差异化 |
| [se2p/pynguin](https://github.com/se2p/pynguin) | 1.4k | Python 自动单测生成，含遗传/搜索算法 | Python 源码、CLI、算法配置 | 有 ICSE/SBSE 论文，方便做严格算法对比 | 会执行被测代码，必须沙箱；研究原型稳定性有限 |
| [GumTreeDiff/gumtree](https://github.com/GumTreeDiff/gumtree) | 1.3k | 语法感知代码差异、移动/重命名识别 | CLI、Java API、多语言生成器 | 有 ASE 2014、TSE 2023、ICSE 2024 论文，最符合“工具+论文”建议 | AST 匹配和多语言处理复杂，需限定语言和变更类型 |

补充研究基线：[EvoSuite](https://github.com/EvoSuite/evosuite) 用遗传算法为 Java 类生成 JUnit 测试；[RefactoringMiner](https://github.com/tsantalis/RefactoringMiner) 能从提交、目录或 PR 中识别重构，并提供 AST diff/API。它们的 Star 不是最高，但实验数据和论文生态很好。

## 5. 候选方向对比

评分为 1-5，越高越好；“技术风险”列越高表示越容易在 12 周内失控。

| 方向 | 开发者痛点 | 创新空间 | 12 周可行性 | 评测清晰度 | 论文/算法基础 | 技术风险 | 建议 |
|---|---|---:|---:|---:|---:|---:|---|
| ReviewFocus | PR 中告警太多、重复、缺上下文 | 5 | 4 | 5 | 4 | 3 | **首选** |
| DiffLens | 重构使文本 diff 噪声大 | 5 | 3 | 4 | 5 | 4 | 算法强队首选 |
| HookPilot | 所有 hooks 全跑太慢，开发者绕过检查 | 4 | 5 | 5 | 3 | 2 | 稳妥备选 |
| UpdateWeaver | 依赖升级 PR 过多且组合风险未知 | 4 | 4 | 4 | 3 | 3 | 需先查重 |
| TestBudget | 自动测试生成耗时，有限预算覆盖不足 | 5 | 2 | 5 | 5 | 5 | 研究型高风险 |
| LeakTrace | 密钥扫描误报、跨文件/编码传播漏报 | 4 | 4 | 5 | 3 | 3 | 安全方向备选 |

## 6. 首选方案：ReviewFocus

### 6.1 有界问题陈述

**用户**：维护中小型 GitHub 仓库的 PR 作者和评审者。  
**触发**：PR 创建或更新后，多个静态分析器产生大量、重复或上下文不足的告警。  
**当前失败**：评审者按工具原始顺序浏览，浪费时间在低价值告警上，可能忽略真正影响改动路径的高风险问题。  
**目标**：在不降低种子缺陷召回率的前提下，使前 K 条评论中的真实问题比例和评审任务完成速度显著高于原始排序。  
**非目标**：不重新实现完整静态分析器；不自动合并 PR；不把 LLM 判断作为唯一证据；首版只支持 Python/TypeScript 中的一种或两种语言。

### 6.2 技术方案

1. **Collector**：调用 Semgrep/ast-grep，并把结果统一成 SARIF/RDFormat。
2. **Diff Mapper**：把告警映射到 changed hunks，识别新增、修改、移动和上下文行。
3. **Impact Graph**：从导入、调用、配置入口、危险 API、测试映射构建轻量变更影响图。
4. **Deduplicator**：按规则、AST 节点、数据流/调用路径和修复位置聚类，减少同源重复告警。
5. **Ranker**：先采用透明的加权/学习排序方法；特征包括规则严重度、改动距离、影响扇出、危险 API、测试缺口和历史接受率。
6. **Explainer**：为每条高优先级项给出“为何与本次变更有关”的证据链，不生成无证据修复建议。
7. **Reporter**：通过 reviewdog/GitHub Checks 输出 Top-K 评论、折叠低优先级项和汇总报告。

### 6.3 可主张的创新点

创新不能只写“使用 AI”。建议至少实现并做消融实验的三个点：

- **变更影响感知排序**：从“规则严重度”升级为“严重度 × 与本次变更的结构距离 × 影响范围”。
- **跨分析器语义去重**：不是按字符串去重，而是按 AST 位置、规则意图和共同修复点聚类。
- **证据约束解释**：解释必须引用 diff、调用边或缺失测试映射；无证据时降级为普通提示。
- 可选增强：根据仓库历史中评论被接受/忽略的反馈做轻量校准，但要避免把项目变成单独的 ML 模型。

### 6.4 基线、数据与指标

在 Sprint 1 结束前冻结 Evaluation Contract：

- **任务**：评审包含已知缺陷的 PR，并在限定时间内标记需要修改的位置。
- **数据**：20-40 个小型真实/合成 PR；包含正常改动、种子缺陷、重复告警和重构噪声；保留盲测集。
- **基线**：Semgrep 原始顺序、ast-grep 原始输出、reviewdog diff filter；若时间允许加入简单 severity sort。
- **主要指标**：Precision@5/10、Recall@K、Mean Reciprocal Rank、重复评论减少率、评审耗时、任务正确率。
- **次要指标**：分析时延、峰值内存、失败恢复率、输出稳定性、用户对解释有用性的 Likert 评分。
- **阈值示例**：Recall@10 不低于最佳基线；Precision@10 提升至少 15%；重复项减少至少 30%；中型 PR P95 时延不超过 60 秒。
- **实验设计**：同一参与者不连续看到同一 PR 的两种版本；随机化顺序；记录样本量和置信区间；同时报告负结果与限制。

### 6.5 三个 Sprint

**Sprint 1（可运行基线）**

- 完成问题访谈/用户故事、目标语言选择、评价协议和风险登记表。
- 跑通 Semgrep/ast-grep → 统一格式 → reviewdog/本地 HTML 报告。
- 实现 changed-line baseline、种子缺陷数据集 v1、架构决策记录。

**Sprint 2（核心创新）**

- 实现影响图、语义去重、透明排序 v1。
- 加入单元/集成测试、性能 profiling、代码质量门和消融实验。
- 用中期结果决定保留、简化或停止某个特征。

**Sprint 3（可信交付）**

- 自动化回归与评测管线；GitHub PR 端到端演示。
- 盲测、用户实验、错误分析、威胁有效性分析。
- 稳定性/安全加固，准备 7 分钟展示、Demo Video 和最终报告。

### 6.6 角色拆分（6 人示例）

- 产品/需求与用户研究负责人，同时维护验收标准。
- 分析器适配与结果标准化负责人。
- 影响图与程序分析负责人。
- 排序、去重与解释算法负责人。
- GitHub/CI 集成与前端展示负责人。
- 测试、实验与数据分析负责人。

每人仍需参与评审、测试和文档，避免形成“只有一个人懂核心算法”的单点风险。贡献统计应同时记录 story points、任务难度和可验证产出，不建议只看提交数。

## 7. 其他方向的具体创新点

### 7.1 DiffLens：重构感知的语义评审

- 基线：Git diff、GumTree、RefactoringMiner。
- 新意：把 rename/move/extract-method 等重构折叠成语义事件，只突出行为变化；再把测试变化和重构事件绑定。
- 指标：噪声行比例、重构识别准确率、评审正确率/时间、漏看行为变化数。
- 控范围：只做 Java 或 Python；只支持 3-5 种常见重构；做 PR 浏览器扩展或 reviewdog 报告器。

### 7.2 HookPilot：变更感知的检查调度

- 基线：pre-commit 全量 hooks、仅按文件后缀选择。
- 新意：依据依赖图和历史失败关联，在固定时间预算内选择最可能发现问题的 hooks，并提供未运行检查的风险说明。
- 指标：提交等待时间、缺陷检出率、缓存命中率、误跳过率、开发者绕过率。
- 风险：若只是并行运行/缓存，创新不足；核心应是可验证的选择算法。

### 7.3 UpdateWeaver：风险感知的升级分组

- 基线：Dependabot 单 PR、现有 group 配置。
- 新意：根据依赖图、版本约束、共同测试覆盖、历史构建结果，将升级构造成兼容分组；失败后用 delta debugging 式拆分定位冲突组合。
- 指标：PR 数、CI 总时长、一次通过率、定位冲突所需重跑次数、漏洞暴露时间。
- 风险：必须在 Sprint 1 完成相关工作查重，证明不是重做现有分组功能。

### 7.4 TestBudget：预算受限的测试生成

- 基线：Pynguin/EvoSuite 默认策略。
- 新意：根据本次 diff 的影响范围和历史缺陷，将有限搜索预算动态分配给目标分支；加入稳定性惩罚，减少 flaky tests。
- 指标：时间预算内 branch coverage、mutation score、生成测试数、可读性、重复运行失败率。
- 风险：执行不可信被测代码，必须容器沙箱；算法实验方差大，需要固定随机种子和多轮重复。

### 7.5 LeakTrace：上下文与传播感知的密钥检测

- 基线：Gitleaks 默认规则与 entropy/regex。
- 新意：识别配置拼接、编码、环境变量转移和日志输出路径，把“疑似值”与“可达敏感 sink”组合评分。
- 指标：Precision、Recall、F1、每 KLOC 误报、扫描时延；数据集不得包含真实凭据。
- 风险：只增加正则不是足够创新；需限定 1-2 种语言/配置生态并实现轻量数据流。

## 8. 组会建议议程（45-60 分钟）

1. **5 分钟：统一硬约束**——开发者工具、原创技术点、至少 3 Sprint、2/3 个 NFR、基线实验、每周证据。
2. **10 分钟：每人陈述最熟悉的开发者痛点**——必须说清用户、触发、当前失败和可测结果。
3. **15 分钟：用候选矩阵投票**——创新 30%、12 周可行性 25%、评测 20%、团队技能匹配 15%、演示效果 10%。
4. **10 分钟：给前两名写一句问题陈述和三个非目标**。
5. **10 分钟：快速查重与基线确认**——现有工具是否已做；能否得到数据；能否在一周内跑通 baseline。
6. **5 分钟：确定 Spike 任务**——不是立即承诺完整项目，而是每个前两名方向安排 2-3 天技术验证。

建议组会必须回答的决策问题：

- 我们服务的是谁？哪个具体时刻最痛？
- 不做我们的工具时，失败是可观察的吗？
- 哪一段是我们的原创算法，而不是集成工作？
- 原始工具/简单方法是什么基线？
- Week 5 前能否得到第一组可比较数据？
- 如果核心假设失败，stop/re-scope 条件是什么？
- 团队现有语言栈能否支撑；最难模块是否有两个人能接手？

## 9. 会上可直接使用的 60 秒提案

> 我建议做 ReviewFocus，一个面向 GitHub Pull Request 的静态分析结果排序与去重工具。现有 Semgrep、ast-grep 能发现问题，reviewdog 能把结果发到 PR，但它们仍可能产生大量重复、缺少变更上下文的评论。我们的原创部分是建立轻量变更影响图，把规则严重度、与 diff 的结构距离、影响范围和测试缺口结合起来，做可解释的 Top-K 排序，并把多个分析器指向同一修复点的结果语义去重。我们不重写分析器，也不自动合并代码。评估将比较原始输出、severity 排序和我们的算法，测 Precision@K、Recall@K、重复项减少率、评审时间和运行时延。三个 Sprint 分别完成可运行基线、核心算法、自动化评测与 GitHub 端到端交付。这个方向既有明确开发者痛点，又能展示原创算法、架构取舍、测试和实证证据。

## 10. 当前建议与下一步

周六组会不要一次性锁死完整方案。先对 ReviewFocus 和 DiffLens 各做一个短 Spike：

- ReviewFocus：选 5 个小 PR，跑 Semgrep + ast-grep，统计告警重叠、changed-line 命中和手工 Top-5 的差异。
- DiffLens：选 5 个包含 rename/move/extract-method 的提交，跑 Git diff + GumTree/RefactoringMiner，观察能否稳定提取结构事件。
- 用真实输出比较后，在“可运行 baseline、数据可得、两周内能实现第一个新算法”三个门槛上做最终选择。

如果团队偏 Python/TypeScript、希望工程风险可控，选 ReviewFocus；如果团队 Java/程序分析基础较强、希望论文和算法深度更突出，选 DiffLens。

## 参考链接

- [Semgrep](https://github.com/semgrep/semgrep)
- [ast-grep](https://github.com/ast-grep/ast-grep)
- [reviewdog](https://github.com/reviewdog/reviewdog)
- [Gitleaks](https://github.com/gitleaks/gitleaks)
- [pre-commit](https://github.com/pre-commit/pre-commit)
- [SonarQube](https://github.com/SonarSource/sonarqube)
- [CodeQL](https://github.com/github/codeql)
- [Dependabot Core](https://github.com/dependabot/dependabot-core)
- [Pynguin](https://github.com/se2p/pynguin)
- [GumTree](https://github.com/GumTreeDiff/gumtree)
- [EvoSuite](https://github.com/EvoSuite/evosuite)
- [RefactoringMiner](https://github.com/tsantalis/RefactoringMiner)
