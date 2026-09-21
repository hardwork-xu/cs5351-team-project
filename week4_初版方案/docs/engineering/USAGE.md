# ContextForge v0.1 — run notes

Local-only CLI. It reads a repository's instruction files and writes a paired, traceable bundle.
It never runs model/API calls, never executes the analyzed repository's commands, and never installs
that repository's dependencies.

## Install (isolated, developer tooling only)

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install -i https://pypi.org/simple -e ".[dev]"
```

The exact developer dependency set is pinned in `requirements-dev.lock`.

## Build a bundle

```bash
python -m contextforge build \
  --repo examples/login_demo --task fix \
  --changed src/auth/login.py --budget 4096 \
  --out-dir .contextforge-output/login-demo
```

- `--task` is one of `feature`, `fix`, `refactor`, `test`, `docs`.
- Pass many changed files with repeated `--changed` OR a JSON array via `--changed-files` (mutually exclusive).
- `--budget` is a non-negative integer in bytes (`--budget-unit` only accepts `bytes`).
- `--out-dir` must not already exist; existing directories are never overwritten.
- Exit codes: `0` success, `1` complete-but-needs-review or required-overflow, `2` argument/config/read/security/write failure (no product published).

## Tests

```bash
.venv/Scripts/python.exe -m pytest -q
```

The suite uses `--basetemp=.pytest-tmp` (from `pyproject.toml` addopts) so temp artifacts stay
inside the workspace. On this machine that directory carries an ACL that blocks pytest from
cleaning it, so runs here pass `--basetemp=.pytest-run-tmp` instead:

```bash
.venv/Scripts/python.exe -m pytest -q --basetemp=.pytest-run-tmp
```

Latest local run: `187 passed, 1 skipped` — the single skip is reported by pytest as
`tests/test_security.py:58: symlink creation needs privileges/POSIX here`. Full log:
`.contextforge-output/r7-pytest.log`.

## Offline evaluation harness

```bash
.venv/Scripts/python.exe -m evaluation.run \
  --cases evaluation/cases.json --performance evaluation/performance_case.json \
  --output .contextforge-output/eval-r7-20260921
```

The output directory must not exist. `synthetic_expected` is asserted, not echoed; a mismatch
exits `1` and is written to `assertions.json`. See `evaluation/README.md`. Human labels stay
uncollected in v0.1 (`--labels` exists but nothing ships to feed it).

## Result viewer (development aid, not the product)

```bash
# 1) real CLI artifacts for a demo (new output root every time)
.venv/Scripts/python.exe tools/report_viewer/generate_examples.py \
  --out-dir .contextforge-output/viewer-demo-01
# 2) open tools/report_viewer/index.html in a browser (file:// is enough) and pick report.json + bundle.md
# 3) optional automated browser acceptance (headless Chrome/Edge over DevTools, stdlib only)
.venv/Scripts/python.exe tools/report_viewer/browser_acceptance.py --browser chrome
.venv/Scripts/python.exe tools/report_viewer/browser_acceptance.py --browser edge --prefix edge-
```

The viewer never talks to a backend, never runs Python, never executes imported content; the CLI
remains the only product entry point. Details: `tools/report_viewer/README.md`, acceptance results:
`docs/FRONTEND_TEST_REPORT.md`.

## Packaging check (offline)

```bash
.venv/Scripts/python.exe -m pip wheel . --no-deps --no-build-isolation -w .contextforge-output/wheel-r7
```

Verified on 2026-09-21: the wheel builds offline, and installing it with `--no-deps` into a fresh
`python -m venv` gives a working `contextforge build` console script. Caveat worth stating: the two
runtime dependencies (`markdown-it-py`, `PyYAML`) were copied from the developer venv because no
package index was reachable, so this proves the wheel and its entry point, not dependency
resolution from an index.
