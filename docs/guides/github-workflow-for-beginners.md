# GitHub Workflow for Beginners

> A plain-language, bilingual guide for the CS5351 project team.  
> 这是给本组成员使用的 GitHub 零基础协作指南。

## 1. Understand the Five Key Terms

| Term | Plain-English meaning | 中文理解 |
| --- | --- | --- |
| **Issue** | A task card describing what must be done and how we know it is finished. | 一张任务卡：说明要做什么、由谁做、怎样才算完成。 |
| **Branch** | A safe work lane for one task, separated from the team's stable code. | 为一个任务开出的独立工作通道，不直接影响稳定版本。 |
| **Commit** | A small, named save point containing one meaningful change. | 一次有说明的“小存档”，应只完成一件清楚的事情。 |
| **Pull Request (PR)** | A request for teammates to review a branch before merging it. | 请求队友检查你的修改，再把它合并进主分支。 |
| **Merge** | The approved change becomes part of `main`. | 审核通过后，修改正式进入 `main`。 |

The normal flow is:

```text
Issue → Branch → Edit and Test → Commit → Push → Pull Request → Review → Merge → Evidence
```

In one sentence: **claim a task, work safely, save clearly, ask for review, and leave evidence**.  
一句话理解：**领取任务、独立修改、清楚存档、请求审核、留下证据**。

## 2. What Issues Will We Create?

Create one Issue for each independently trackable piece of work. Do not create an Issue called only “do project”.

| Issue type | When to use it | Example title |
| --- | --- | --- |
| User Story | A user-facing capability | `[Story] Show why a dependency is risky` |
| NFR | A measurable quality target | `[NFR] Analyse 100 files within 5 seconds` |
| Bug | Something behaves incorrectly | `[Bug] Report page fails when results are empty` |
| Test | Important test work not already inside another Issue | `[Test] Add regression cases for invalid input` |
| Documentation | Requirements, diagrams, ADRs, or user guidance | `[Docs] Record the database selection decision` |
| Experiment | A time-boxed technical investigation | `[Experiment] Compare two analysis engines` |
| Maintenance | Setup, CI, dependency, or repository work | `[Chore] Configure automated tests` |

Every Issue should answer four questions:

1. **Why is this needed?** / 为什么要做？
2. **What exactly is included?** / 具体范围是什么？
3. **How will we verify it?** / 如何验证完成？
4. **Who owns it and when is it due?** / 谁负责、何时完成？

Use the repository's **User Story**, **Non-functional Requirement**, or **Bug Report** template whenever it matches the work.

## 3. One-Time Setup for Each Member

