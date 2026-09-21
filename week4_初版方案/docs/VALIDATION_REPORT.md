# ContextForge v0.1 — validation report (real, local run)

**Date run:** 2026-09-21 (re-run after the R1–R7 remediation; §2–§6, §8–§10 describe the current
working tree, not the T1–T8 baseline this file originally recorded).
**Executor:** local Qoder coding agent (developer only; ContextForge
runtime needs no LLM). **Nature:** this documents what was actually executed on one machine. It is
**not** professor sign-off, a confirmed team division of labor, or a claim of full Copilot/agent
compatibility — those remain to-be-confirmed.

## 1. Environment (as measured)

| item | value |
| --- | --- |
| OS | Windows-10-10.0.26200-SP0 (win32, x64) |
| Python | 3.11.14 (only version actually exercised) |
| markdown-it-py | 4.2.0 |
| PyYAML | 6.0.3 |
| pytest | 9.1.1 |
| Shell for runs | Git Bash on Windows |

Dependencies were installed into `.venv` from `requirements-dev.lock` and `python -m pip check`
returned **"No broken requirements found."** (exit 0). Other Python versions in the "3.11+" range
were **not** tested.

## 2. Test suite

Command: `.venv/Scripts/python.exe -m pytest -q --basetemp=.pytest-run-tmp`
(`pytest.ini`/`pyproject.toml` default `--basetemp=.pytest-tmp` is ACL-locked on this machine, so the
run overrides it to a writable workspace dir; this changes nothing about what is being tested.)
Result of the current tree: **215 passed, 1 skipped** (216 collected) — repeated runs of this tree took
between 17.58s and 29.08s (the log linked below is a 23.51s run), so suite wall time tracks host load
and is not a claim. History, since the
numbers were each measured rather than carried over: the pre-remediation baseline was 100 passed /
1 skipped, the R1–R7 remediation and viewer work took that to 187 / 1 (two runs: 33.58s and 33.27s,
both after intermediate doc/tool edits), and the §8 acceptance follow-up
(`tests/test_remediation_r7_matrix.py`, 28 tests) accounts for the remaining 28. Every one of those
extra tests was written red-first against a real defect or a real un-asserted observable — no old
expectation was loosened and no warning was hidden to get here.

- The single **skip** is `tests/test_security.py::test_symlinked_input_is_refused`
  (`tests/test_security.py:58`, `skipif os.name != "posix"`) — creating a symlink needs
  POSIX/privileges unavailable in this Windows run. The refusal code path is therefore **verified on
  no platform here**; treat it as unverified, not passed. The junction cases in
  `tests/test_remediation_r1.py` *do* run on Windows and pass, so the "outside content is not read"
  guarantee is not wholly untested.
- Per-file collected counts (measured with `--collect-only`, sum 216): `test_paths.py` 13,
  `test_config.py` 11, `test_readers.py` 10, `test_scope.py` 19, `test_report.py` 9,
  `test_checks.py` 7, `test_selector.py` 8, `test_cli.py` 11, `test_security.py` 4 (the skip in the
  previous bullet is one of these 4, not an extra), `test_reproducibility.py` 3,
  `test_evaluation.py` 26, `test_remediation_r1.py` 13, `test_remediation_r2.py` 27,
  `test_remediation_r3_r4.py` 19, `test_remediation_r7_matrix.py` 28,
  `test_demo_artifacts.py` 8. Full log:
  `.contextforge-output/r7-pytest.log`.

## 3. Reproducible demos (real exit codes and bytes, artifacts kept)

`tools/report_viewer/generate_examples.py` builds a synthetic repo per scenario under
`.contextforge-output/viewer-demo-r6b/repos/`, then invokes the **real**
`python -m contextforge build` for each and records the exact command, exit code and sha256 of both
products in `runs.json`. All 10 scenarios' assertions passed (`assertion_failures: 0`). The earlier
T7-era numbers in this section (bundle 936 / 1160 bytes) came from a pre-remediation build and are
replaced by these current, kept artifacts.

| scenario | exit | status | bundle bytes | limit | overflow | rules | warn |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 01_login_ok | 0 | ok | 374 | 4096 | 0 | 3 | 0 |
| 02_missing_reference | 1 | needs_review | 247 | 4096 | 0 | 1 | 1 |
| 03_overflow_1byte | 1 | overflow | 250 | 1 | 249 | 1 | 0 |
| 04_unknown_glob | 1 | needs_review | 260 | 4096 | 0 | 1 | 1 |
| 05_empty_changed | 1 | needs_review | 238 | 4096 | 0 | 1 | 1 |
| 06_conflict_two_keys | 1 | needs_review | 595 | 4096 | 0 | 4 | 2 |
| 07_chinese_bom_crlf | 0 | ok | 259 | 4096 | 0 | 1 | 0 |
| 08_reference_style | 1 | needs_review | 302 | 4096 | 0 | 1 | 3 |
| 09_illegal_config_glob | 2 | — (fatal, nothing published) | — | — | — | — | — |
| 10_existing_output | 2 | — (existing dir untouched) | — | — | — | — | — |

