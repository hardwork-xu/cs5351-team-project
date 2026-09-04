# Evidence Guide / 证据管理指南

The authoritative weekly evidence indexes are under `docs/weekly/`. The existing `weekly-evidence-template.md` remains available for additional evidence reports.

正式的每周证据索引位于 `docs/weekly/`；如需额外证据报告，可以继续使用 `weekly-evidence-template.md`。

## Strong Evidence / 有效证据

- GitHub Issue with acceptance criteria;
- reviewed and merged Pull Request;
- specific commit;
- automated test or CI result;
- benchmark or NFR measurement;
- standing-meeting minutes;
- burndown CSV and exported chart;
- Architecture Decision Record.

## Linking Rule / 链接规则

Prefer permanent GitHub links to a specific Issue, PR, commit, file revision, or CI run. A statement such as “testing was completed” is not sufficient without the result and link.

优先引用具体 Issue、PR、commit、文件版本或 CI run 的永久链接。仅写“测试已完成”而没有结果和链接，不构成充分证据。

## Honesty Rule / 真实性规则

Use `TBD / 待填写` when evidence does not yet exist. Never backfill invented activity near the deadline.
