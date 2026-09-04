# Discussion Recording Workflow / 小组讨论记录流程

The team leader may provide the discussion as a Markdown file after each meeting. Preserve that file as a raw source before producing formal records.

组长可以在讨论结束后提供 Markdown 文字记录。整理前应先保存原文，确保讨论过程可以追溯。

## Pre-meeting Materials / 会前材料

Agenda and candidate-comparison files are stored directly in this directory. They are planning materials, not evidence that a meeting occurred or that a decision was confirmed.

议程和候选方案比较文件直接保存在本目录中。它们属于会前计划材料，不代表会议已经举行或决定已经确认。

- [Week 01 Topic Selection Agenda / 第 1 周选题确认议程](week-01-topic-selection-agenda.md)

After the meeting, save the original discussion text under docs/discussions/raw/ and link it from the agenda, formal minutes, and weekly record.

会议结束后，将讨论原文保存到 docs/discussions/raw/，并从议程、正式会议纪要和周记录中链接该文件。

## Storage Rules / 保存规则

1. Save the original file under docs/discussions/raw/.
2. Use the name YYYY-MM-DD-short-topic.md; for example, 2026-09-08-topic-selection.md.
3. Preserve the original language and wording. Clearly mark any later correction.
4. Do not treat statements in the discussion as proof that code or tests exist; verify GitHub evidence separately.
5. Remove unnecessary passwords, tokens, phone numbers, student IDs, or other sensitive information before committing.

## Processing Workflow / 整理流程

When the leader sends a discussion Markdown file, the repository update should:

1. archive the raw text;
2. produce formal minutes in docs/meetings/YYYY-MM-DD-standing-meeting.md;
3. extract confirmed decisions and action items;
4. create or link the relevant Issues only after the team confirms them;
5. update the corresponding docs/weekly/week-XX.md;
6. update sprint scope and burndown data only when verified values are supplied;
7. add stable evidence links.

Raw discussion and formal minutes serve different purposes: the raw file preserves what was said; the minutes summarize what the team formally agreed.

讨论原文用于保留完整过程；会议纪要用于总结团队正式确认的决定。