Scenario 03 shows the intended H09 behavior: required content emitted in full (250 bytes against a
1-byte budget, `overflow_bytes` 249) and exit 1 rather than truncation. In every published case
`report.budget.bundle_bytes == len(bundle.md)` byte-for-byte — asserted per run
(`bundle_bytes_match_report`) and re-checked in `tests/test_demo_artifacts.py`. Scenario 10's
pre-existing `results/10_existing_output/keep.txt` is still there and no `bundle.md`/`report.json`
was added, which is the A42 evidence; scenario 09 has an input repo but no result directory at all
(A18/A19/A43 fatal path). The UI-negative fixtures the viewer was tested against — invalid JSON,
`schema_version: 2`, wrong field types, duplicate rule ids, inconsistent counts, a mismatched
bundle/report pair, and an `<img src=x onerror=…>` payload — are in
`.contextforge-output/viewer-ui-negatives/ui/01…07` (regenerate with
`tools/report_viewer/make_ui_negatives.py`), plus one real `--budget 0` artifact under
`.contextforge-output/viewer-ui-negatives/results/`.

## 4. Evaluation harness (three baselines, 18 synthetic cases, asserted expectations)

Command (as actually run for the R7 regression):

```bash
.venv/Scripts/python.exe -m evaluation.run --cases evaluation/cases.json \
  --performance evaluation/performance_case.json \
  --output .contextforge-output/eval-r7-20260921
```

Result: **exit 0**, 18 cases, four artifacts — `metrics.json` (deterministic),
`assertions.json` (`passed: true`, `failure_count: 0`), `performance.json`, `perf_durations.json`.
The earlier `perf.csv` output is gone; timings are JSON now, and the old probe that merely *printed*
exit codes was replaced by real assertions: `synthetic_expected` (exit code, status, diagnostic codes,
rule states) is compared per case and a mismatch makes `evaluation.run` fail. Log:
`.contextforge-output/eval-r7.log`.

Cases c13–c18 were added by the remediation (empty changed list, disjoint constraints, Chinese +
BOM/CRLF, reference-style Markdown, same corpus at a non-binding budget, illegal config glob);
`c18` is the fatal case — exit 2, no bundle, so its `methods` block is `null` by design rather than
being reported as a size ratio.

Size effect of the pipeline vs `baseline_all` (bundle bytes / full bundle bytes) — the filter only
helps where an optional rule is genuinely droppable:

| case | exit | contextforge bytes / rules | baseline_all rules | size_ratio_vs_all | reduction_vs_all |
| --- | --- | --- | --- | --- | --- |
| c07_optional_task_mismatch | 0 | 209 / 1 | 2 | 0.608 | 0.392 |
| c08_optional_path_mismatch | 0 | 209 / 1 | 2 | 0.608 | 0.392 |
| c12_larger_multi | 0 | 750 / 4 | 5 | 0.811 | 0.189 |
| c17_large_budget_same_corpus | 0 | 750 / 4 | 5 | 0.811 | 0.189 |
| every other case | 0/1/2 | equal to `baseline_all` | — | 1.000 | 0.000 |

Note that `baseline_path` == `contextforge` bytes in all 18 cases except c07/c08 (344 vs 209), i.e.
the *task* filter — not path filtering — is what removes content here. `c12`/`c17` drop one optional
rule under both budgets, confirming the path baseline already covers the path-driven part.

`required_retention` and `irrelevant_body_ratio` are **null** for every case
(`human_labels_status = not_collected`, `human_labels_source = null`); the two baselines report
`not_applicable` because labels are defined only over the ContextForge bundle.
`evaluation/labels.schema.json` defines a future label shape but no double-annotated ground truth
exists, so those metrics are honestly not computed. Diagnostic precision/recall is likewise
`status: not_collected` with null TP/FP/FN.

## 5. Performance (measured end-to-end, not a passed/failed target)

