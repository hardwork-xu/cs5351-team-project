> Integration note (2026-11-13): retained from Liu Bo / @JamelNOB, PR #11. This is the member's self-reported account; disputed dates and test claims are not independently verified. See [record corrections](../final/RECORD_CORRECTIONS.md). Student identifiers are omitted under the repository privacy guide.

# Week 6 个人工作总结：工作包 B 单元测试用例设计与跨平台验证

- 姓名：刘博（Liu Bo）
- GitHub：[`JamelNOB`](https://github.com/JamelNOB)
- 项目：Task-Aware Agent Instruction Compiler（ContextForge）
- 周期：2026-10-05 至 2026-10-11
- 工作阶段：单元测试与跨平台验证（工作包 B）

## 1. 本周工作概述

本周配合组长 Xu Yixian 与主力郑世韬推送的 ContextForge 0.2 原型实现及跨平台 CI 建设，我将重点投入到**工作包 B 对应测试用例（`test_readers.py` 和 `test_scope.py`）的复核、边界验证与跨平台环境适配**中。

随着核心代码在 `XuYixian/src/contextforge/` 落地，本周的主要任务是通过严苛的单元测试和边界断言，验证 `readers.py` 的解析容错能力与 `scope.py` 的作用域判定是否完全符合前两周制定的规范。

## 2. `test_readers.py` 测试集验证与边界覆盖

本周在本地环境深入测试了指令读取与解析模块，重点覆盖以下场景：

1. **Frontmatter 格式容错**：
   - 验证缺失 Frontmatter 时，模块平滑降级为普通无属性 Markdown 规则块；
   - 验证格式损坏（如畸形 YAML）时，生成 WARNING 级诊断，并将整块内容保守标记，避免解析中断。
2. **多级目录覆盖与就近继承**：
   - 测试用例构造：根目录下设置通用 `AGENTS.md`，`src/auth/` 目录下设置专用 `AGENTS.md`。
   - 验证输出：各级规则的 `SourceRef` 路径记录清晰，行号与源文件逐行对应，能够支持选择器按距离进行权重计算。
3. **资源超限截断保护**：
   - 构造超大文本（>2MB）输入，验证解析器及时抛出截断异常并不计入有效规则库，确保内存使用平稳。

## 3. `test_scope.py` 算法与抗异常测试

针对无回溯 Glob 匹配算法和保守式降级机制，执行了针对性的测试集验证：

1. **无回溯性能稳定性验证**：
   - 针对长模式串（如 `*a*a*a*b` 配对复杂路径），验证分段递推单次匹配耗时平稳可控，未出现任何因正则回溯引起的 CPU 飙升。
2. **边界与不受支持模式拦截**：
   - 验证包含 `[`、`]`、`@()` 等字符的模式能否准确触发 `pattern_supported() == False`，并在规则评估中安全置为 `ScopeStatus.UNKNOWN`。
3. **空变更列表保护测试**：
   - 当 `task_spec.changed_files` 为空时，所有依赖路径的规则状态均被断言为 `unknown` 并保留，防止用户在未指定文件时丢失必要规则。

## 4. 跨平台（Windows 11）运行测试观察

配合郑世韬在 PR #8 中对 Windows 环境下 `mklink` 解码的修复，我在本机的 Windows 11 环境（Python 3.12 解释器）下执行了全量测试：
- `python -m pytest tests/test_readers.py tests/test_scope.py -v`：
  - 核心模块所有用例全部绿灯通过；
  - 路径分隔符统一转化为 POSIX 斜杠（`/`），在 Windows 下未出现因反斜杠 `\` 导致的匹配失效问题。

## 5. 阶段性总结与下周计划

工作包 B 的核心代码与对应测试在本地及 CI 矩阵中表现稳定，算法与异常保护逻辑闭环。下周（Week 7）适逢课程期中 Quiz，除完成复习迎考外，将重点协助审查合并后的真实案例评测结果。
