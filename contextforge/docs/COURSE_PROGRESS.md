# Course requirements and honest progress

**Final integration (2026-11-13):** report manuscript, HTML presentation, recorded CLI demonstration, human-response collection, deterministic submission packaging and fresh verification are collected in [the submission index](../../docs/final/SUBMISSION_ZH.md). Refer to [FINAL_VALIDATION](FINAL_VALIDATION.md) for this run. The user deferred participant-owned material; [TEAM_INPUTS](../../docs/final/TEAM_INPUTS.md) lists it explicitly. Older tables below describe dated milestones, not the current remaining-work list.

This folder delivers software and reproducible technical evidence. It does **not** claim that a single AI-assisted implementation run completes the team's assessed semester process.

**Current handoff (2026-10-23, Asia/Shanghai):** [PR #7](https://github.com/hardwork-xu/cs5351-team-project/pull/7) is merged, including the member's real cases and active CI. The next step is the [three-case human-review pilot](../evaluation/human_review/README.md): prepared blank materials, not completed human evaluation. Earlier dated sections below remain historical records; do not repeat completed real-case/CI setup simply because an older section lists it as pending. Teammate judgments, actual meetings, team burndown and final-report contributions still require real participation.

The requirements were checked against the supplied **CS5351 Software Engineering — Week 1 Project** PDF (30 pages), especially pages 4–6, 16–19 and 27. Source SHA-256: `ef686c8876e516bc8c45ba5c04f2dd357ef7a74859da2033aa521bc472bc7e66`. The PDF itself is not republished here.

## What is provided

| Requirement | Evidence here | What still needs people |
| --- | --- | --- |
| Developer-facing tool with an original/improved idea | Task-aware conservative selection; improvements documented in [provenance](PROVENANCE.md) and the [technical report](TECHNICAL_REPORT.md). | Confirm the claimed contribution with the professor; do not claim an entirely novel research method. |
| Architecture and at least two NFRs for a six-person team | [Architecture](ARCHITECTURE.md), explicit latency and reproducibility targets, measured results in [validation](VALIDATION.md). | Team review of decisions and trade-offs. |
| Code, tests, evaluation and maintainability | Python package, regression tests, independent selector oracle, synthetic baselines, performance protocol, clean-wheel smoke test. | Human code review; real repository cases and cross-platform runs. |
| GitHub and reviewable changes | All new files confined to `contextforge/`; publication through a reviewable PR unless the owner explicitly authorizes a different route. | Approve/merge according to the team's agreed workflow; AI review is not human approval. |
| Weekly standing meeting and saved code/tests/activity | Existing [weekly records](../../docs/weekly/) are preserved. Actual current-run logs are saved here. | Continue real meetings; record attendance, decisions, tasks, blockers and evidence links. |
| Burndown chart | A [personal implementation burndown](../evidence/burndown.svg) uses actual observed acceptance-item snapshots in [progress.json](../evidence/progress.json). | Maintain a separate whole-team sprint/project chart from genuine estimates and completed work. |
| At least three sprints | The course schedule is recorded below as a requirement. | Conduct and document three real iterations; this delivery is not three simulated sprints. |
| Final report and presentation | English [technical draft](TECHNICAL_REPORT.md), [demo guide](DEMO.md), measured evidence. | Approximately 10,000-word IEEE TSE-format final report with team details, relative contributions, individual reflections and biographies; seven-minute presentation and Q&A. |

## Three-sprint requirement, not a fabricated history

The PDF names Sprint 1 (Weeks 2–5), Sprint 2 (Weeks 6–9), and Sprint 3 (Weeks 10–13). The team should align these to its actual teaching calendar. The implementation's execution date is not a claim about the current teaching week.

- **Sprint 1:** confirm user stories, scope, architecture/NFRs, baseline behavior and prototype.
- **Sprint 2:** improve quality, review code, test real repositories, log/resolve technical debt.
- **Sprint 3:** automate regression and maintenance checks, freeze and run the agreed evaluation, finalize report and demonstration.

These are suggested allocations of the required work, not records that the group has already done them. Do not backdate this folder, invent six people's commits, or turn AI-generated notes into meeting evidence. The supplied activity estimate of 30–40 hours per student is a planning expectation, not an automatically earned contribution.

## Next real group meeting — a short agenda

1. Run the README example together and let one teammate explain the output.
2. Review one required-retention test, one rejected-input test and one negative performance/limitation statement.
3. Decide whether the tool's conservative behavior and byte-budget definition meet the agreed project scope.
4. Assign the remaining real-repository evaluation, cross-platform testing, human review and final-report sections. Owners remain unassigned here until people agree.
5. Save the actual date, attendance, decisions, owners, deadlines and real Issue/PR/test links in the existing weekly record.

中文提示：把真实组会文字记录发给 Codex 即可再整理；不要补写没有发生过的对话、工时或成员工作。这个文件夹的测试日志能作为技术证据，不能代替同学的实际贡献。

## Risks, technical debt and stop rules

| Risk / trigger | Likelihood / impact | Mitigation and stop rule | Owner / decision |
| --- | --- | --- | --- |
| A required instruction disappears in an edge case | Medium / high | Protected retention tests and independent oracle. Stop release on a reproducible omission. | Team reviewer to confirm; 0.2 design preserves uncertainty. |
| p95 exceeds 1 second on the fixed corpus | Medium / medium | Publish failure without changing the corpus/threshold after seeing results; profile before optimizing. | Implementer; current outcome in validation. |
| Synthetic savings are mistaken for better AI coding | High / high | No human quality metric without genuine labels; no model outcome claim without controlled tasks. | Team report author to confirm. |
| Concurrent filesystem mutation breaks safety assumptions | Low in normal use / high | Use a stable snapshot and private fresh output directory. Do not run against hostile live mutation. | Operator; documented unsupported case. |
| Platform-specific behavior differs | Medium / medium | Windows junction test is skipped on macOS; run the inactive CI template only after authorized activation. | Cross-platform tester to be assigned. |
| Inherited code is presented as one person's original work | Medium / high | Preserve source commit/blob provenance and AI disclosure. Stop submission if attribution is inaccurate. | All members before submission. |

Resolved debt in this delivery includes missing demo inputs, exponential glob traversal, repeated bundle rendering, unsafe evaluation staging/path handling, and unbound report/bundle pairs. Remaining debt includes broad format compatibility, independent real-world relevance labels, concurrent-mutation guarantees, cross-platform verification and human validation.

## Follow-up status (2026-10-06) — appended, historical text above unchanged

72610903's solo engineering follow-up (AI-assisted) completed these
items from the table above:

- **Code, tests, evaluation:** current **Windows 11** acceptance run passed
  14/14 checks (346 passed, 6 skipped with reasons; p95 722.018 ms;
  deterministic 35-run outputs). Details and environment:
  [validation](VALIDATION.md).
- **Real repository cases:** done as designed evaluation inputs — 12 frozen
  cases from three pinned public repositories with full provenance
  ([real_cases](../evaluation/real_cases/SOURCES.md)). This is not yet the
  "test real repositories" a human reviewer might demand as an observed
  user study, and no human relevance labels were collected.
- **Cross-platform:** a CI workflow now exists at the repository root
  (ubuntu/windows/macos compatibility jobs). It is configured and
  statically checked but has **not** executed on GitHub — a real,
  authorized push is still required before any CI run can be cited.
- **Three demonstrations** (normal pair, intact overflow, mismatched copy)
  were re-run on 2026-10-06 with recorded exit codes ([demo](DEMO.md)).
- **Personal task tracking:** maintained in `docs/solo-progress.md`
  (repository root `docs/`), including per-stage commands, exit codes and
  limitations. It is one member's work log, not a team burndown.

Still requiring real people (unchanged in nature): teammate code review and
PR approval, the next real group meetings with attendance, the whole-team
burndown from genuine estimates, three real sprints, two-person independent
labeling if relevance metrics are to be non-null, and the final
10,000-word report with reflections and team biographies.

## Seven-minute presentation outline

Problem and example (1 minute); conservative task-aware approach and architecture (1.5); live normal/overflow/mismatch demonstrations (2); measured evaluation and two NFRs (1.5); limitations and next work (1). Keep every measured claim linked to an actual result file.