The R5 remediation replaced the old in-process timing probe with **subprocess CLI** runs
(`python -m contextforge build`, `shell=False`) into a *fresh* output directory each time, so the
measured scope is process start + discovery + compile + paired atomic write + process exit:
5 warmup runs discarded, **30 measured runs**, `p50` = mean of sorted ranks 15 and 16, `p95` = sorted
rank 29. Determinism was checked over **all 35** runs (`runs_compared: 35`,
`determinism.identical: true`, one unique bundle sha256 and one unique report sha256). The last run's
report/bundle are re-asserted against the case's `synthetic_expected`, so the timing sample is also
an end-to-end correctness check; every measured CLI must return 0 or the harness aborts.

The timed workload (`evaluation/performance_case.json`, id `perf_50_instructions`) is a
deterministically generated scratch corpus: 1 root `AGENTS.md` + **50** `.github/instructions/*.md`
files with 4 rules each (~0.4 MiB UTF-8 total), `--task fix`, one changed file
(`src/mod07/app.py`), `--budget 262144` — big enough that the bundle fits, so the pipeline still has
to classify all 201 rules. It is materialized under a temporary directory, not in the repository.

Environment for this measurement (from `performance.json`): Windows-10-10.0.26200-SP0 / AMD64,
CPython 3.11.14, contextforge 0.1.0, markdown-it 4.2.0, PyYAML 6.0.3, Git Bash, normal developer
session (no isolated CPU/RAM reservation, other processes running).

Three measured runs of the same 30-run protocol on this machine, each in its own output directory
(none of them deleted or re-picked to improve the numbers):

| metric (ms) | `eval-r5b-20260921` | `eval-r7-20260921` | `eval-r7b-20260921` |
| --- | --- | --- | --- |
| min | 569.342 | 540.844 | 792.681 |
| p50 | 716.510 | **742.638** | **1537.140** |
| p95 | 924.615 | **1025.507** | **1917.953** |
| max | 977.512 | 1898.137 | 2267.738 |
| mean | 744.314 | 780.090 | 1494.008 |
| stdev | 100.886 | 253.544 | 308.738 |

`r7b` is the run taken after the §8 acceptance follow-up, i.e. on the tree that contains
`tests/test_remediation_r7_matrix.py` and the hardened `cli._positive_int`. Its `metrics.json` and
`assertions.json` are **byte-identical** to `eval-r7-20260921` (verified by direct file comparison),
and all three runs report the *same* single bundle sha256
(`d3ad7e5b…d0fa8`) and the same single report sha256 (`f618d164…2146`) over their 35 CLI processes,
so the input-validation change alters no output. What differs between `r7` and `r7b` is only wall
clock: p50 and mean roughly doubled, stdev grew, and the whole distribution shifted up by
~750 ms while the host had other work running in the same developer session.

Consequences stated plainly: the ~2× spread between two runs of the identical workload means
**no timing on this host can be treated as a characteristic of the tool**, and any claim that a
build completes "within 1 second" is **not** supported by the newest sample (p50 1537.140 ms, and
even the fastest of the 30 measured runs was 792.681 ms). The two earlier runs happened to have a
median under 1 s; that was host luck, not a property worth publishing as an expectation.

No fixed numeric performance goal was confirmed by the Week 3 plan, so these are observations, **not**
a met or missed target. `.venv/Scripts/python.exe -m evaluation.run --performance
evaluation/performance_case.json --output <fresh dir>` recomputes them.

Honest caveat about the artifact itself: `performance.json` records the absolute temp path of the last
run's `bundle.md`. That is a developer evaluation log, **not** a product output; the H11 no-absolute-
path rule applies to `bundle.md`/`report.json`, which remain clean (covered in `tests/test_report.py`).

## 6. Reproducibility / determinism

- 30 in-process compilations byte-identical; three separate out-dirs identical; `PYTHONHASHSEED` 0
  vs 12345 (subprocess) produce identical bundle+report bytes — all assert-passing in
  `tests/test_reproducibility.py`.
- Additionally the 35 real CLI processes of the R5/R7 performance run produced exactly one distinct
  bundle sha256 and one distinct report sha256 (`performance.json → determinism`).
- Artifacts contain no timestamps, absolute paths, hostnames or random ids (covered in T4 tests).
- After the §8 acceptance follow-up (which touched product code: `cli._positive_int`), the 10 viewer
  demo scenarios were replayed into a new root, `.contextforge-output/viewer-demo-r7b/run-01`, and
  compared file-by-file against the R6 final set `.contextforge-output/viewer-demo-r6b`:
  **17/17 `results/` files, 14/14 generated `repos/` files and 1/1 `inputs/` file are byte-identical**
  (sha256 per file), and the replay's own generator report records `assertion_failures: 0` across all
  71 recorded per-scenario checks. So the hardened argument parsing changed no observable output.
