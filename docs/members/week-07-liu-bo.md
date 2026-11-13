> Integration note (2026-11-13): retained from Liu Bo / @JamelNOB, PR #11. This is the member's self-reported account; disputed dates and test claims are not independently verified. See [record corrections](../final/RECORD_CORRECTIONS.md). Student identifiers are omitted under the repository privacy guide.

# Week 7 个人工作总结：期中 Quiz 复盘与真实案例集成审查

- 姓名：刘博（Liu Bo）
- GitHub：[`JamelNOB`](https://github.com/JamelNOB)
- 项目：Task-Aware Agent Instruction Compiler（ContextForge）
- 周期：2026-10-12 至 2026-10-18
- 工作阶段：期中复习、代码审查与真实案例集评估

## 1. 本周工作概述

本周是课程教学第 7 周，核心事件是完成了占总评 20% 的**期中闭卷随堂测验（Quiz）**。在全力备考的同时，我针对小组项目已合入 `main` 的 PR #7 与 PR #8 进行了全面的集成代码审查（Code Review），重点评估了真实开源仓库案例集对工作包 B（Readers / Scope）的调用与适配情况。

## 2. 期中测验（Quiz）核心考点复盘与项目映射

本周的随堂测验覆盖了前 6 周软件工程核心知识点。结合答题过程，我对项目中的工程决策有了更深入的理论对应：

1. **敏捷增量与两周 Sprint 节奏**：
   - 试题强调了从需求、设计到持续集成的迭代闭环。我们小组在 Sprint 1（第 2–5 周）完成定题与接口对齐，Sprint 2（第 6–9 周）推进质量与工程强化，整体节奏符合 Scrum 演进要求。
2. **非功能性需求（NFR）的可度量性**：
   - 测验中强调“不可度量的质量要求不是合格的 NFR”。在我们的项目中，郑世韬测得的 Windows 环境 p95 722ms 与 35 次哈希确定性，正是可复现、可量化 NFR 的直接体现。
3. **技术债务（Technical Debt）四象限与治理**：
   - 试题考察了有意违背规范与无意疏忽产生的技术债区别。我们在开发中对 `scope.py` 采取保守式未知保留策略，本质上就是为了防止引入不可逆的“静默丢失规则”严重隐性债务。

## 3. PR #7 / PR #8 集成审查：真实案例集（Real Cases）核验

在合入的真实案例评估集（包含来自 `vercel/next.js`、`jaegertracing/jaeger`、`astral-sh/uv` 的 12 个冻结任务案例）中，我特别核验了 Readers 与 Scope 模块的表现：

1. **Jaeger 作用域隔离效果**：
   - 在 `jg03`（修改特定 span 选项）案例中，规则文件存在于深层子目录。`scope.py` 成功识别出非关联子目录的规则不匹配（`not_matched`），而在关联模块处准确激活规则，实现了预期中的冗余裁剪。
2. **uv 根规则集保全**：
   - 在 `uv01` 案例中，指令文件集中在根目录。由于没有可选规则或特定文件排除标记，系统安全地将所有必要规则予以完整保留，没有发生激进误剔除。
3. **CRLF 与固定 Commit 钉住**：
   - 案例集固定了上游 Git Commit SHA 和每份文件的 SHA-256 哈希，彻底隔绝了网络波动与上游更新带来的不确定性，验证了端到端数据管道的严密性。

## 4. 下阶段工作安排

期中测验结束后，项目进入 Sprint 2 的后半程攻坚。组长 Xu Yixian 正在规划人工双盲评审（Human-review pilot）与冒烟测试方案。我计划在下周（Week 8）积极认领其中的测试或评审角色，在真实案例上提供独立的结果验证。
