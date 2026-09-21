# ContextForge v0.1 — Development Progress

This file records only real technical-task execution facts for this prototype build.
It is **not** a weekly record and does **not** replace member-authored materials.
The Week 3 plan remains a *to-be-confirmed* proposal; starting this build is not professor
approval nor a confirmed member split. See `docs/engineering/CONTEXTFORGE_MVP_SPEC.md` §1.

## Workspace reality check (important discrepancy)

The current working directory `F:\cs5351` is the **开发工具 handoff package**, not the
`hardwork-xu/cs5351-team-project` repository. At build start it contained only:
`README_FIRST.md` and `docs/engineering/` (the two engineering docs).

Files the startup prompt asks to read that are **absent here** (so could not be preserved/merged):
`AGENTS.md`, `README.md`, `GITHUB-GUIDE.md`, `docs/topic-selection.md`,
`week3_zheng shitao/ContextForge_待确认落实方案.md`, and any prior src/tests/lock files.

Consequences recorded honestly:
- There was **no pre-existing git repo**; `git status` initially failed with "not a git repository".
  To honor "do not develop on main / keep local", a fresh local repo was initialized on branch
  `feature/contextforge-v0.1`. No remote, no push, no PR, no merge.
- There is no upstream "5b96a25..." commit to diff against; the real base commit is the local
  init recorded below.
- The engineering spec is self-contained and is used as the sole build contract.

## Environment (measured)