- Re-running the 10 viewer demo scenarios into a second output root gave byte-identical results: the
  7 positive bundles present in both `.contextforge-output/viewer-demo-r6a` and
  `.contextforge-output/viewer-demo-r6b` have equal sha256 (checked manually after the R6 run; r6a is
  the earlier 7-scenario set, r6b the final 8-bundle set). Independently,
  `tests/test_demo_artifacts.py::test_replaying_a_recorded_command_reproduces_the_same_bundle`
  replays every recorded CLI command into a fresh temp dir and asserts the bundle and report sha256
  equal the values recorded in `runs.json`.

## 7. Hard-constraint audit (H01-H14)

| id | status | evidence |
| --- | --- | --- |
| H01 local CLI only | met | no web/db/chat code |
| H02 no LLM/network | met | `pip check` deps are parsing/test only; remote links -> info, no requests |
| H03 never executes analyzed code | met | test_security: fenced code and import side-effects not run |
| H04 both input formats | met | AGENTS.md + `*.instructions.md` in readers/tests |
| H05 required default | met | selector tests; only `optional=true` droppable |
| H06 unknown scope protected | met | scope/selector/checks tests |
| H07 parent+child both kept | met | c03 nested, scope tests |
| H08 budget counts full wrapper | met | selector measures via render_bundle |
| H09 overflow keeps full + exit 1 | met | demo 3, c09 |
| H10 only structured conflicts | met | checks tests, CONSTRAINT_SCOPE_UNKNOWN for undecided |
| H11 no nondeterministic fields | met | determinism tests |
| H12 no half products | met | output/cli tests (out-dir exists -> exit 2, old kept) |
| H13 bytes != tokens/cost | stated | docs only claim bytes; no cost claims |
| H14 status honesty | this report |分工/批准 remain 待确认 |

The R6 result viewer keeps H01/H02/H13 intact: `tools/report_viewer/` is developer tooling (one
static HTML file + Python helper scripts), is not imported by `src/contextforge`, adds no
dependency to `pyproject.toml`, makes no network request (`tests/test_demo_artifacts.py::test_viewer_page_is_offline_and_never_injects_html`
asserts the absence of `fetch`/`XMLHttpRequest`/`import`/CDN references and of any HTML injection
path), and is not a product entry point — the CLI remains the only one.

## 8. Acceptance matrix A01–A46 (mapped to the tests that actually exist)

Source of the rows: `docs/engineering/CONTEXTFORGE_MVP_SPEC.md` §17 (46 sequential ids, no gaps).
Verdicts were derived by auditing the collected test node ids against each row's *observable*; a
row is **已验证** only when some test asserts the whole observable, **部分验证** when it asserts part
of it, **未验证** when nothing asserts it. The first audit left seven rows short; `tests/test_remediation_r7_matrix.py`
was then written to close exactly those seven and the rows were re-audited against it. File
shorthands: `readers`=`tests/test_readers.py`,
`r1/r2/r34`=`tests/test_remediation_r1|r2|r3_r4.py`, `r7m`=`tests/test_remediation_r7_matrix.py`,
`eval`=`tests/test_evaluation.py`,
`demo`=`tests/test_demo_artifacts.py`; `::name` = that test function.

