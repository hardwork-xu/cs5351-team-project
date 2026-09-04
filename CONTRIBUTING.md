# Contributing Guide

> New to GitHub? Read [GitHub Workflow for Beginners](docs/guides/github-workflow-for-beginners.md) first.  
> GitHub 新手请先阅读这份中英对照协作指南。

## Issue-First Workflow

Before starting work, create or claim an Issue with a clear acceptance criterion. Link all branches and Pull Requests to that Issue.

## Branch Naming

Use one of the following formats:

- `feature/<issue-number>-<short-name>`
- `fix/<issue-number>-<short-name>`
- `test/<issue-number>-<short-name>`
- `docs/<issue-number>-<short-name>`
- `experiment/<issue-number>-<short-name>`

## Pull Requests

A Pull Request should be small enough to review, reference its Issue, explain the change, include evidence of testing, and identify any architectural or NFR impact. At least one teammate should review it before merge.

## Definition of Done

A task is done only when:

- acceptance criteria are satisfied;
- relevant tests pass and evidence is recorded;
- documentation is updated;
- NFR and architecture impact is considered;
- the Pull Request is reviewed and merged;
- the Issue and sprint board are updated.