- Platform: Windows 10 (10.0.26200), shell Git Bash.
- Interpreter used for the venv: **CPython 3.11.14** (default system `python` was 3.9 / 3.10,
  which lack `tomllib`; 3.11+ is the spec's floor and only this version is actually exercised).
- venv: `.venv/` (workspace-local). pip index default `pypi.ngc.nvidia.com` had flaky SSL;
  dependency install was completed against `https://pypi.org/simple`.
- Locked deps (`requirements-dev.lock`): markdown-it-py==4.2.0, mdurl==0.1.2, PyYAML==6.0.3,
  pytest==9.1.1, pluggy==1.6.0, iniconfig==2.3.0, packaging==26.3, Pygments==2.21.0, colorama==0.4.6.
  `pip check`: No broken requirements found.

---

## Task: T1 — Engineering entry, models, config & path contracts
Status: complete

Files created:
- `pyproject.toml`, `.gitignore`, `requirements-dev.lock`
- `src/contextforge/{__init__,__main__,models,errors,paths,config,cli,cli_inputs}.py`, `py.typed`
- `tests/test_paths.py`, `tests/test_config.py`

Behavior tests (representing contract rows A06, A14, A17–A19, A37-basics):
- paths: `test_backslash_and_dotdot_prefix_and_collapse`, `test_chinese_path_and_sort_dedupe`,
  `test_rejected_paths` (10 parametrized rejections), `test_directory_segment_boundary`.
- config: default-absent / explicit-missing, valid optional override, filter-without-optional,
  unknown field, unsupported schema, bool-as-int, invalid task enum, bind default/no-match/ambiguous.

Commands run:
- `.venv/Scripts/python.exe -m pytest tests/test_paths.py tests/test_config.py -q`
- `.venv/Scripts/python.exe -m contextforge --version`
- `.venv/Scripts/python.exe -m contextforge --help`
- `.venv/Scripts/python.exe -m pip freeze > requirements-dev.lock`
- `.venv/Scripts/python.exe -m pip check`

Observed results:
- pytest: **24 passed** (after pointing `--basetemp` at a workspace dir; default system temp root
  `pytest-of-<user>` raised WinError 5 PermissionError — an environment issue, not product behavior).
- `--version` -> `contextforge 0.1.0` (rc 0). `--help` -> rc 0 without scanning any repo.
- `pip check` -> No broken requirements found.

Notes: The `build` subcommand is wired to `service`/`output` modules that are implemented in later
tasks; it is intentionally not exercised in T1 and must not be claimed complete.

Unverified: readers/scope/render/checks/selector/report/output/service (later tasks).

Next: T2 — discovery of both instruction formats, Markdown slicing, source line numbers.

---

## Task: T2 — Discovery, Markdown slicing, source line numbers
Status: complete

Files created:
- `src/contextforge/readers.py`, `tests/test_readers.py`

Behavior tests (matrix A01, A02, A04, A05, A06, A07, A09): root+nested AGENTS, frontmatter line
offset on original lines, instructions in a subdirectory, heading-stack slicing + exact reassembly,
pseudo-heading inside a code fence (not split), setext + preface, BOM/CRLF/Chinese + bytes≠chars,
no-input-files warning, blank-file recorded-but-no-rule, stable 64-hex IDs.

Commands run:
- `.venv/Scripts/python.exe -m pytest tests/test_readers.py -q`  (red first: `ModuleNotFoundError: contextforge.readers`)
- `.venv/Scripts/python.exe -m pytest -q`

Observed results:
- Full suite: **34 passed**. One initial failure was a test bug (comparing a tuple heading against a
  list literal), corrected; implementation behavior matched the spec.

Implementation notes / honest limitations:
- Top-level heading boundaries use markdown-it-py CommonMark token `map` (source-line) + level-0 filter,
  so `#` inside fences/lists/blockquotes are not treated as boundaries (A05).
- Reference-style-link fallback (A08) uses a documented line-level heuristic (a `[label]:` definition
  line outside a fenced block triggers whole-file degrade). It is intentionally conservative, not a
  full reference dependency graph.
- Restricted YAML frontmatter via `yaml.compose` + SafeLoader node inspection rejects duplicate keys,
  anchors/aliases, non-`applyTo` keys and non-scalar values -> whole-file review block (A09, A10).
- Symlinked input files/dirs raise `INPUT_SYMLINK`; resource limits (1000 files / 2 MiB / 16 MiB) raise
  `RESOURCE_LIMIT`. Real symlink behavior is exercised only where the OS permits it (see T7 security tests).

Unverified: glob/scope classification (T3), rendering/report/output (T4), checks (T5), budget (T6), full CLI (T7).

Next: T3 — conservative scope resolution, supported glob subset, optional relevance.

---

## Task: T3 — Conservative scope & optional relevance
Status: complete (committed within the T2 commit as `scope.py`; recorded separately here)

Files created: `src/contextforge/scope.py`, `tests/test_scope.py`

Behavior tests (matrix A11, A12, A13, A15, A16): glob table incl. `**/*.py` matching a root file,
`src/**/*.py` zero/multi-level, `*.py` not crossing `/`, `src/*` not matching `src/a/b.py`;
unsupported patterns (`{a,b}`, `[bc]`, `!`) -> unknown not not_matched; nested+root coexist,
unrelated dir -> out_of_scope; empty changed list keeps global and protects path-dependent rules;
required never dropped by task filter; optional task/path mismatch; unknown beats optional relevance;
global optional with a path filter under empty changed -> needs_review.

Commands run / results: `.venv/Scripts/python.exe -m pytest tests/test_scope.py -q` -> **19 passed**.

Implementation note: a small hand-written segmented glob matcher (no extra dependency), per spec 7.2.

---

## Task: T4 — Pure render, report construction, atomic paired publish
Status: complete

Files created: `src/contextforge/render.py`, `src/contextforge/report.py`, `src/contextforge/output.py`,
`tests/test_report.py`

Behavior tests (matrix A33, A34-basics, A41, A42): bundle header + `Source:` line; a raw ```` fence in
the source cannot close the adaptive outer fence; products contain no absolute path / drive letter /
ISO timestamp; report cross-checks included set vs bundle bytes vs state counts; overflow -> status
`overflow`; report bytes stable & end with single LF; publish creates a fresh dir pair; existing dir
never overwritten; second-file write failure leaves no published dir and no leftover temp.

Commands run / results: `.venv/Scripts/python.exe -m pytest tests/test_report.py -q` -> **9 passed**.

Implementation notes:
- `render_bundle` is the sole size truth (verbatim per spec 11.2); selector will call it for metering.
- `report.py` reads budget numbers from the SelectionResult (does not recompute) and serializes with
  `sort_keys=True, indent=2` + one LF, `ensure_ascii=False`.
- `output.py` publishes via same-filesystem temp-dir + `os.replace`; failure path removes only its own
  temp dir. The bundle/report length cross-check against the report number happens in `service.py` (T7).

Unverified: checks (T5), budget/selector (T6), end-to-end CLI + security/repro (T7), baselines/eval (T8).

Next: T5 — reference existence and structured-constraint checks over eligible rules.

---

## Task: T5 — Reference and structured-constraint checks
Status: complete

Files created: `src/contextforge/checks.py`, `tests/test_checks.py`

Behavior tests (matrix A08-def, A20-A26): inline link/image extraction recurses into markdown-it
`inline` token children; fenced pseudo-links are ignored while a prose image is still checked;
missing local reference -> `REFERENCE_MISSING` warning that protects the source rule; existing
relative reference -> `REFERENCE_OK` info with `target_kind`, no protection; remote and anchor links
-> info only (`REMOTE_REFERENCE_UNCHECKED` / `ANCHOR_NOT_CHECKED`), no network; out-of-repo /
absolute / symlink targets -> warning and no read; structured conflict requires same key, different
value, both sides definite AND shared scope (both unfiltered globals OR intersecting effective
files) -> `STRUCTURED_CONFLICT` warning protecting both rules; same value / disjoint -> no conflict;
an unknown-scope side -> `CONSTRAINT_SCOPE_UNKNOWN` info, never a fabricated conflict. Only rules
still eligible before budget are checked (checks_scope = eligible_rules_before_budget).

Commands run / results:
- `.venv/Scripts/python.exe -m pytest tests/test_checks.py -q` -> **7 passed**.
- `.venv/Scripts/python.exe -m pytest -q` -> **69 passed**.

Implementation notes:
- Fixes during red->green: (1) `check_rules` accepts `root=None` (conflict-only unit tests) and skips
  reference walking in that case; (2) `_extract_links` had to descend into `token.children` because
  markdown-it only exposes link/image tokens inside inline children; (3) the conflict/unknown decision
  was rewritten so a non-definite (needs_review) side can never yield a definite conflict.

Unverified: budget/selector (T6), end-to-end CLI + security/repro (T7), baselines/eval (T8).

Next: T6 — required protection and accurate UTF-8 byte budget (selector).

---

## Task: T6 — Required protection and accurate byte budget
Status: complete

Files created: `src/contextforge/selector.py`, `tests/test_selector.py`

Behavior tests (matrix A15, A16, A23, A27-A32, A34): required block kept when budget is exactly the
bundle size, one byte under, and at budget=0 (overflow = full bundle size, required still included);
UTF-8 multibyte Chinese content measured in bytes; an optional block is excluded with reason
`optional_skipped_required_overflow` when required content already overflows; greedy pass skips a
too-large optional (`optional_budget_exceeded`) yet still includes a later smaller one; output order
is `(source_path, start_line, id)` regardless of priority; a check-protected optional is promoted to
`needs_review` and kept even beyond the required-only budget; every rule has exactly one decision and
the included set equals the set rendered in `render_bundle(included_rules)` with matching bytes.

Commands run / results:
- `.venv/Scripts/python.exe -m pytest tests/test_selector.py -q` -> **8 passed**.
- `.venv/Scripts/python.exe -m pytest -q` -> **77 passed**.

Implementation notes:
- R = determined-required + needs_review + check-promoted optionals; O = remaining optional. Every
  trial is measured with `len(render_bundle(R ∪ selected ∪ {candidate}))`, so wrapper overhead is
  counted (H08); no body-length summation is used.
- Optional candidates sorted by `(-priority, source_path, start_line, id)`; deterministic greedy, not
  a knapsack optimum. `budget_unit` is carried from the TaskSpec.

Unverified: end-to-end CLI + security/repro (T7), baselines/eval (T8).

Next: T7 — full CLI service wiring, examples, security and reproducibility tests.

---

## Task: T7 — Full CLI wiring, example, security and reproducibility
Status: complete

Files created: `src/contextforge/service.py`, `examples/login_demo/{AGENTS.md,.contextforge.toml,docs/testing.md,src/auth/AGENTS.md,src/auth/login.py,.github/instructions/python.instructions.md}`,
`tests/test_cli.py`, `tests/test_security.py`, `tests/test_reproducibility.py`, `docs/engineering/USAGE.md`

Behavior tests:
- CLI (A07, A13, A32, A34-A40): normal feature build exits 0 and the optional UI block is
  `included_optional`; required overflow (budget=1) publishes BOTH files and exits 1 with status
  `overflow`; a missing local reference exits 1 with status `needs_review`; an existing out-dir is
  never overwritten (exit 2, old file kept, no report written); unsupported `--budget-unit` and
  mutually-exclusive `--changed`/`--changed-files` exit 2 with no output dir; invalid `--task` exits
  2; `--help`/`--version` exit 0 without scanning; report `included` ids equal the bundle rule ids.
- Security (A39): code fenced inside instructions is never executed (no sentinel file created); the
  analyzer does not import an analyzed package with an import side effect; non-UTF-8 input is fatal
  (exit 2, nothing published); symlinked input refused (POSIX-only test, skipped on Windows).
- Reproducibility (A35, A36): 30 in-process compilations are byte-identical; three separate output
  dirs are identical; two `PYTHONHASHSEED` values (0 vs 12345) via subprocess produce identical
  bundle+report bytes.

Commands run / results:
- `.venv/Scripts/python.exe -m contextforge build --repo examples/login_demo --task fix --changed src/auth/login.py --budget 4096 --out-dir .contextforge-output/smoke` -> **exit 0**, status ok, UI `excluded_optional`.
- `.venv/Scripts/python.exe -m pytest tests/test_cli.py -q` -> **11 passed**.
- `.venv/Scripts/python.exe -m pytest tests/test_security.py tests/test_reproducibility.py -q` -> **6 passed, 1 skipped**.
- `.venv/Scripts/python.exe -m pytest -q` -> **94 passed, 1 skipped**.

Implementation notes:
- `service.compile_repository` runs the fixed order, cross-verifies bundle length vs report number vs
  included-id set before returning (raises `INTERNAL_ERROR` -> exit 2 on any disagreement), and maps
  status to exit code (0 ok, 1 needs_review/overflow). It writes nothing; publishing stays in
  `output.write_outputs` invoked by the CLI.
- The example deliberately has no executable product code; `src/auth/login.py` is an inert stub that
  the tool only treats as a changed-file path, never imports.

Unverified: symlink-refusal path (Windows, skipped here — needs a POSIX/privileged host); baselines/eval (T8).

Next: T8 — three baselines, 12 evaluation cases, metrics and VALIDATION_REPORT.

---

## Task: T8 — Baselines, 12 cases, metrics and validation report
Status: complete

Files created: `evaluation/__init__.py`, `evaluation/baselines.py`, `evaluation/run.py`,
`evaluation/cases.json`, `evaluation/labels.schema.json`, `evaluation/README.md`,
`tests/test_evaluation.py`, `docs/VALIDATION_REPORT.md`. Updated: `pyproject.toml`
(`pythonpath = ["."]` so `evaluation` imports in tests), `docs/engineering/USAGE.md`.

Behavior tests (matrix A35, A44-A46): `select_baseline` accepts only `all`/`path` (raises otherwise);
`all` returns every discovered rule and `path` never re-applies optional task filtering (drops only
determined source-scope mismatches); `calculate_metrics` with `human_labels=None` yields
`required_retention`/`irrelevant_body_ratio` = null and status `not_collected`; zero denominators give
null not errors; with provided labels retention/ratio compute. Metrics are identical regardless of run.

Commands run / results:
- `.venv/Scripts/python.exe -m evaluation.run --cases evaluation/cases.json --output .contextforge-output/eval-results` -> **exit 0**, 12 cases, metrics.json + perf.csv written.
- Verified all `contextforge` exit codes matched each case's `synthetic_expected` (ALL_EXPECT True).
- `.venv/Scripts/python.exe -m pytest tests/test_evaluation.py -q` -> **6 passed**.
- `.venv/Scripts/python.exe -m pytest -q` -> **100 passed, 1 skipped** (symlink test, Windows).
- `.venv/Scripts/python.exe -m pip check` -> **No broken requirements found** (exit 0).
- Three demos (see VALIDATION_REPORT §3): normal exit 0 / needs_review exit 1 / overflow exit 1, all
  with `report.bundle_bytes == len(bundle.md)`.

Implementation notes:
- Baselines reuse the same `ReadResult`/`ScopedRule`/`render_bundle` as the product, so size numbers
  are directly comparable. Timing (5 warmup + 30 measure, p50=rank15, p95=rank29) lives only in
  `perf.csv`; the deterministic `metrics.json` carries no durations.
- `labels.schema.json` is a future contract only; no human ground truth was collected, so no metric
  was fabricated. Cases are synthetic and labeled `synthetic_expected`.

Unverified: symlink refusal on real FS; Python other than 3.11.14; non-Windows platforms; CI;
human-labelled metrics.

Next: none — T1-T8 delivered locally. Stopping; no v0.2 scope expansion.

---
---

# Remediation R1–R7 (2026-09-21, appended; nothing above is rewritten)

Everything above this line is the original T1–T8 record and keeps its historical dates and numbers.
This appendix records the R1–R7 remediation that followed the independent audit
(`.contextforge-output/audit-20260921/REVIEW.md`, kept as history) and the plan
`docs/superpowers/plans/2026-09-21-contextforge-remediation.md`.

**Method actually used, per the plan:** for every audited defect a behavior test was added first and
observed failing, then the smallest fix, then re-run. Audit probe scripts were **not** treated as
passing because they exited 0 — their observables were converted into assertions
(`evaluation/run.py` now fails when `synthetic_expected` disagrees; `generate_examples.py` returns
non-zero and lists failed assertions). The old 100 passed / 1 skipped baseline was never edited down;
it grew to **187 passed / 1 skipped** (188 collected).

Environment for this whole appendix: same machine, `.venv` CPython 3.11.14, markdown-it-py 4.2.0,
PyYAML 6.0.3, pytest 9.1.1, Git Bash. Test command used throughout:
`.venv/Scripts/python.exe -m pytest -q --basetemp=.pytest-run-tmp` — the configured default
`--basetemp=.pytest-tmp` (`pyproject.toml:29`) hits a WinError 5 on this machine's ACL, so a writable
workspace dir is substituted; `.pytest-run-tmp/` was added to `.gitignore`.

## R1 — path / junction / reference-escape / read-permission / resource limits / output location
Status: complete

Tests added first (`tests/test_remediation_r1.py`, 13): `test_is_link_entry_detects_junction`,
`test_junction_inside_repo_is_refused`, `test_symlinked_instruction_file_refused`,
`test_discovery_refuses_junction_without_privileges`, `test_output_scan_link_refused`,
`test_reference_with_encoded_backslash_traversal_not_accessed`,
`test_legitimate_parent_reference_inside_repo_still_allowed`,
`test_scan_permission_error_is_fatal_not_empty_repo`,
`test_output_inside_repo_must_be_under_root_output_dir`,
`test_failure_after_old_output_keeps_old_files`, `test_file_size_limit_is_enforced`,
`test_total_bytes_and_file_count_limits_are_enforced`,
`test_bounded_read_does_not_load_whole_oversized_file`.

Fixes: whole-component link detection using Windows-compatible reparse-point checks (no newer-Python
API), link entries detected *before* boundary/target checks; references decoded once and the
outside-repo decision taken before any Windows separator interpretation, so `..%5Coutside%5C…`
cannot reach a sibling directory (and no existence/read call is made — asserted); a `PermissionError`
during scan is fatal `INPUT_SCAN_ERROR` (exit 2) instead of collapsing into `NO_INSTRUCTION_FILES`;
bounded reads (cap+1 byte) with real file-count / per-file / total-bytes limits; output location must
be either a fresh dir under `<repo>/.contextforge-output/…` or outside the input root, `repo/src/generated`
is refused, and a failing run keeps any pre-existing output untouched.

Verification: R1 file 13 passed; full suite green afterwards. Real symlink creation still needs
privileges, so the one POSIX-only test remains skipped and the junction equivalents carry the
behavior on Windows.

## R2 — YAML/glob conservatism, illegal config, needs_review and exit codes
Status: complete

Tests added first (`tests/test_remediation_r2.py`, 27, incl. a 14-way parametrized
`test_uncertain_frontmatter_keeps_everything`) plus `test_second_yaml_document_is_rejected`,
`test_applyto_still_string_only_and_null_is_not_a_pattern`, `test_extglob_and_brace_patterns_are_unknown`
(4 params), `test_mixed_valid_and_unknown_applyto_is_unknown`, `test_unknown_applyto_keeps_rule_conservatively`,
`test_reference_style_and_empty_changed_also_diagnose`,
`test_empty_changed_files_diagnosed_even_with_only_global_rules`,
`test_same_illegal_pattern_in_config_paths_is_fatal`, `test_supported_config_paths_still_accepted`,
`test_status_precedence_overflow_beats_needs_review`,
`test_needs_review_rules_without_warnings_still_exit_one`.

Fixes: frontmatter inspection moved to the event/token level so anchors, aliases, merge keys, custom
tags, duplicate keys, nested collections and a second document all degrade the whole file with the
original text intact and `included=true`; glob support defined in exactly one place
(`scope.glob_pattern_supported`) so an unsupported pattern is `unknown` (never `not_matched`) in
instruction files while the same pattern in TOML `paths` is fatal `CONFIG_INVALID`; empty changed
list always emits `EMPTY_CHANGED_FILES` even with only global rules; top-level status precedence
`overflow > needs_review > ok` enforced with its diagnostic reasons kept, and needs-review rules
exit 1 even when no warning-level diagnostic exists.

## R3 — raw hash, body/line numbers, frontmatter metadata, reference-style Markdown, wrapper check
Status: complete (with R4 in one test file, 19 tests)

Tests: `test_raw_sha256_is_digest_of_original_bytes`,
`test_blocks_reassemble_exact_original_text` (7 params: whitespace-only preface, U+2028, U+0085,
missing trailing LF, setext with preface, list/quote/fence, setext underline mid-block),
`test_unicode_line_separator_does_not_shift_slice`,
`test_frontmatter_original_text_and_lines_in_report`,
`test_reference_style_file_degrades_whole_and_reports_missing`,
`test_instruction_file_with_reference_style_degrades_once`,
`test_pseudo_reference_definition_in_code_block_is_not_a_definition`,
`test_body_containing_rule_wrapper_sample_compiles`, `test_wrapper_ids_ignore_nested_fences`.

Fixes: normalization (BOM strip, CRLF/CR→LF) is parsing-only — the recorded `raw_sha256` and size are
of the original bytes; physical line numbers count LF boundaries after that normalization, and the
reassembled blocks equal the normalized body exactly; valid frontmatter text + original line numbers
are carried into the report; reference definitions/uses are detected from the CommonMark token stream
so a `[x]: url` line inside a fence is not a definition and a cross-section reference degrades the
whole file once; the service wrapper verification no longer mistakes excerpt content that literally
contains `## Rule sample` (or a nested fence) for the wrapper — included set, final byte count and
report cross-checks are all still enforced.

## R4 — diagnostic identity, counts and config locations
Status: complete

Tests: `test_two_different_missing_targets_are_both_reported`,
`test_duplicate_identical_problem_is_deduplicated`,
`test_two_conflicting_keys_produce_two_diagnostics`,
`test_one_key_over_many_common_paths_is_one_conflict`.

Fixes: the sorting key and the diagnostic identity are separated — identity is
`(code, severity, source_refs, rule_ids, canonical details)` serialized stably, so two missing targets
in one block stay two diagnostics while the same problem repeated dedupes to one, and one conflicting
key covering many common paths yields one conflict instead of N. Conflict `details.config_refs` carry
the real config path and `rules[i]` positions matching the reported values and sources.
`summary.info_count/warning_count` are computed from the final deduplicated list, so report counts and
diagnostics agree (asserted in `tests/test_report.py` and by the evaluation assertions).

## R5 — evaluation metrics, labels, real assertions and end-to-end CLI timing
Status: complete (26 tests in `tests/test_evaluation.py`)

Fixes / additions: `irrelevant_body_ratio` denominator is the included body bytes (an empty bundle is
`null`, not 0) — the failing case from the plan (`10` of `10` included = 1.0) is now a test;
`--labels PATH` loads a `case_id → labels` map, validates every referenced rule id against the actual
snapshot (unknown ids abort the run rather than skewing a metric), and absence stays
`not_collected`; diagnostic TP/FP/FN match on `code` + normalized `source_refs`, with zero denominators
recorded as `null` and the baselines marked `not_applicable`; `synthetic_expected` (exit code, status,
diagnostic codes present/absent, states present, bundle contains/absent, over-budget, within-budget)
is asserted per case and a deliberate wrong expectation makes the process exit non-zero and list the
mismatch; cases grew 12 → 18 (c13 empty changed files, c14 disjoint constraints, c15 Chinese+BOM+CRLF,
c16 reference-style degrade, c17 same corpus at a non-binding budget, c18 illegal config glob);
all three methods report bundle bytes, overflow and `reduction_vs_all = 1 - C/A` without truncating a
baseline; the timing harness now runs a separate fixed performance corpus
(`evaluation/performance_case.json`, 50 generated instruction files, budget sufficient, expected exit 0)
as **5 warmup + 30 measured `subprocess` CLI runs** (`shell=False`), each into its own fresh output dir,
timing covers start→discover→compile→paired write→exit, `p50` = mean of ranks 15/16 and `p95` = rank 29
(asserted on a known sequence), the 35 bundle/report sha256 sets are compared for determinism, the
existing evaluation output dir is refused, and results are staged then published with one rename so a
crash leaves nothing half-written.

Measured (this machine, real run): p50 **742.638 ms**, p95 **1025.507 ms**, min 540.844, max 1898.137,
mean 780.090, stdev 253.544, determinism identical over 35 runs
(`.contextforge-output/eval-r7-20260921/performance.json`). The unconfirmed ≤1 s goal is reported as-is:
p50 meets it, p95/max do not on this host, and no sample was dropped.

Correction recorded after the R7 acceptance follow-up re-ran the same protocol
(`.contextforge-output/eval-r7b-20260921/performance.json`): p50 **1537.140 ms**, p95 **1917.953 ms**,
min 792.681, max 2267.738, mean 1494.008, stdev 308.738, determinism again identical over 35 runs.
That is ~2× the paragraph above for the same workload on the same host, so the sentence "p50 meets
≤1 s" is **withdrawn** — it was true of one sample only. What did hold across all three runs
(`eval-r5b`, `eval-r7`, `eval-r7b`) is the output: one distinct bundle sha256
`d3ad7e5b…d0fa8` and one distinct report sha256 `f618d164…2146` each time, and `r7b`'s
`metrics.json`/`assertions.json` are byte-identical to `r7`'s. Timing is therefore reported as an
uncontrolled observation; determinism is the verified property.

## R6 — offline result viewer + real demo artifacts + browser acceptance
Status: complete (browser part proven on Chrome and Edge only)

Files: `tools/report_viewer/index.html` (single native file, no backend, no Python, no network, no
model/API/DB/login/deploy), `tools/report_viewer/README.md`, `tools/report_viewer/generate_examples.py`
(10 scenarios, real `python -m contextforge build` per scenario, records command + exit + sha256,
refuses an existing output root, returns non-zero on any failed expectation),
`tools/report_viewer/browser_acceptance.py` (DevTools-protocol driver),
`tools/report_viewer/make_ui_negatives.py` (UI-negative fixture generator, moved from the ignored
output dir into the tool dir on 2026-09-21 and verified to reproduce all 14 fixture files byte-for-byte),
`tests/test_demo_artifacts.py` (8 tests, no browser), and
`docs/FRONTEND_TEST_REPORT.md` + `docs/screenshots/viewer/`.

Page behaviour: pick `report.json` + `bundle.md`, see status, budget, all five rule states, sources and
line numbers, diagnostics and the raw bundle text. Imports are read as bytes, decoded with
`TextDecoder("utf-8", {fatal:true})`, capped at 32 MiB, validated structurally before rendering, and
every text node is set through `textContent` — an `<img src=x onerror=alert(1)>` payload shows as
literal text (0 img elements created, no dialog). Changing either selection invalidates the previous
result immediately, so two runs cannot be confused.

Real browser acceptance (F01–F10 from `docs/engineering/CONTEXTFORGE_VIEWER_TEST_PLAN.md`): **13
assertions passed / 0 failed in both Chrome 153.0.8010.50 and Edge 153.0.4234.48**, headless,
1280×900 and 390×780, with 16 PNGs each plus `evidence.json` / `edge-evidence.json`. Two genuine page
defects were found this way and fixed (a rule-state badge rendered into a detached node; an empty
`reason_codes` list printed as a raw `[]`), and two harness bugs were fixed (probing before the async
file read finished; `:focus-visible` not matching a scripted `.focus()`, so keyboard focus is measured
after a real Tab keypress). Still **未验证**: Firefox/Safari, a headed browser and a human-clicked
native dialog, drag-and-drop, screen readers, touch, imports above 32 MiB, a non-UTF-8 bundle, and
long-session memory behaviour.

## R7 — full regression, A01–A46 mapping, docs
Status: complete, with the acceptance gaps named below recorded rather than papered over

* Full suite: **187 passed, 1 skipped** in 33.58s (`.contextforge-output/r7-pytest.log`); re-run once
  more after the final doc edits and the `make_ui_negatives.py` move: **187 passed, 1 skipped** in
  33.27s. The skip is
  `tests/test_security.py::test_symlinked_input_is_refused` (POSIX-only).
* `python -m pip check`: No broken requirements found.
* Offline wheel: `.contextforge-output/wheel-r7/contextforge-0.1.0-py3-none-any.whl` built with
  `pip wheel . --no-deps --no-build-isolation`, installed into a separate venv and both entry points
  (`contextforge build …` and `python -m contextforge --version`) returned 0. Honest limit: no package
  index was reachable during that check, so `markdown-it-py`/`PyYAML` were copied from `.venv` — this
  validates the metadata and entry points, not a clean-room dependency resolution. The throwaway venv
  used for that check was deleted afterwards, so only the wheel itself remains on disk
  (`.contextforge-output/wheel-r7/`); the commands above reproduce the check.
* Demos in a new dir: all 10 R6 scenarios re-run with exit codes 0/1/1/1/1/1/0/1/2/2 and
  `assertion_failures: 0` (`.contextforge-output/viewer-demo-r6b/runs.json`) — covers normal, missing
  reference, 1-byte overflow, unknown scope, empty changed list, two-key conflict, Chinese/BOM/CRLF,
  reference-style degrade, illegal config, existing output.
* Evaluation re-run: exit 0, 18 cases, `assertions.json` `passed: true`.
* Docs updated: this appendix, `docs/VALIDATION_REPORT.md` (§2–§6, §8 A01–A46 matrix, §9 viewer, §10
  gaps — historical T1–T8 wording replaced only where it was stale, e.g. the 12-case/`perf.csv` §4),
  `docs/engineering/USAGE.md`, `evaluation/README.md`, `evaluation/labels.schema.json`,
  `tools/report_viewer/README.md`, `docs/FRONTEND_TEST_REPORT.md`, and an appended
  "current state" section in `README_FIRST.md` that leaves the original handoff text untouched.
* A01–A46: **39 已验证 / 6 部分验证 (A03, A07, A24, A32, A43, A44) / 1 未验证 (A26)**. The concrete
  missing tests, left open deliberately rather than covered by a weaker assertion: an assertion on
  `report.checks_scope` and on out-of-scope/irrelevant-optional bad links being skipped (A26); CLI cases
  for `--budget -1` and `--budget 1.5` (A32); an unrecognized-argument exit-code case (A43); a CLI
  end-to-end exit-1 run for a repo with no instruction files and a direct "heading-less file → one
  block" test (A07); report-level `reason_codes` for `out_of_scope` (A03); per-variant conflict
  negatives (A24); an explicit shared wrapper/meter check across the three baselines (A44).
  **This paragraph is the state before the follow-up below** — all seven of those rows are now asserted
  and the tally is 46 已验证 / 0 部分验证 / 0 未验证; kept as history per the "append, don't rewrite"
  rule.
* `git diff --check` / `git status` at the end of this work: see the closing note below. No commit,
  push, PR or merge was performed; `.contextforge-output/` stays gitignored so all demo/eval
  artifacts are local-only.

Unverified after R7: real POSIX symlink refusal, any platform other than this Windows host, any Python
other than 3.11.14, human double-annotated metrics, CI, a real coding-assistant experiment, and the
viewer items listed under R6.

## R7 acceptance follow-up — closing the seven short A-matrix rows

Status: complete; 28 new tests, one real product defect found and fixed, tally now 46 已验证 / 0 部分
验证 / 0 未验证.

Trigger: auditing §8 of `docs/VALIDATION_REPORT.md` against `A01–A46` in the MVP spec showed seven rows
(A03, A07, A24, A26, A32, A43, A44) where the behaviour was *probably* right but no test asserted it.
Those rows were scored 部分验证/未验证 rather than being re-labelled.

Work: `tests/test_remediation_r7_matrix.py` (28 tests) written red-first against the current code —
the first execution failed 10 of them. Fixing the run required separating two different kinds of
failure, and both kinds were recorded instead of quietly resolved:

* **Test-author bugs (mine, five of them):** writing outputs inside the synthetic repo tripped the R1
  rule (`OUTPUT_LOCATION_FORBIDDEN`, exit 2) → outputs now live outside the repo; `resolve_scope`
  called with a tuple of policies instead of the `bind_config`/`load_config` mapping →
  `AttributeError`; the A24 "disjoint files" negative was built from two *unfiltered globals*, which
  the spec says must conflict, so it now uses path-filtered optional policies plus a positive control
  that fails if the negatives ever pass vacuously; the A26 state map was keyed on source path alone,
  which collapsed two `AGENTS.md` rules from the same file; the A44 wrapper check compared a *mean*
  per-rule wrapper across methods, but the wrapper is content-dependent (the outer fence adapts to the
  rule body), so it now asserts the additive identity `len(bundle) - prelude == Σ wrapper(rule)`.
  Two assertions I could not make meaningful (`or name == "contextforge"` in a size check; a
  "severity enum is still strict" sanity test) were deleted rather than kept as passing padding.
* **One genuine product defect (A32):** `cli._positive_int` used `int(text)` plus a `< 0` guard, so
  `--budget 1_0` was accepted and compiled as **10**, and `+5`/surrounding whitespace also passed.
  Now a `[0-9]+` `fullmatch` gate rejects them (exit 2, nothing written). This is a fix in
  `src/contextforge/cli.py`, not a loosened expectation; the parametrized negatives
  (`-1`, `1.5`, `abc`, `1_0`) and the legal `--budget 0` case all assert through the real CLI.

Verification of the current tree, re-measured rather than carried over:

* Suite: **215 passed, 1 skipped** (216 collected). Repeated runs of this tree took 17.58s–29.08s
  depending on host load; `.contextforge-output/r7-pytest.log` is a 23.51s run, produced with
  `.venv/Scripts/python.exe -m pytest -q --basetemp=.pytest-run-tmp`.
* Published per-file counts corrected along the way: `test_security.py` had been written up as
  "4 (+1 skip)", which implied 189 collected, but the skip is *one of* those 4; the §2 table is now
  the measured `--collect-only` values summing to 216.
* Evaluation re-run (`.contextforge-output/eval-r7b-20260921`, exit 0, 18 cases): `metrics.json` and
  `assertions.json` byte-identical to `eval-r7-20260921`; `performance.json` is **~2× slower**
  (p50 1537.140 / p95 1917.953 ms) on the same host for the same workload, and both runs still report
  one distinct bundle and one distinct report sha256 over 35 CLI processes. The earlier "p50 meets the
  unconfirmed ≤1 s goal" sentence above is withdrawn in favour of "latency unestablished, determinism
  verified".
* Demo replay (`.contextforge-output/viewer-demo-r7b/run-01`): 17/17 `results/` + 14/14 `repos/` +
  1/1 `inputs/` files byte-identical to `viewer-demo-r6b`, `assertion_failures: 0` over 71 recorded
  checks, exit codes unchanged (0/1/1/1/1/1/0/1/2/2). `tools/report_viewer/index.html` is older than
  both evidence files, so the R6 browser acceptance still covers the shipped page.

* Per-stage plan commands re-run on the current tree: R1 group `tests/test_paths.py
  tests/test_security.py tests/test_cli.py tests/test_report.py` → 36 passed, 1 skipped;
  R2 group (readers/scope/config/cli) → 51 passed; R3 group (readers/report/cli) → 30 passed;
  R4 group (checks/report/reproducibility) → 19 passed; R5 group (evaluation/reproducibility) → 29
  passed; `python -m pip check` → no broken requirements.
* `docs/superpowers/plans/2026-09-21-contextforge-remediation.md` still carried **49 unchecked boxes**
  from when it was written as a forward-looking plan. Each was matched to evidence that exists now
  before ticking (0 left open), and the three items with limits — the real-symlink skip, the
  unconfirmed "≤1 秒" wording (newest p50 1537.140 ms, above it), and the offline-wheel check done
  without a package index — are annotated rather than ticked silently. Plan prose (完成条件, key
  assertion snippets) untouched.
* Git at the end: HEAD still `7e8bd92` on `feature/contextforge-v0.1`, **23 modified + 12 untracked**
  paths, `git diff --check` free of whitespace errors (only the repo-wide CRLF conversion notices).
  Nothing committed, pushed, PR'd or merged; `.contextforge-output/` gitignored so all artifacts above
  are local-only.

Not done here: no commit/push/PR/merge, no existing output directory overwritten (r7b is a new root;
r6b, r7 and r5b logs are all still on disk), no human labels or annotations invented, and the
symlink-on-POSIX sub-case of A37 is still the single skip.
