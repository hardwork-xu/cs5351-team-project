# Provenance and ownership

This folder is an AI-assisted implementation prepared for Xu Yixian at the group leader's request. It is **not six members' independent work**, a human approval, or a record of three weeks of activity.

## Starting point

The existing team prototype was read from [`week4_初版方案/`](../../week4_初版方案/) at commit [`470a1085`](https://github.com/hardwork-xu/cs5351-team-project/tree/470a108548e76a38b8802383781712af4f3a3e26/week4_%E5%88%9D%E7%89%88%E6%96%B9%E6%A1%88). Original source, tests, evaluation cases, and viewer are credited to that existing team contribution. No author identity beyond the repository evidence is inferred.

The original upload's README explicitly excluded some generated material and AGENTS example inputs. Its old validation reports were not imported as proof of this implementation. The fresh baseline run produced **208 passed, 7 failed, 1 skipped**: all seven failures were due to the missing demo `AGENTS.md` referenced by the existing TOML policy. The skip was Windows-specific.

[`evidence/provenance.json`](../evidence/provenance.json) records every initial copied file, original path and original Git blob ID. New synthetic demo inputs, new regression tests, documentation and tooling are identified by the change list below; they must not be credited as original member activities. No new open-source license is asserted for other members' code. Existing dependency licenses remain their own.

## Changes in this delivery

1. Restore a complete runnable synthetic demo and package version 0.2.0.
2. Replace recursive/backtracking path matching with iterative matching; retain normalized policy paths.
3. Reject nonregular inputs before reading, bound changed-file JSON, and handle deep unsupported input conservatively.
4. Preserve the existing priority-greedy selection policy while replacing repeated whole-bundle rendering with exact additive block-byte accounting. Independent tests and a frozen reference benchmark compare selections.
5. Keep source-scope `matched_files` and additionally report policy-narrowed `effective_files`.
6. Bind report and bundle by SHA-256; add a read-only verifier and same-length mismatch rejection in the offline viewer. This is not a digital signature.
7. Repair evaluation fixture path safety and staging-directory ownership; align the performance corpus with the declared 100-file / 1 MiB contract.
8. Add fresh automated checks, build/clean-install checks, English documentation and a technical report draft. Improve handling of protocol-relative references and report consistency.

## Evidence boundaries

Current-run evidence is in [`VALIDATION.md`](VALIDATION.md). `evidence/source-manifest.json` fingerprints executable/test inputs at validation time. Machine-generated timestamps describe this actual run; they are not fabricated historical commits or meetings. The personal implementation burndown is not a whole-team sprint chart.

All published file additions are confined to `XuYixian/`. The original prototype, member notes, archived topics, shared weekly records and root-level configuration are not changed by this delivery. GitHub Actions is supplied only as an inactive template because activating it would require a file outside the authorized folder.

## Follow-up changes (2026-10-06, branch `feature/cloudwallker-contextforge-followup`)

A solo engineering follow-up by Zheng Shitao (GitHub `cloudwallker`),
implemented with AI assistance (GLM 5.3 Flash) under his responsibility,
starting from the PR #7 head of this folder. Everything above is unchanged;
this delivery adds:

1. One Windows test-infrastructure fix: `tests/test_remediation_r1.py`
   captures `mklink` output as bytes so localized console text cannot crash
   the subprocess reader thread. No product source changed.
2. `.github/workflows/contextforge.yml` at the repository root (outside this
   folder, per the follow-up plan): cross-platform compatibility CI adapted
   from the retained template in `ci/`. Configured and statically checked;
   not yet executed on GitHub.
3. `evaluation/real_cases/` — 12 frozen cases from three pinned public
   repositories with full source attribution, screening records and
   provenance hashes — plus the one-off builder `tools/build_real_cases.py`.
   Case content is verbatim from the pinned commits; tasks derive from real
   commits and are not claimed as observed user workloads.
4. Documentation updates (this file, `VALIDATION.md`, `TECHNICAL_REPORT.md`,
   `DEMO.md`, `COURSE_PROGRESS.md`, `README.md`, and pointer updates in the
   repository root `README.md`, `src/README.md`, `tests/README.md` and the
   Week 4 weekly record). Historical text is preserved; status is appended,
   not rewritten.

Attribution rule unchanged: member materials, the original prototype and its
history remain those of their authors. The follow-up items above are Zheng
Shitao's AI-assisted work, not contributions of the other five members.

## AI-assistance disclosure

Codex inspected the supplied course PDF and existing implementation, drafted changes and tests, ran the software, and performed automated/code-review checks. Subagent review is still AI review, not teammate review. The team should challenge the design, inspect the changes, rerun representative tests, and record its own decisions before relying on this work in an assessed submission.

## Week 6 review and remediation — 郑世韬 week6 (2026-10-07)

Zheng Shitao (`cloudwallker`) used Codex to review and repair the follow-up:
byte-exact builder input/hash handling with frozen-manifest checks, complete
excluded-source assertions, eight regression checks, upstream license/NOTICE
copies, real-case execution in CI, and corrected current progress documentation.
The original GLM implementation and these repairs are published as one clean
personal follow-up commit after preserving the five unpublished commits locally
and removing their historical local path. Existing remote history and all
other members' attribution remain intact. This AI review is not a teammate approval.
