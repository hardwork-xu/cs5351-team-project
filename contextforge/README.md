# ContextForge — Task-Aware Agent Instruction Compiler

ContextForge builds a task-specific instruction bundle for a coding agent, with a report explaining what was kept, omitted, or flagged for human review.

中文简介：输入“准备做什么、改哪些文件、允许多大篇幅”，工具整理项目中的 agent instructions。必需规则和判断不清的规则优先保留；每项决定都能查回原文件。它不是聊天机器人，也不会自动修改被分析的项目。

This is the self-contained **0.2.0 implementation** in `contextforge/` for CS5351. It extends the team's existing `week4_初版方案/` prototype; it is not a claim that all code was newly written by one member. All original member files remain outside this folder, unchanged.

## Start here

- [Final course report and presentation](../docs/final/SUBMISSION_ZH.md) and [current integration validation](docs/FINAL_VALIDATION.md).
- [English / Chinese project entry](../README.md) · [中文说明](../README_ZH.md).
- [Build and verify a complete course source ZIP](../docs/SUBMISSION.md).
- [Next team session: three-case human-review pilot / 下一次组会入口](evaluation/human_review/README.md) — prepared materials; no human results collected yet.
- [Architecture and requirements](docs/ARCHITECTURE.md)
- [Five-minute demonstration](docs/DEMO.md)
- [Current validation evidence](docs/VALIDATION.md)
- [Course progress and remaining human work](docs/COURSE_PROGRESS.md)
- [Provenance and changes from the existing prototype](docs/PROVENANCE.md)
- [Offline report viewer](tools/report_viewer/index.html)

## Install and run

Use Python **3.11 or newer**. Run these commands inside `contextforge/`:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"

python -m contextforge build \
  --repo examples/login_demo --task fix \
  --changed src/auth/login.py --budget 4096 \
  --out-dir .contextforge-output/login-01
```

On Windows, create the environment with `py -m venv .venv` and activate it with `.venv\Scripts\Activate.ps1`. Installation downloads dependencies; the installed compiler itself runs locally without network or model/API calls.

The command creates `bundle.md` and `report.json`. The bundle contains source excerpts; the report records source paths and lines, selection reasons, diagnostics, and byte counts. Open the report viewer locally and select both files to inspect them.

Verify that a report and bundle still form a consistent pair:

```bash
python -m contextforge verify \
  --report .contextforge-output/login-01/report.json \
  --bundle .contextforge-output/login-01/bundle.md
```

`verify` returns `0` for a consistent pair or `2` for invalid/mismatched input. Its JSON output reports the original `compilation_status` separately: an intact `overflow` result is still an overflow. The SHA-256 check detects a changed or mismatched bundle; it does not authenticate an author or prove the instructions are correct.

- `--task`: `feature`, `fix`, `refactor`, `test`, or `docs`.
- `--changed`: a repository-relative path; repeat it for several files. Alternatively, use `--changed-files changes.json` with a JSON array of paths.
- `--budget`: maximum **UTF-8 bytes**, including wrappers, not model tokens.
- `--out-dir`: a **new** directory. Existing output is never overwritten; choose a different name for each run.
- `build` exit codes: `0` completed without warnings; `1` output is available but needs review or exceeds the budget to preserve required rules; `2` invalid input or another fatal error, with no new result pair published.

The compiler reads root/nested `AGENTS.md` and `.github/instructions/*.instructions.md` files. Rules are required unless explicitly made optional in `.contextforge.toml`. The demo's UI block is optional for UI feature/refactoring work; it is not included for the authentication fix above.

## Verify

```bash
python -m ruff check src/contextforge
python -m pytest -q
python tools/validate.py --output .contextforge-output/validation-01
python -m evaluation.run \
  --cases evaluation/cases.json \
  --performance evaluation/performance_case.json \
  --output .contextforge-output/evaluation-01
python -m evaluation.run \
  --cases evaluation/real_cases/real_cases.cases.json \
  --output .contextforge-output/real-evaluation-01
```

`tools/validate.py` runs the complete local suite, evaluation, demo, package build and clean-wheel installation, recording real commands and source hashes. The clean-install check needs dependency downloads; the compiler and synthetic evaluation themselves are offline. Use a fresh output name on each run. For the recorded dependency versions, install `requirements-dev.lock` first. The repository includes synthetic tests and comparisons, not collected human relevance labels or proof that an LLM writes better code. Current results, environment details, and limitations belong in `docs/VALIDATION.md`; no historical result is represented as a new run. Recorded environments so far: **macOS 26.6.2/arm64** (original 0.2.0 acceptance, 2026-10-04) and **Windows 11/AMD64** (follow-up run, 2026-10-06: 14/14 checks, p95 722.018 ms), plus 12 frozen real-repository cases with results in the same document.

`ci/verify.yml.example` remains the design template. The follow-up branch adds an active `.github/workflows/contextforge.yml` at the repository root with per-OS compatibility jobs (pytest, synthetic and frozen real-case evaluation without the performance contract, wheel install demo on ubuntu/windows/macos); it passes `actionlint` and [all six GitHub jobs](https://github.com/hardwork-xu/cs5351-team-project/actions/runs/37505404589) on the published Week 6 follow-up (2026-10-07). 本目录可以独立安装和测试；完整课程还需要同学真实参与、每周记录和最终人工评审。

## 72610903 week6 / 72610903 — Week 6

The personal follow-up adds Windows test repair, compatibility CI, twelve
pinned real-repository cases, exact source-byte/provenance validation,
complete excluded-source assertions and upstream license/NOTICE copies.
After the October 7 repairs, Windows reports **354 passed / 6 skipped** and
all twelve real cases pass. See the [personal contribution](../docs/members/week-06-72610903.md)
and [validation](docs/VALIDATION.md) for dates, provenance and limits.

中文：本周个人续作补齐 Windows 测试修复、跨平台 CI、十二个冻结真实案例、
来源字节与哈希校验、完整作用域排除断言及上游许可材料。10 月 7 日修复后
Windows 测试 354 通过、6 跳过，十二案例全通过，核心实现及原成员署名保留。
