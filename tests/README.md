# Tests

The active automated test suite lives in [`XuYixian/tests/`](../XuYixian/tests/) (352 tests; latest runs: macOS 351 passed + 1 skipped, Windows 346 passed + 6 skipped with recorded reasons — see [validation](../XuYixian/docs/VALIDATION.md)). Run with `pytest -q` inside `XuYixian/` after `pip install -e ".[dev]"`.

活跃测试套件位于 [`XuYixian/tests/`](../XuYixian/tests/)（共 352 个测试；最近运行：macOS 351 通过 + 1 跳过，Windows 346 通过 + 6 跳过，跳过原因均有记录，见[验证记录](../XuYixian/docs/VALIDATION.md)）。在 `XuYixian/` 内安装依赖后以 `pytest -q` 运行。

For each completed Issue, record:

- the behavior being verified;
- the relevant requirement or NFR;
- the command or procedure used;
- the expected result;
- a link to the CI run, log, screenshot, or report that proves the result.
