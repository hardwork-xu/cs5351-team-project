# 郑世韬 week6 / Zheng Shitao — Week 6

贡献者：郑世韬（GitHub：[`cloudwallker`](https://github.com/cloudwallker)）。
实际实施与修复日期：2026-10-06 至 2026-10-07。

本周个人续作基于 [PR #7](https://github.com/hardwork-xu/cs5351-team-project/pull/7)
的 `3e8fef826c84479495530218d3de77ab90e9375e`，保留原成员的实现、材料、历史和署名。
个人分支为 `feature/cloudwallker-contextforge-followup`；原 PR 尚未合并，
本次 PR 以其分支为基线，供团队独立审核后决定合并。

## 已完成的个人工作

- 修复中文 Windows 的 `mklink` 测试辅助函数输出解码问题。
- 添加 Ubuntu、Windows、macOS 的 Python 3.12 兼容检查及 Ubuntu Python
  3.11–3.13 检查，共六个 jobs；三系统检查同时执行冻结真实案例。
- 添加 next.js、Jaeger、uv 三个固定提交的十二个案例、来源清单和构建工具。
- 修复构建器的 CRLF/哈希不一致，阻止固定提交下来源字节或任务记录漂移；
  对所有未期望的指令来源加入排除断言，补充八项回归测试。
- 补齐上游许可原文与 Jaeger NOTICE，保持原上游内容和版权信息。
- 同步入口、验证、演示、报告和个人进度；整理未推送历史中的本机路径。

验证命令、结果与限制见 [VALIDATION.md](../../XuYixian/docs/VALIDATION.md)
及 [solo-progress.md](../solo-progress.md)。[GitHub CI](https://github.com/hardwork-xu/cs5351-team-project/actions/runs/37505404589) 六个 jobs 均已通过，
包含三系统真实案例、wheel 安装及演示；[PR #8](https://github.com/hardwork-xu/cs5351-team-project/pull/8) 已创建，等待人工审核。
Windows 完整验收和 macOS 历史验收分别注明运行日期，不把历史证据作为新运行。

## 贡献边界与待完成事项

ContextForge 0.2.0 核心产品实现来自团队原型及 PR #7；本周新增工作如上。
GLM 5.3 Flash 协助实施，Codex 协助审查、修复及验证，个人对提交负责。
AI 审查不计为真实组员审查。尚无本周真实组会、燃尽数据、双人独立标注或
最终万字报告完成证据；这些事项保留为待完成。

English: Zheng Shitao (`cloudwallker`) extends the team's ContextForge implementation
with Windows test repair, compatibility CI, twelve pinned real-repository cases,
byte-exact provenance checks, complete scope exclusions, regression tests and
upstream license/NOTICE copies. The core implementation and other members' work
retain their original attribution. Human review and course process evidence remain pending.
