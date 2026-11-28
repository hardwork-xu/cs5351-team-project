# Tests / 测试

## Local functional checks / 本地功能验证

The active suite lives in [`contextforge/tests/`](../contextforge/tests/). From the repository root, use Python 3.11+ in a virtual environment. Choose new output directories when rerunning the evaluations.

活跃测试套件位于 [`contextforge/tests/`](../contextforge/tests/)。使用 Python 3.11 或更新版本，在虚拟环境中从仓库根目录执行以下命令。重复运行评估时，请换用新的输出目录。

```text
cd contextforge
python -m pip install -e ".[dev]"
python -m pytest -q
python -m evaluation.run --cases evaluation/cases.json --output .contextforge-output/synthetic-check
python -m evaluation.run --cases evaluation/real_cases/real_cases.cases.json --output .contextforge-output/real-check
```

## CI and acceptance / 持续集成与验收

- [GitHub Actions](../.github/workflows/contextforge.yml) runs the test suite and builds wheels. The three-OS compatibility jobs also check synthetic and frozen real cases and exercise the installed wheel.
- [Final integration evidence](../contextforge/docs/FINAL_VALIDATION.md) records 442 passed tests, 6 skips and 2 passed subtests on Windows on 2026-11-13. The full acceptance run passed 14 of 15 checks. Its measured p95 was 1126.808 ms against a 1000 ms target. Follow that record to reproduce full acceptance, including latency.
- [GitHub Actions](../.github/workflows/contextforge.yml) 运行测试并构建 wheel。三系统兼容性任务还验证合成案例、冻结真实案例，以及在干净环境中安装 wheel 后的运行情况。
- [最终集成验证](../contextforge/docs/FINAL_VALIDATION.md) 记录了 2026 年 11 月 13 日的 Windows 结果。442 项测试通过，6 项跳过，2 项子测试通过。完整验收通过 14 项，共 15 项。实测 p95 为 1126.808 ms，目标为 1000 ms。按该记录的复现步骤可运行含延迟测量的完整验收。

For each completed issue, record the behavior and requirement being verified, the command or procedure, the expected and observed results, and a link to the supporting CI run, log, screenshot or report.

每个完成的 Issue 应记录验证的行为及其对应需求、命令或操作步骤、预期及实测结果，并链接对应的 CI 运行、日志、截图或报告。
