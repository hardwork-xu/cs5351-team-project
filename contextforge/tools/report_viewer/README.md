# Offline report viewer

This single HTML page displays a manually selected `report.json` and `bundle.md`. It is an optional inspection aid; the compiler remains the local CLI. The viewer does not call a model, run Python, recompile instructions, or contact a backend.

中文提示：先运行 CLI 生成结果，再在本页面选择同一次构建的两个文件。新版会核对 SHA-256；旧报告没有哈希时会明确提示。查看结果不会修改或删除磁盘文件。

## Open a result

Run these commands from the `contextforge/` directory after [installation](../../README.md):

```bash
python -m contextforge build \
  --repo examples/login_demo --task fix \
  --changed src/auth/login.py --budget 4096 \
  --out-dir .contextforge-output/viewer-login-01
```

1. Open [index.html](index.html) in a browser.
2. Select `.contextforge-output/viewer-login-01/report.json` and its paired `bundle.md`.
3. Click **加载并显示** (“Load and display”).
4. Inspect the status, budget, rule decisions, diagnostics, and raw bundle.
5. **清空结果** (“Clear results”) only clears the page. It does not delete files.

Selecting a different input clears the previous display so old and new results are not silently mixed. The page reads only the files selected by the user and displays imported text as text, not executable HTML or rendered Markdown.

## Integrity checks and compatibility

For new reports containing `integrity.algorithm: sha256`, the viewer calculates the selected bundle's SHA-256 digest and compares it with `integrity.bundle_sha256`.

- An invalid digest declaration or hash mismatch is rejected, including a different bundle with the **same byte length**.
- A legacy report without integrity metadata can be displayed with a prominent warning: equal-length mismatches cannot be detected. It is not labelled digest-verified.
- A successful hash check only means that the bundle matches the digest declared in the selected report. It is **not authorship authentication**, a signature, or proof of instruction correctness. Someone able to replace both files can create a new matching pair.
- Compilation status remains separate. An intact result can still be `needs_review` or `overflow`; the viewer does not turn it into a successful compilation.

SHA-256 checking uses the browser's Web Crypto API. If it is unavailable for a local file page, use the CLI verification command or serve only this viewer directory on loopback:

```bash
python -m contextforge verify \
  --report .contextforge-output/viewer-login-01/report.json \
  --bundle .contextforge-output/viewer-login-01/bundle.md

# Optional browser fallback; stop it with Ctrl+C when finished.
python -m http.server 8765 --bind 127.0.0.1 --directory tools/report_viewer
```

For the fallback, open `http://127.0.0.1:8765/` and manually select the two files. The server does not compile or upload them. Do not bind a viewer demonstration server to a public interface.

The CLI `verify` command requires integrity-bearing reports. It returns `0` for a consistent pair or `2` for invalid/mismatched input, with the original `compilation_status` in its JSON output.

## Generate demonstration cases

```bash
python tools/report_viewer/generate_examples.py \
  --out-dir .contextforge-output/viewer-demo-01
```

The generator creates synthetic repositories, invokes the real CLI, and checks expected exits, statuses, diagnostics, rule states, and byte counts. It writes commands, artifact digests, and assertion outcomes to `runs.json`; it refuses an existing output root. These are synthetic checks, not human-labelled examples.

| Result directory | Expected build exit | Expected status or behavior |
| --- | --- | --- |
| `01_login_ok` | 0 | `ok`; irrelevant optional UI content excluded |
| `02_missing_reference` | 1 | `needs_review`; missing local reference |
| `03_overflow_1byte` | 1 | `overflow`; required text preserved |
| `04_unknown_glob` | 1 | Uncertain scope retained for review |
| `05_empty_changed` | 1 | Empty changed-file array flagged |
| `06_conflict_two_keys` | 1 | Two declared structured conflicts |
| `07_chinese_bom_crlf` | 0 | Chinese text, BOM, and CRLF handled |
| `08_reference_style` | 1 | Conservative Markdown fallback and missing reference |
| `09_illegal_config_glob` | 2 | Invalid policy rejected; no result pair |
| `10_existing_output` | 2 | Existing output refused and preserved |

Choose files under `results/<scenario>/`; the two negative-only cases intentionally have no new pair to view. Use a new output directory for each run.

## Validation and limits

See [current validation evidence](../../docs/VALIDATION.md) for actual browser/runtime checks, versions, and remaining gaps, and [the demonstration guide](../../docs/DEMO.md) for a presentation sequence. No historical browser pass count or unavailable screenshot is offered as evidence for this version.

The viewer imposes a **32 MiB per-file import limit**, distinct from compiler input limits. It provides structural checks and pair integrity checks, not a complete reimplementation of the compiler or a security sandbox. It does not resolve references, judge relevance, compare several runs, export files, or promise accessibility/cross-browser behavior that has not been tested.