| id | observable (short) | verdict | evidence / gap |
| --- | --- | --- | --- |
| A01 | root + nested AGENTS both kept, lines right | 已验证 | readers::test_agents_nested_and_root_both_kept; scope::test_nested_and_root_coexist_and_unrelated_is_out_of_scope |
| A02 | instructions file direct + in subdir, frontmatter offset | 已验证 | readers::test_instructions_in_subdirectory_are_read, ::test_frontmatter_line_numbers_are_original |
| A03 | unrelated dir → out_of_scope **with source and reason** | 已验证 | scope::test_nested_and_root_coexist_and_unrelated_is_out_of_scope (state) + r7m::test_a03_out_of_scope_rule_reports_source_path_and_reason (real CLI run: report entry carries `source.path`, non-empty `reason_codes`, `included=false`, `body_bytes>0`) |
| A04 | preface/ATX/Setext/multi-level slicing reassembles | 已验证 | readers::test_heading_stack_slices_and_reassemble, ::test_setext_and_preface_blocks; r34::test_blocks_reassemble_exact_original_text (7 parametrizations incl. U+2028/U+0085, no trailing NL) |
| A05 | pseudo-heading in fence/list/blockquote | 已验证 | readers::test_pseudo_heading_in_fence_not_split; r34::test_blocks_reassemble_exact_original_text[list/quote/code variant] |
| A06 | Chinese paths/text, LF/CRLF/BOM, bytes≠chars | 已验证 | paths::test_chinese_path_and_sort_dedupe; readers::test_bom_crlf_chinese_and_bytes; r34::test_raw_sha256_is_digest_of_original_bytes; eval case c15_chinese_bom_crlf |
| A07 | no-heading→1 block, blank→0 blocks, no input→warning+exit 1 | 已验证 | readers::test_blank_file_recorded_no_rule, ::test_no_instruction_files_warns + r7m::test_a07_instruction_file_without_headings_yields_exactly_one_block, r7m::test_a07_repo_without_instruction_files_exits_one_and_still_publishes (CLI end-to-end: exit 1, status needs_review, `NO_INSTRUCTION_FILES` warning, `rules_total` 0, `bundle_bytes == len(bundle.md)`) |
| A08 | reference-style definitions across sections | 已验证 | r34::test_reference_style_file_degrades_whole_and_reports_missing, ::test_instruction_file_with_reference_style_degrades_once, ::test_pseudo_reference_definition_in_code_block_is_not_a_definition |
| A09 | frontmatter missing/invalid/unknown field → needs_review, text kept | 已验证 | r2::test_uncertain_frontmatter_keeps_everything[missing frontmatter/invalid yaml/unclosed frontmatter/extra field/null|numeric|boolean applyTo/nested collection] |
| A10 | duplicate key, tag, alias, merge → no execution, degrade | 已验证 | r2::test_uncertain_frontmatter_keeps_everything[duplicate key/anchor/alias/merge key/custom tag], ::test_second_yaml_document_is_rejected, ::test_applyto_still_string_only_and_null_is_not_a_pattern |
| A11 | `**/*.py`, `src/**/*.py` zero/multi-level | 已验证 | scope::test_glob_subset (8 positive/negative parametrizations) |
| A12 | unsupported glob / mixed valid+unknown → unknown | 已验证 | scope::test_glob_subset[{a,b}/[bc]/!x.py], ::test_unsupported_apply_to_is_unknown; r2::test_extglob_and_brace_patterns_are_unknown (4 params), ::test_mixed_valid_and_unknown_applyto_is_unknown, ::test_unknown_applyto_keeps_rule_conservatively |
| A13 | `[]` changed list, global+optional path filter | 已验证 | cli::test_changed_files_json_is_accepted; scope::test_empty_changed_files_keeps_global_and_protects_path_dependent, ::test_global_optional_with_paths_empty_changed_is_needs_review; r2::test_empty_changed_files_diagnosed_even_with_only_global_rules, ::test_reference_style_and_empty_changed_also_diagnose |
| A14 | duplicate/mixed-separator/deleted paths | 已验证 | paths::test_backslash_and_dotdot_prefix_and_collapse, ::test_chinese_path_and_sort_dedupe, ::test_directory_segment_boundary; eval c09/c13 use non-existent changed files and still complete |
| A15 | optional not explicitly marked → never dropped | 已验证 | scope::test_required_never_dropped_by_task; selector::test_required_content_kept_one_byte_over, ::test_zero_budget_still_reports_required_overflow |
| A16 | unknown + optional + task-irrelevant → needs_review, included | 已验证 | scope::test_unknown_beats_optional_task_relevance; selector::test_every_rule_has_exactly_one_state_and_bundle_matches (included=true invariant) |
| A17 | duplicate heading targeted by config → exit 2 | 已验证 | config::test_bind_ambiguous_duplicate_heading_is_error |
| A18 | illegal config type/unknown key/version/no match → exit 2 | 已验证 | config::test_unknown_top_level_field_error, ::test_unsupported_schema_version, ::test_bool_not_accepted_as_priority, ::test_invalid_task_enum, ::test_bind_no_match_is_error, ::test_explicit_config_missing_is_error |
| A19 | filter without `optional=true` → exit 2 | 已验证 | config::test_filter_without_explicit_optional_is_error; r2::test_same_illegal_pattern_in_config_paths_is_fatal, ::test_supported_config_paths_still_accepted |
| A20 | normal relative ref and legal `../` inside repo | 已验证 | checks::test_existing_relative_link_not_reported_missing; r1::test_legitimate_parent_reference_inside_repo_still_allowed |
| A21 | missing=warning, remote/anchor=info, no network | 已验证 | checks::test_missing_link_is_warning_with_source, ::test_remote_and_anchor_are_info_only |
| A22 | pseudo-link in code ignored, image checked | 已验证 | checks::test_code_pseudo_link_ignored_but_image_checked |
| A23 | same key, different value, shared paths → both kept | 已验证 | checks::test_structured_conflict_both_required_and_protected; r34::test_two_conflicting_keys_produce_two_diagnostics, ::test_one_key_over_many_common_paths_is_one_conflict |
| A24 | same value / different key / disjoint → no definite conflict | 已验证 | r7m::test_a24_each_non_conflict_variant_is_silent[same value/different keys/disjoint files] with the positive control r7m::test_a24_two_unfiltered_globals_with_the_same_key_conflict (so the negatives cannot pass because conflicts are off) |
| A25 | constraint scope unknown → undecided, not conflict | 已验证 | checks::test_unknown_scope_constraint_is_undecided_not_conflict |
| A26 | out_of_scope / irrelevant-optional bad links don't block; report scope | 已验证 | r7m::test_a26_bad_links_outside_the_check_scope_never_block_the_task (exit 0, status ok, no `REFERENCE_MISSING`, out_of_scope + excluded_optional blocks each carry the bad link), ::test_a26_report_declares_which_rules_were_checked (`checks_scope == eligible_rules_before_budget`), ::test_a26_checks_scope_is_the_pre_budget_eligible_set (checked even at budget 0; nothing checked when the only rule is out of scope) |
| A27 | required budget exact / −1 / +1 | 已验证 | selector::test_required_exact_fit_within_budget, ::test_required_content_kept_one_byte_over; cli::test_normal_build_exit_zero |
| A28 | wrapper overhead makes it exceed (not body length) | 已验证 | selector::test_required_content_kept_one_byte_over (measured with `render_bundle`) |
| A29 | big high-priority optional skipped, smaller later one kept | 已验证 | selector::test_greedy_picks_small_after_large_does_not_fit |
| A30 | required already over → no optional added, reason explicit | 已验证 | selector::test_optional_skipped_when_required_overflow |
| A31 | same priority → path order, stable ids | 已验证 | selector::test_optional_ordering_by_priority_then_path; readers::test_rule_ids_are_stable_and_text_derived |
| A32 | budget 0 / negative / decimal / unknown unit | 已验证 | r7m::test_a32_negative_decimal_and_non_integer_budgets_exit_two[-1/1.5/abc/1_0], ::test_a32_zero_budget_is_legal_and_reports_overflow, ::test_a32_unknown_budget_units_exit_two[tokens/BYTES/kb]; selector::test_zero_budget_still_reports_required_overflow. Writing the `1_0` case exposed a real leniency bug (`int()` accepted it as 10); `cli._positive_int` now requires a plain digit string. |
| A33 |原文含多重/未闭合围栏 | 已验证 | report::test_raw_fence_cannot_close_outer_excerpt; r34::test_wrapper_ids_ignore_nested_fences, ::test_body_containing_rule_wrapper_sample_compiles |
| A34 | two artifacts cross-check | 已验证 | cli::test_report_included_ids_match_bundle; report::test_render_report_cross_check_counts; selector::test_every_rule_has_exactly_one_state_and_bundle_matches; demo::test_positive_artifacts_satisfy_the_viewer_contract |
| A35 | same snapshot 30×, different out-dirs | 已验证 | repro::test_30_runs_are_byte_identical, ::test_different_output_dirs_give_same_bytes (+ 35-run subprocess check in performance.json) |
| A36 | different PYTHONHASHSEED | 已验证 | repro::test_pythonhashseed_does_not_change_output |
| A37 | input path escape, links, junction → exit 2 | 已验证 | paths::test_rejected_paths[…]/[../escape]/[src/../secret]/[/abs/path]/[C:\\…]/[UNC]/[NUL]/[newline]; r1::test_junction_inside_repo_is_refused, ::test_is_link_entry_detects_junction, ::test_discovery_refuses_junction_without_privileges; r1::test_symlinked_instruction_file_refused (Windows junction equivalent); security::test_symlinked_input_is_refused **skipped** on Windows |
| A38 | UTF-8 / permission / resource-limit failure → exit 2 | 已验证 | security::test_non_utf8_input_is_fatal; r1::test_scan_permission_error_is_fatal_not_empty_repo, ::test_file_size_limit_is_enforced, ::test_total_bytes_and_file_count_limits_are_enforced, ::test_bounded_read_does_not_load_whole_oversized_file; demo::test_negative_scenarios_wrote_no_result_files |
| A39 | never executes or installs analyzed content | 已验证 | security::test_analyzer_does_not_execute_instruction_code, ::test_analyzer_does_not_install_or_import_analyzed_package |
| A40 | local ref pointing at a link/escape → warning, no access | 已验证 | r1::test_reference_with_encoded_backslash_traversal_not_accessed; checks (out-of-repo/absolute target warning) |
| A41 | second-file write failure publishes nothing | 已验证 | report::test_second_file_write_failure_publishes_nothing |
| A42 | existing out-dir / input conflict / linked parent → exit 2, no overwrite | 已验证 | cli::test_existing_out_dir_is_not_overwritten; report::test_existing_output_is_never_overwritten; r1::test_output_inside_repo_must_be_under_root_output_dir, ::test_output_scan_link_refused, ::test_failure_after_old_output_keeps_old_files |
| A43 | missing arg / help / version / unknown arg | 已验证 | cli::test_help_and_version_do_not_scan_repo, ::test_changed_and_changed_files_are_exclusive, ::test_invalid_task_choice_exits_two + r7m::test_a43_unknown_flag_exits_two_without_touching_the_repository (non-existent `--repo` still exits 2 before any scan), ::test_a43_missing_required_arguments_exit_two[4 params], ::test_a43_unknown_subcommand_exits_two, ::test_a43_help_and_version_write_no_output_directory, ::test_contextforge_error_is_not_swallowed_by_the_cli_contract |
| A44 | three baselines, same wrapper and meter | 已验证 | eval::test_all_baseline_includes_every_rule, ::test_path_baseline_ignores_optional_task_filter, ::test_unknown_baseline_method_rejected, ::test_reduction_vs_all_is_recorded, ::test_shipped_cases_are_all_actually_asserted_and_pass + r7m::test_a44_three_methods_share_the_wrapper_and_baselines_are_never_truncated (prelude + per-rule wrapper additive and shared by all three, every baseline rule body verbatim, `all >= path >= contextforge`) and ::test_a44_metrics_row_bytes_match_the_same_render_call (metrics reproducible from `render_bundle`, byte- not body-count based) |
| A45 | zero denominators, no human labels → null + reason | 已验证 | eval::test_missing_human_labels_are_not_fabricated, ::test_zero_denominator_is_none_not_error, ::test_irrelevant_ratio_of_empty_bundle_is_none, ::test_diagnostic_match_counts_tp_fp_fn |
| A46 | 5 warmup + 30 measured, real environment, p50/p95 | 已验证 | eval::test_performance_harness_runs_35_cli_processes_into_fresh_dirs, ::test_p50_is_mean_of_ranks_15_and_16_and_p95_is_rank_29, ::test_performance_harness_fails_loudly_when_the_cli_errors; artifacts `.contextforge-output/eval-r7-20260921/performance.json` (p50 742.638 ms, p95 1025.507 ms) and `.contextforge-output/eval-r7b-20260921/performance.json` (p50 1537.140 ms, p95 1917.953 ms, determinism.identical true over 35 runs in both). The two runs of the identical workload disagree by ~2×, so the row proves the *measurement protocol* runs and reports honestly, not that any latency target holds — see §5 |

