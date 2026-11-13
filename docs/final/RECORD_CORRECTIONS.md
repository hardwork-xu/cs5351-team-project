# Evidence corrections and integration provenance

Date: 2026-11-13 (Asia/Shanghai).

This integration retains the five Weeks 4–8 records submitted by Liu Bo / `JamelNOB` in [PR #11](https://github.com/hardwork-xu/cs5351-team-project/pull/11), with student identifiers removed. Their first-person statements are the member's submitted accounts, not independently certified facts. This note supersedes the conflicting claims below; historical wording is retained to avoid silently replacing a member's testimony with new invented observations.

## Commands and outputs

The Week 8 commands use unsupported arguments. The maintained CLI requires:

```bash
python -m contextforge build --repo examples/login_demo --task fix --changed src/auth/login.py --budget 4096 --out-dir .contextforge-output/smoke-normal
python -m contextforge verify --report .contextforge-output/smoke-normal/report.json --bundle .contextforge-output/smoke-normal/bundle.md
```

Outputs are `bundle.md` and `report.json`. Build returns 0 normally, 1 for a completed overflow/needs-review result, and 2 for a fatal input/configuration/security/write error. An intact overflow pair verifies successfully with exit 0 while retaining `compilation_status: overflow`. A changed bundle is rejected with exit 2.

These are the actual interface and expected outcomes. They do not prove which commands Liu Bo previously ran. His original command/exit-code statements need original logs or his confirmation; no past test result is inferred from a corrected command. The fresh integration checks are separately recorded in [FINAL_VALIDATION](../../XuYixian/docs/FINAL_VALIDATION.md).

## Verified GitHub timeline

- PR #8 merged into `feature/6-xuyixian-contextforge` on 2026-10-06 at 17:50 UTC (October 7 in Asia/Shanghai), not directly into main.
- PR #7 merged into main on 2026-10-22 at 15:58 UTC (October 22 at 23:58 in Asia/Shanghai). Thus both PRs were not already merged into main during the Week 7 period October 12–18.
- The PR #9 approval by `JamelNOB` is dated October 29, after the Week 8 period October 19–25. Its visible smoke-test text is truncated; the approval exists, but that comment alone is not complete command/result evidence. Local test dates cannot be inferred from the review submission date.
- The pilot contains three cases, not three reviewers. It requests two independent reviewers. It is outcome-hidden annotation, not a double-blind study.

## Integration decisions

The preparation code and blank reviewer packet from PR #9 (`e7166075b739de75405f70e3a35b9dec9d4f2b73`) are retained with original attribution. No human responses were found. PR #11's five new documents were copied selectively; no other member records were removed. The new integration commit does not import PR #11's student identifiers through a merge parent. Existing remote commits and reviews remain unchanged.

The original Week 4 AI planning document is kept in Git history and in the local checkout, but excluded from this final deliverable tree. Product requirements, architecture, course records, and prototype provenance remain available. This does not erase the team's historical work.
