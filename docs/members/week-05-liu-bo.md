> Integration note (2026-11-13): retained from Liu Bo / @JamelNOB, PR #11. This is the member's self-reported account; disputed dates and test claims are not independently verified. See [record corrections](../final/RECORD_CORRECTIONS.md). Student identifiers are omitted under the repository privacy guide.

# Week 5 个人工作总结：处理流程、作用域匹配算法与接口设计

- 姓名：刘博（Liu Bo）
- GitHub：[`JamelNOB`](https://github.com/JamelNOB)
- 项目：Task-Aware Agent Instruction Compiler（ContextForge）
- 周期：2026-09-28 至 2026-10-04
- 工作阶段：方案设计与算法定义（工作包 B）

## 1. 本周工作概述

本周我继续推进工作包 B（Readers 与 Scope）的详细设计。在第 4 周明确输入边界与资源约束的基础上，本周的工作重心是确定**作用域（Scope）匹配算法**的实现路径、**保守式降级机制（Conservative Scope Resolution）**的设计，以及与前后置模块（配置输入、选择器 Selector）之间的共享数据模型接口对齐。

## 2. 作用域匹配算法设计：规避 ReDoS 风险

在指令文件（如 `.github/instructions/python.instructions.md`）中，通常使用 Glob 模式（如 `src/**/*.py`）来指定规则的适用范围。

在方案选型时，我重点从安全与非功能性需求（NFR）角度评估了将 Glob 转换为正则表达式（`re` 模块）的潜在风险。如果不加限制地支持任意通配符或使用贪婪正则，在面对畸形路径或深层嵌套时容易引发**灾难性回溯（ReDoS）**，使编译器在几秒甚至数分钟内卡死，直接违反 NFR 1（处理耗时小于 1000ms）的硬性合同。

为此，我重点推动了以下安全防御设计：
1. **严格限定 Glob 支持子集，收敛解析边界**：
   - 仅支持 `*`（单层文件名通配）、`**`（多层路径通配）和 `?`（单字符通配）。
   - 显式禁止 `[]`、`{}`、`!`、`@()` 等复杂拓展字符。一旦出现上述字符，必须降级为未识别状态，不得使用未受限正则强行推导。
2. **确定性多项式分段匹配策略**：
   - 路径统一按 `/` 切分为 Segment。
   - 推动匹配引擎采用确定性的多项式递推逻辑消除回溯分支，确保单段匹配耗时始终与路径长度呈线性关系，在算法层面杜绝性能被击穿的可能。

## 3. 保守式作用域判定（Conservative Scope Resolution）

在 AI 指令编译场景中，“误删必要安全规则”的危害远大于“保留了少量冗余规则”。因此，`scope.py` 不能简单地采用二元布尔值（True/False）来返回匹配结果，而必须设计三态逻辑：

- **`matched`（明确匹配）**：任务修改的文件列表中，至少有一个文件与该规则的 `applyTo` 模式明确吻合，且符合目录前缀约束。
- **`not_matched`（明确不匹配）**：所有修改文件均明确不在规则约束的路径范围内（例如只改了 `docs/`，而规则限定在 `src/backend/`）。
- **`unknown`（无法确定 / 保护状态）**：
  - 遇到不受支持的复杂 Glob 模式；
  - Frontmatter 元数据存在解析不确定性；
  - 开发者未显式提供修改文件列表（空列表）。
  - **关键防御原则**：凡是处于 `unknown` 状态的规则，在后序选择器中一律被视作**受保护规则（Protected）**全量保留，绝不静默剔除。

## 4. 路径越界与安全约束（Directory Traversal Defense）

对于指令文件中可能出现的相对路径引用（如 `applyTo = "../../etc/passwd"` 或符号链接跳转），模块必须进行严密的沙箱约束：
- 任何待匹配路径在进入匹配器前，必须通过 `os.path.commonpath` 或规范化路径前缀检查，确保严格收敛在项目根目录（Workspace Root）内。
- 一旦检测到试图逃逸出项目根目录的路径，立即标记为非法路径，抛出受控的 `Diagnostic(severity=ERROR)`，阻止对外部敏感文件系统的嗅探。

## 5. 本周阶段性成果与下一步

本周完成了作用域匹配的核心算法设计与三态流转契约，明确了与选择器（Selector）的交接数据结构。下一阶段（Week 6）将结合组内原型代码，针对边界用例（空变更、越权路径、极端通配符、CRLF 跨平台）编写严格的单元测试与回归断言，确保模块的鲁棒性。