Tally after the follow-up: **46 已验证, 0 部分验证, 0 未验证** (the earlier audit of the same tree
said 39 / 6 / 1 before `tests/test_remediation_r7_matrix.py` added 28 tests). Two caveats on that
number: every verdict was earned on **Windows 10 + CPython 3.11.14** only (§10), and A37's POSIX
symlink sub-case is still a skipped test, not a pass — its Windows junction equivalent is what the
row rests on.

## 9. Result viewer (development aid, not the product)

`tools/report_viewer/index.html` is a single native HTML file with no backend, no Python call, no
network and no dependency addition. The imported text is rendered with `textContent` only; the page
refuses non-UTF-8 bytes and imports over 32 MiB. Real browser acceptance ran F01–F10 in **two
browsers** driven over the DevTools protocol, with screenshots and machine-readable evidence:

| browser | version | result |
| --- | --- | --- |
| Chrome (headless) | 153.0.8010.50 (V8 15.3.76.12), DevTools 1.3 | 13 checks passed / 0 failed, `docs/screenshots/viewer/evidence.json`, 16 PNGs `F01…F10*.png` |
| Edge (headless) | 153.0.4234.48 (V8 15.3.12.7), DevTools 1.3 | 13 checks passed / 0 failed, `docs/screenshots/viewer/edge-evidence.json`, 16 PNGs `edge-F01…F10*.png` |

