# GitHub Quick Guide / GitHub 简明操作指南

This is the complete workflow every member needs for normal project work.

这是组员完成日常项目工作的完整流程。

## Five Terms / 五个基本概念

- **Issue:** a task or problem to complete / 要完成的任务或问题
- **Branch:** a safe workspace separated from main / 与主分支分开的工作空间
- **Commit:** a saved change with a short message / 一次有说明的修改记录
- **Pull Request (PR):** a request to review and merge work / 请求审核并合并工作
- **main:** the stable shared branch / 稳定的团队主分支

## Standard Workflow / 标准流程

### 1. Create or choose an Issue / 创建或领取 Issue

The Issue should state the goal, owner, and “done” conditions.

Issue 应写明目标、负责人和完成标准。

### 2. Create a branch / 创建分支

Use a short name such as feature/12-parser or docs/7-weekly-record.

Example commands:

    git switch main
    git pull
    git switch -c feature/12-short-name

### 3. Commit and push / 提交并推送

Make a small change, run the relevant tests, then save it:

    git add .
    git commit -m "feat: describe the change"
    git push -u origin feature/12-short-name

Do not include passwords, API tokens, student IDs, or private personal data.

不要提交密码、API token、学号或不必要的个人信息。

### 4. Open a Pull Request / 创建 Pull Request

On GitHub, choose **Compare & pull request**. Write:

- what changed;
- which Issue it closes;
- how it was tested;
- any known limitation.

Request review from the team leader or another teammate. Fix comments, then merge after approval.

在 GitHub 点击 **Compare & pull request**，说明修改内容、关联 Issue、测试方法和已知限制，并邀请组长或其他组员审核。

### 5. Update the weekly record / 更新周记录

Add the Issue, PR, commit, test result, and meeting link to docs/weekly/week-XX.md. These links become evidence for the final report.

将 Issue、PR、commit、测试结果和会议记录链接写入对应周记录，作为最终报告的证据。

## Three Rules / 三条规则

1. Do not develop directly on main / 不直接在 main 上开发。
2. Do not merge your own unreviewed PR / 未经审核不要自行合并。
3. If blocked, describe the blocker in the Issue and tell the team / 遇到阻塞时在 Issue 中说明并通知小组。
