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

The six team members are identified by their approved student IDs in this private repository. Exclude passwords, API tokens and any other private personal data.

本私有仓库以经确认的六个学号标识组员。请勿提交密码、API token 或其他个人隐私信息。

### 4. Open a Pull Request / 创建 Pull Request

On GitHub, choose **Compare & pull request**. Write:

- what changed;
- which Issue it closes;
- how it was tested;
- any known limitation.

Request review from the team leader or another teammate. Fix comments, then merge after approval.

在 GitHub 点击 **Compare & pull request**，说明修改内容、关联 Issue、测试方法和已知限制，并邀请组长或其他组员审核。

### 5. Update the weekly record / 更新周记录

Write the meeting notes and completed work together in docs/weekly/week-XX.md. Add real Issue, PR, commit and test-result links when available; write "Not created yet" when they do not exist. These links become evidence for the final report.

组会内容和本周工作写在同一份周记录中。有 Issue、PR、commit 或测试结果时再添加链接；尚无相关内容就写“尚未创建”，不需要为记录而虚构材料。

## Where to Put Files / 文件放在哪里

- Current-project personal notes: docs/members/week-XX-first-last.md / 当前项目的个人材料放这里，文件名用英文。
- Shared work and meeting record: docs/weekly/week-XX.md / 每周统一记录，不必每人另建一份组会记录。
- Earlier topics: docs/archive/ / 已结束的选题研究归档，不放在根目录。
- Code and tests: src/ and tests/ / 代码与测试放入对应目录。

Read the [project brief](docs/project.md) and [weekly index](docs/weekly/README.md) before adding new material. Move existing files through a normal commit and update their links; do not erase the original research.

添加材料前看当前项目和周记录，避免继续在根目录堆放文件。归档通过正常移动完成，并修正链接，保留原始研究。

## Three Rules / 三条规则

1. Do not develop directly on main / 不直接在 main 上开发。
2. Do not merge your own unreviewed PR / 未经审核不要自行合并。
3. If blocked, describe the blocker in the Issue and tell the team / 遇到阻塞时在 Issue 中说明并通知小组。
