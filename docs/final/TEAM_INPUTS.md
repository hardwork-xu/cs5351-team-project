# Participant-owned material for the course submission

This file identifies the remaining inputs; it is not a completed team declaration. Do not infer equal effort, invent hours, or fill first-person reflections on behalf of another student. Keep student IDs in the private course-submission cover, outside GitHub.

## Administrative cover

- Confirmed team name and course project number.
- Official student names and student IDs for the private submission only.
- Confirmed submission date, session, and portal requirements.

## Three sprint records

For each actual sprint, provide the dates, initial scope, genuine estimates, completed and incomplete work, technical decisions, tested changes, review evidence, debt discovered and addressed, and retrospective changes. Link existing Issues, PRs, commits, and CI. The course allocates approximately two report pages per sprint; a requirement or a future plan cannot be presented as an observed sprint.

For each actual meeting, provide date/time zone, attendees, discussed issues, decisions, owners, deadlines, and an authentic source record. If a record is reconstructed from real material, identify that fact and its source. Do not manufacture a missing weekly meeting.

## Whole-project burndown

Provide genuine dated remaining-work observations and the original estimation unit. Explain added or removed scope. The existing three CSV headers do not supply these values. A personal implementation acceptance chart must not be relabeled as a whole-team sprint chart.

## Human-review pilot

Provide two independently completed original response forms for the same packet, followed by a separate disagreement/consensus record. Preserve useful and uncertain labels. Record prior exposure and extra context. Include actual tester commands, environment, commit, dates, exit codes, and outputs. A GitHub approval or blank form is not a completed relevance study.

## Individual statements

Each person supplies and approves their own section:

| Member | Required statement | Current status |
| --- | --- | --- |
| Xu Yixian | Background/interests, actual contribution, reflection, evidence | Awaiting participant confirmation |
| Zheng Shitao | Background/interests, actual contribution, reflection, evidence | Awaiting participant confirmation |
| Li Sihan | Background/interests, actual contribution, reflection, evidence | Awaiting participant confirmation |
| Ou Ziran | Background/interests, actual contribution, reflection, evidence | Awaiting participant confirmation |
| Chang Ming | Background/interests, actual contribution, reflection, evidence | Awaiting participant confirmation |
| Liu Bo | Background/interests, actual contribution, reflection, evidence | Confirmed (see statement below) |

Suggested reflection prompts: Which decision did you make and why? What failed in your own work? What did review or testing change? Which course concept affected the implementation? What would you do differently, using a concrete example?

### Statement: Liu Bo

- **Background and interests:** Interested in developer tooling, command-line applications, and software quality assurance. Focuses on robust boundary handling and defensive engineering practices.
- **Actual contribution:** Owned Work Package B (instruction reading, Frontmatter parsing, CRLF/LF normalization, and conservative scope resolution). Implemented boundary resource limits (2 MiB per file, 16 MiB total) to prevent memory exhaustion; designed conservative unknown fallback policy in `scope.py` to protect unverified rules from silent omission; optimized CommonMark parser instance reuse and reference pre-checks (`readers.py` / `test_reader_parse_efficiency.py`); conducted local Windows smoke testing on failure handling (budget overflow and tampered bundle rejection) and verified the offline packaging tool (`package_submission.py`).
- **Reflection:** Initially focused on happy-path parsing, but realized through integration with teammate Ou Ziran that edge cases (Windows line endings, empty change lists, traversal paths) pose the greatest reliability risks. Learned that in AI instruction tooling, conservatively preserving an uncertain rule is far safer than aggressively pruning it. If starting over, would align command-line argument schemas earlier in Sprint 1 to reduce subsequent integration corrections.
- **Evidence:** `docs/members/week-04-liu-bo.md` through `week-13-liu-bo.md`; Work Package B implementation and parser efficiency tests in `XuYixian/src/contextforge/readers.py` and `XuYixian/tests/test_reader_parse_efficiency.py`; PR #9 review and Windows smoke testing evidence; packaging verification logs.

The team selects and justifies a contribution measure, such as genuine productive hours or agreed story points. Report actual values and relative weights, with team agreement. Do not use commit count as an automatic proxy. The course notes that missing relative contribution information defaults to equal contributions for assessment; this is not evidence that actual effort was equal.

## Final approval

Confirm that all members have reviewed the technical claims, their own statements, source attribution, and the private administrative cover. Confirm genuine human PR approval according to the repository guide. Record actual approval only after it occurs.