1. Accept the repository invitation from GitHub.
2. Install and sign in to [GitHub Desktop](https://desktop.github.com/) if you prefer a visual interface.
3. Open the repository page and select **Code → Open with GitHub Desktop**.
4. Choose a local folder and select **Clone**.
5. Confirm that the current branch is `main` and fetch the latest changes.

GitHub Desktop is recommended for beginners because the buttons make branches, commits, pushes, and updates visible. Command-line users may use the equivalent commands in Section 10.

## 4. Daily Workflow — Step by Step

### Step A — Create or Claim an Issue

1. Open **Issues** on GitHub.
2. Select **New issue** and choose the correct template.
3. Write a specific title and measurable acceptance criteria.
4. Assign yourself and add the Issue to the current sprint.
5. Note the Issue number, for example `#12`.

Do not start coding without an Issue unless it is an urgent recovery action. If that happens, create the Issue immediately afterwards.

### Step B — Update `main`

In GitHub Desktop:

1. Switch to `main`.
2. Select **Fetch origin**.
3. If updates are available, select **Pull origin**.

This reduces conflicts caused by starting from old code.  
这样可以避免在过期代码上工作而产生冲突。

### Step C — Create a Branch

Select **Current branch → New branch**, then use a name such as:

```text
feature/12-risk-report
fix/27-empty-result-page
test/31-invalid-input
docs/8-architecture-decision
```

One branch should normally correspond to one Issue. Never develop a feature directly on `main`.

### Step D — Make a Small Change and Test It

Edit only what the Issue requires. Run the relevant tests before committing. If the change affects an NFR, also run the agreed measurement or benchmark.

### Step E — Create Commits

In GitHub Desktop:

1. Review the changed-file list and untick unrelated files.
2. Write a short commit summary.
3. Select **Commit to `<branch-name>`**.
4. Repeat when another complete, meaningful step is ready.

A commit is not “everything I did today”. It should be one understandable change that can be reviewed or reversed safely.

Good commit messages:

```text
feat: display dependency risk explanation
fix: handle empty analysis results
test: add invalid manifest cases
docs: record authentication design decision
refactor: separate report formatting from analysis
chore: configure test coverage upload
```

Avoid messages such as `update`, `changes`, `final`, or `fix stuff` because they provide weak evidence.

### Step F — Push the Branch

Select **Publish branch** the first time, or **Push origin** after later commits. Pushing uploads the branch and commits to GitHub; it does not merge them into `main`.

### Step G — Open a Pull Request

1. Select **Create Pull Request** in GitHub Desktop or open the repository's **Pull requests** page.
2. Set the base branch to `main` and the compare branch to your branch.
3. Complete the PR template.
4. Add `Closes #12` using the correct Issue number.
5. Explain what changed and provide test or demo evidence.
6. Request at least one teammate review.

A PR should make it easy for another person to answer: “Is this correct, tested, understandable, and safe to merge?”

### Step H — Review and Merge

The reviewer should:

- read the linked Issue and acceptance criteria;
- inspect the changed files;
- check tests and NFR evidence;
- ask questions or request changes when necessary;
- approve only when the work is genuinely ready.

The author responds to comments by making new commits on the same branch. The PR updates automatically.

Merge only after required checks pass and at least one teammate approves. After merging, delete the remote branch and confirm that the linked Issue is closed.

## 5. What Makes a Good Pull Request?

A good PR is small, focused, and supported by evidence. It should contain:

- a plain-language summary;
- a linked Issue;
- acceptance criteria status;
- tests performed and their results;
- screenshots or logs when useful;
- NFR and architecture impact;
- known risks or follow-up work.

If a PR is difficult to explain in a few sentences, it may contain too many unrelated changes and should be divided.

## 6. How the Records Become Project Evidence

At the end of each week, the weekly record should link to:

- Issues completed or still in progress;
- merged and open Pull Requests;
- important commits;
- automated test or CI results;
- the standing-meeting record;
- the updated sprint burndown chart;
- relevant requirements, NFRs, and ADRs.

Do not manufacture evidence at the end of the semester. Create normal work records as the work happens.

## 7. Common Mistakes to Avoid

- Working directly on `main`.
- Combining several unrelated tasks in one branch or PR.
- Committing secrets, passwords, tokens, personal data, or generated build files.
- Using vague commit messages.
- Opening a PR without tests or acceptance evidence.
- Merging your own work without teammate review.
- Rewriting shared history or force-pushing without team agreement.
- Marking an Issue complete while its acceptance criteria are still unmet.

## 8. Sixty-Second Checklist for Members

Before starting:

- [ ] I have an assigned Issue with clear acceptance criteria.
- [ ] My local `main` is current.
- [ ] I created a correctly named branch.

Before opening a PR:

- [ ] My commits are small and clearly named.
- [ ] Tests pass and evidence is available.
- [ ] The PR links the Issue and explains NFR impact.
- [ ] No secrets or unrelated files are included.

Before merging:

- [ ] At least one teammate reviewed the PR.
- [ ] Review comments are resolved.
- [ ] Required checks pass.

## 9. When You Are Stuck

Do not hide the problem or wait until the deadline. Comment on the Issue with:

1. what you tried;
2. what happened;
3. the error, screenshot, or log;
4. what help or decision you need.

Raise the blocker in the next standing meeting and record the agreed action.

## 10. Optional Command-Line Quick Reference

```bash
git switch main
git pull
git switch -c feature/12-risk-report
# Edit files and run tests.
git status
git add <specific-files>
git commit -m "feat: display dependency risk explanation"
git push -u origin feature/12-risk-report
```

Then open GitHub, create a Pull Request into `main`, complete the template, and request review.