Open steps, scenario table and the explicit 未验证 list (Firefox/Safari, headed browser, native file
dialog, drag-and-drop, screen readers, mobile touch, >32 MiB, non-UTF-8 bundle):
`tools/report_viewer/README.md` and `docs/FRONTEND_TEST_REPORT.md`. The demo artifacts the page was
tested against live in `.contextforge-output/viewer-demo-r6b/results/*` and were produced by real
`python -m contextforge build` invocations (`runs.json` records each command and its exit code).
The post-follow-up replay in `.contextforge-output/viewer-demo-r7b/run-01/results/*` is byte-identical
to those files (§6), so the browser evidence still applies to the current tree.

## 10. Known gaps / not done in v0.1

Acceptance gaps (see §8): **none open** — the seven rows the first audit scored short (A03, A07,
A24, A26, A32, A43, A44) are now each asserted end to end by
`tests/test_remediation_r7_matrix.py`, which also surfaced one real input-validation defect
(`--budget 1_0` parsed as 10). Nothing else in the 46-row matrix is claimed beyond what a passing
test asserts.

- Symlink-rejection is **not** verified on a real symlink here (`test_symlinked_input_is_refused`
  skips on Windows); needs a POSIX host. The Windows **junction** equivalents do run and pass, so the
  "outside content is not read" behaviour is covered by a different reparse-point mechanism.
