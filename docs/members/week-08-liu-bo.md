> Integration note (2026-11-13): retained from Liu Bo / @JamelNOB, PR #11. This is the member's self-reported account; disputed dates and test claims are not independently verified. See [record corrections](../final/RECORD_CORRECTIONS.md). Student identifiers are omitted under the repository privacy guide.

# Week 8 个人工作总结：PR #9 审查、冒烟测试与人工评测试点参与

- 姓名：刘博（Liu Bo）
- GitHub：[`JamelNOB`](https://github.com/JamelNOB)
- 项目：Task-Aware Agent Instruction Compiler（ContextForge）
- 周期：2026-10-19 至 2026-10-25
- 工作阶段：PR #9 审查、冒烟测试（Smoke Test）与人工评审准备

## 1. 本周工作概述

本周组长 Xu Yixian 发起了 **[PR #9](https://github.com/hardwork-xu/cs5351-team-project/pull/9)（`feature/human-review-pilot`）**，旨在建立独立的**三人案例人工评审试点（Three-case Independent Human Review Pilot）**与完整的冒烟测试流程，以解决此前技术报告中“缺少真实人工相关性标注与团队独立复测证据”的关键短板。

本周我的工作重心是：
1. 全面审查 PR #9 的方案架构与工具脚本；
2. 认领 Tester 职责，在本地 Windows 11 环境下执行冒烟测试（含正常构建、超预算截断、防篡改校验）；
3. 熟悉 `cases.md` 中的 33 项规则判断指标，为双人独立评审提供比对基准。

## 2. 本地冒烟测试（Smoke Test）执行与结果记录

按照 `XuYixian/docs/DEMO.md` 与 PR #9 中的测试规程，我在本地机器（Windows 11 AMD64, Python 3.12）上针对 `feature/human-review-pilot` 分支执行了完整的冒烟测试，结果均符合预期：

1. **正常构建与校验（Normal Build & Verification）**：
   - 执行命令：`python -m contextforge build examples/login_demo --task-type fix --changed src/auth/login.py --budget 16384 --output .contextforge-output/smoke-normal`
   - 观察结果：退出码为 `0`；成功生成 `.contextforge-bundle.md` 与 `.contextforge-report.json`。
   - 完整校验：`python -m contextforge verify .contextforge-output/smoke-normal`，退出码 `0`，哈希校验全部通过。
2. **极小预算超限保护测试（Tiny-budget Overflow Test）**：
   - 执行命令：传入 `--budget 64` 极小预算参数。
   - 观察结果：退出码为 `2`（预期受控退出）；系统未强制截断正文，而是明确报告必要规则超限（`overflow`），并在报告中详细指出超出预算的字节量，行为符合质量安全要求。
3. **篡改副本拦截测试（Tampered-copy Rejection Test）**：
   - 执行命令：手动修改产物 bundle 中的任意一个字符后执行 `verify`。
   - 观察结果：退出码为非零（校验失败），控制台明确提示 bundle SHA-256 与 report 记录不一致，成功拦截篡改风险。

## 3. 人工评审方案（Human Review Pilot）设计审查

我对 PR #9 提出的 33 项规则判断标准进行了独立研读与核对：
- **评估集设计**：覆盖 `jg01`（16 个块）、`jg03`（16 个块）以及 `uv01`（1 个块）。
- **四分类标注模型**：定义了 `required`（必须保留）、`useful`（有参考价值）、`irrelevant`（完全无关）、`uncertain`（信息不足）四种状态。
- **独立性原则**：方案严格要求两位 Reviewer 在填表时不可预先查看工具的编译输出，提交原始 Markdown 表单后再行比对分歧。这种“结果盲测（Outcome-hidden）”的设计具有充分的学术与工程严谨性。

## 4. 评审反馈与后续建议

我在 GitHub 上对 PR #9 给出了具体的审查反馈（Review Comments）：
- 方案整体结构清晰，测试用例 `test_human_review.py` 在 Windows 下运行稳定；
- 建议尽快在下周初合并 PR #9，随后全组正式召开同步短会，由两位同学交出独立填写的 response 表单，汇总出最终的真实人工评审统计指标，填补期末报告的最后一环。
