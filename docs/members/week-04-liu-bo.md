> Integration note (2026-11-13): retained from Liu Bo / @JamelNOB, PR #11. This is the member's self-reported account; disputed dates and test claims are not independently verified. See [record corrections](../final/RECORD_CORRECTIONS.md). Student identifiers are omitted under the repository privacy guide.

# Week 4 个人工作总结：工作包 B 需求分析与输入边界定义

- 姓名：刘博（Liu Bo）
- GitHub：[`JamelNOB`](https://github.com/JamelNOB)
- 项目：Task-Aware Agent Instruction Compiler（ContextForge）
- 周期：2026-09-21 至 2026-09-27
- 工作阶段：需求分析与输入边界定义（工作包 B）

## 1. 本周工作概述

在小组第 3 周最终确定聚焦 ContextForge（Task-Aware Agent Instruction Compiler）后，我结合第 3 周在个人方案中表达的意向，正式跟进**工作包 B（指令发现与解析 `readers.py`，以及作用域匹配 `scope.py`）**的需求梳理工作。

本周我主要针对工具在真实工程仓库中运行时可能面临的输入多样性、文件边界、物理行号追踪以及超限防御进行系统分析。ContextForge 的目标不是重新发明一种 prompt 格式，而是安全、确定性地提取仓库中已有的规则，并根据任务范围进行过滤。因此，解析层不仅要“读得出”，更要“可溯源、抗异常”。

## 2. 支持格式收敛与输入规范需求

在前期讨论中，组内梳理了多种现存的 AI 规则形式。为了控制最小可行版本的复杂度，本周我明确了输入格式的收敛边界：

1. **`AGENTS.md` 规范**：
   - 支持仓库根目录及各级子目录下的 `AGENTS.md`。
   - 子目录规则应能表达就近继承与覆盖语义。例如 `src/auth/AGENTS.md` 应优先约束认证模块，避免不必要的全局污染。
2. **`.github/instructions/*.instructions.md` 规范**：
   - 支持具有 YAML Frontmatter 元数据的指令文件。
   - 解析需提取 `applyTo`（适用文件模式）、`priority`（必要性等级）等结构化字段。
3. **格式严格白名单**：
   - 排除不受支持的文件扩展名或非标准指令，避免为了迎合任意自然语言文档而引入复杂的推导逻辑。

## 3. 换行符规范化与物理行号精确溯源

在跨平台协作中，Windows（CRLF）与 Unix（LF）的换行符差异容易引发规则切片偏移问题。

- **行号一致性**：每条提取出的规则必须精确绑定其在源文件中的起始行号（`start_line`）和结束行号（`end_line`，1-based），以满足后序审计与报告生成的溯源需求。
- **内存规范化策略**：读取文件后，在切分前统一将 `\r\n` 与 `\r` 规范化为 `\n`，保证在跨平台环境下 Markdown AST Token 切分的物理位置完全一致，杜绝因换行符长度导致的偏移漂移。
- **确定性 ID 生成**：每条规则的唯一标识（Rule ID）应由 `source_path`、`start_line`、`end_line` 以及规范化后的文本内容做哈希绑定，确保同一快照下的规则 ID 具有强幂等性。

## 4. 边界约束与防御性限制（Resource Bounds）

真实仓库中可能存在巨型日志、编译产物或恶意深度嵌套目录。为了防止工具在读取阶段发生内存溢出（OOM）或假死，必须在需求层面建立硬性资源边界：

- **单文件大小限制**：单份指令文件上限暂定为 2 MiB。超过该阈值的文件应主动告警并停止深读，防止大体积垃圾文件被当作规则加载。
- **总读取字节数限制**：单次任务所有指令文件总字节数不得超过 16 MiB。
- **文件总数上限**：扫描匹配的文件上限为 1000 个，超出部分触发保护性截断并记录 Diagnostic 异常。
- **目录排除黑名单**：默认必须忽略 `.git`、`.venv`、`node_modules`、`__pycache__` 等开发环境目录，避免目录遍历爆炸。

## 5. 下一步工作

下周（Week 5）将进入具体的方案与架构设计阶段，重点解决 `scope.py` 的 Glob 匹配算法设计（避免正则回溯失控）、保守式 Unknown 作用域降级逻辑，以及相关数据结构（Rule, SourceRef, Diagnostic）的接口对齐。