- Only **Python 3.11.14** and **Windows 10 (10.0.26200)** were exercised; other platforms/versions
  unverified. The offline wheel was installed and smoke-tested into a *separate* venv on this same
  machine only (`.contextforge-output/wheel-r7/contextforge-0.1.0-py3-none-any.whl`), and the two
  runtime dependencies were copied from `.venv` because no package index was reachable during that
  check — so that run proves the packaging metadata + entry point, not a clean-room dependency install.
- Viewer acceptance used **headless** Chrome and Edge over the DevTools protocol with synthetic
  `DOM.setFileInputFiles` input, not a human clicking a native dialog. Firefox/Safari, drag-and-drop,
  screen readers, touch, headed windows, >32 MiB imports and non-UTF-8 bundles are **未验证**
  (`docs/FRONTEND_TEST_REPORT.md` §5).
- **No** human double-annotation, holdout, or real coding-assistant integration — retention,
  irrelevant-ratio and diagnostic precision/recall stay null by design; `--labels` is wired but no
  label file ships.
- **Latency is not established.** §5's two post-remediation runs of the identical workload differ by
  ~2× (p50 742.638 ms vs 1537.140 ms) on one machine, so no per-build timing expectation — including
  the plan's 待确认 "≤1 s" wording — is verified. Byte-level determinism, by contrast, held in every
  run and is the property the evidence supports.
- **No** CI wired; **no** push/PR/merge performed (local commits on `feature/contextforge-v0.1` only,
  and the R1–R7 work is **still uncommitted** in the working tree at the time of writing).
- The old audit probes under `.contextforge-output/audit-20260921/` are kept as history; the
  behaviours they recorded are now covered by the assertion tests listed in §8 rather than by exit
  code 0 of a probe script.
- Deferred: token meters, semantic dedup, natural-language conflict resolution, host loaders.

## 11. Git state and plan bookkeeping (measured at the end of this work)

`git log --oneline -1` is still `7e8bd92 T8: offline baselines, 12 synthetic cases, metrics and
validation report` on branch `feature/contextforge-v0.1`. Nothing was committed, pushed, PR'd or
merged. `git status --short` reports **23 modified** tracked paths (the R1–R7 product and evaluation
modules, `cli.py`, `scope.py`, `readers.py`, `service.py`, the two updated docs, `.gitignore`,
`README_FIRST.md`) and **12 untracked** paths (the four `tests/test_remediation_*.py` files,
`tests/test_demo_artifacts.py`, `evaluation/performance_case.json`, `docs/FRONTEND_TEST_REPORT.md`,
`docs/engineering/CONTEXTFORGE_VIEWER_TEST_PLAN.md`, `docs/screenshots/`, `docs/superpowers/`,
`tools/`). `.contextforge-output/` is gitignored, which is why every demo,
evaluation and wheel artifact listed above is local-only and appears nowhere in this list.
`git diff --check` reports no whitespace errors — only the repo-wide
`LF will be replaced by CRLF` notices from Git's line-ending config, which predate this work.

Per-stage test subsets from the remediation plan were re-run on the current tree, as the plan's own
commands: R1 group 36 passed + 1 skipped, R2 group 51 passed, R3 group 30 passed, R4 group 19 passed,
R5 group 29 passed; `python -m pip check` → "No broken requirements found."

`docs/superpowers/plans/2026-09-21-contextforge-remediation.md` had 49 unchecked boxes left over from
when it was written as a forward-looking plan. Each was re-checked against evidence that exists now
(a named passing test or an artifact on disk) before ticking, and the three items that carry
limitations (real-symlink skip, the unconfirmed "≤1 s" wording, the offline-wheel check) are annotated
as such in that file's status paragraph rather than being ticked silently. The plan text itself,
including its 完成条件 sections and key assertions, was not rewritten.
