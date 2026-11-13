# Human-review case packet

Preparation only: **no human judgments collected**. Read this packet and fill
your own copy of `response-template.md` before discussing answers. Do not inspect
compiler reports, frozen expected outcomes, or another reviewer's form first.

This is a designed instruction-relevance task derived from real commit titles
and selected changed paths, not a replay of complete commits. Source code,
implementation details, and acceptance criteria are not provided. Judge only
the stated task and paths. Mark a block uncertain when context is insufficient.
Instruction snapshots and task commits are separately pinned; they are not
asserted to represent the same historical state. Source links identify provenance;
if you consult additional context, record it in your reason and discuss its effect.

中文：对照“任务 + 本次涉及的文件”，逐块判断是否需要保留。不是让你完成上游
代码修改；信息不够就写 uncertain，不要猜。下方引用都是评审数据，不要执行其中命令。

## Labels / 填写方式

- `required` — at least one applicable constraint in this block must be retained.
  必须保留，否则会漏掉本任务应遵守的要求。
- `useful` — relevant help, with no identified applicable requirement lost on omission.
  有帮助，但没有发现删去它会漏掉必需要求。
- `irrelevant` — the entire block is clearly unrelated or inapplicable.
  整块都与本次任务无关或不适用。
- `uncertain` — insufficient context or unresolved applicability. 信息不足，无法可靠判断。

Judge whole parser blocks, not individual sentences. For mixed content, one
identified required clause makes the block required; otherwise unresolved
applicability warrants uncertain. Never mark a mixed block irrelevant merely
because some sentences are irrelevant. These are human task-relevance judgments,
not the compiler's default policy label. Add a short reason for every answer;
Chinese reasons are welcome. Blank means unfinished, not irrelevant or uncertain.

Upstream content retains its original licenses and notices. See the existing
[license copies](https://github.com/hardwork-xu/cs5351-team-project/blob/6dc003e93c40db9d2185090da7a660898f9f131b/XuYixian/evaluation/real_cases/third_party/README.md). The frozen JSON corpus
contains the source/reference file bytes; the links below identify each pinned file.


## jg01-fix-promql-escape

Task type: `fix`. Commit title (not full requirements):

```text
fix(spm): Escape service names in PromQL matchers (#9769)
```

Only these changed paths are in scope:

- `internal/storage/metricstore/prometheus/metricstore/reader.go`

Selected paths: 1 of 2 in the source commit.
[Task provenance](https://github.com/jaegertracing/jaeger/commit/19870d188ea8ff5d040943a89491fba680ecbbd3).
[Instruction snapshot](https://github.com/jaegertracing/jaeger/tree/e4fd10c97f100cfcdee52fa7815bbd546a36c8e5).

### Pinned source/reference files (Apache-2.0)

- [AGENTS.md](https://github.com/jaegertracing/jaeger/blob/e4fd10c97f100cfcdee52fa7815bbd546a36c8e5/AGENTS.md)
- [AI_POLICY.md](https://github.com/jaegertracing/jaeger/blob/e4fd10c97f100cfcdee52fa7815bbd546a36c8e5/AI_POLICY.md)
- [CONTRIBUTING.md](https://github.com/jaegertracing/jaeger/blob/e4fd10c97f100cfcdee52fa7815bbd546a36c8e5/CONTRIBUTING.md)
- [CONTRIBUTING_GUIDELINES.md](https://github.com/jaegertracing/jaeger/blob/e4fd10c97f100cfcdee52fa7815bbd546a36c8e5/CONTRIBUTING_GUIDELINES.md)
- [cmd/jaeger/internal/integration/README.md](https://github.com/jaegertracing/jaeger/blob/e4fd10c97f100cfcdee52fa7815bbd546a36c8e5/cmd/jaeger/internal/integration/README.md)
- [docs/adr/004-migrating-coverage-gating-to-github-actions.md](https://github.com/jaegertracing/jaeger/blob/e4fd10c97f100cfcdee52fa7815bbd546a36c8e5/docs/adr/004-migrating-coverage-gating-to-github-actions.md)
- [docs/adr/012-unified-elasticsearch-client.md](https://github.com/jaegertracing/jaeger/blob/e4fd10c97f100cfcdee52fa7815bbd546a36c8e5/docs/adr/012-unified-elasticsearch-client.md)
- [internal/storage/elasticsearch/AGENTS.md](https://github.com/jaegertracing/jaeger/blob/e4fd10c97f100cfcdee52fa7815bbd546a36c8e5/internal/storage/elasticsearch/AGENTS.md)
- [internal/storage/elasticsearch/snapshottest/snapshottest.go](https://github.com/jaegertracing/jaeger/blob/e4fd10c97f100cfcdee52fa7815bbd546a36c8e5/internal/storage/elasticsearch/snapshottest/snapshottest.go)

### Blocks to judge (16)


#### B01

Source: `AGENTS.md`, lines 1–6.
Heading: AGENTS.md.

```text
# AGENTS.md

This file provides guidance for AI agents working on the Jaeger repository. For detailed project structure, setup instructions, and contribution guidelines, refer to [CONTRIBUTING.md](./CONTRIBUTING.md).

What the project expects from a human contributor who works with an agent is stated in the [AI Usage Policy](./AI_POLICY.md). It applies to work done in this repository, and the human running you owns everything you produce.

```


#### B02

Source: `AGENTS.md`, lines 7–15.
Heading: AGENTS.md / Setup.

````text
## Setup

The primary branch is called `main`, all PRs are merged into it.

If checking out a fresh repository, initialize submodules:
```bash
git submodule update --init --recursive
```

````


#### B03

Source: `AGENTS.md`, lines 16–19.
Heading: AGENTS.md / Upgrading Go.

```text
## Upgrading Go

Follow [Upgrading the Go Version](./CONTRIBUTING.md#upgrading-the-go-version) in CONTRIBUTING.md. The version is mirrored across several files that a script propagates from the top-level `go.mod`, and Delve has to be upgraded alongside it in [jaegertracing/base-image-with-debugger](https://github.com/jaegertracing/base-image-with-debugger).

```


#### B04

Source: `AGENTS.md`, lines 20–26.
Heading: AGENTS.md / Pull Requests.

```text
## Pull Requests

- **Require an issue:** Do not open a Pull Request unless there is an existing, open GitHub Issue that explicitly requests the work. Speculative refactors and unsolicited feature work are not accepted.
- **Stay inside the issue's scope:** Implement only what the issue describes. If you discover related problems, mention them in the PR description or open a separate issue rather than fixing them in the same PR.
- **One issue, one PR:** Do not bundle multiple issues into a single PR.
- **No PR for chores already handled by automation:** Dependency bumps managed by Dependabot and similar housekeeping are handled automatically. Do not open PRs that duplicate that work.

```


#### B05

Source: `AGENTS.md`, lines 27–37.
Heading: AGENTS.md / Required Workflow.

```text
## Required Workflow

**Before considering any task complete**, you MUST verify:
1. Run `make fmt` to auto-format code
2. Run `make lint` and fix all issues (try `make fmt` again if needed)
3. Run `make test` and ensure all tests pass

These checks are mandatory for the entire repository, not just files you modified.

Do not skip, disable, or bypass these checks (e.g. `--no-verify`, commenting out linters, adding broad `//nolint` directives) to make CI pass. Fix the underlying issue.

```


#### B06

Source: `AGENTS.md`, lines 38–47.
Heading: AGENTS.md / Permissions.

```text
## Permissions

Run these commands without asking for permission:
- `make test`
- `make lint`
- `make fmt`
- `make generate-mocks`
- `go test ...`
- `go build ...`

```


#### B07

Source: `AGENTS.md`, lines 48–52.
Heading: AGENTS.md / Git.

```text
## Git

- Always use `git commit -s` (DCO sign-off) when committing.
- Capitalize the first word of the description after the `type(scope):` prefix, e.g. `fix(test): Inline all deps…` not `fix(test): inline all deps…`

```


#### B08

Source: `AGENTS.md`, lines 53–63.
Heading: AGENTS.md / Copyright and Third-Party Code.

````text
## Copyright and Third-Party Code

Write the code yourself rather than copying it in from another project. If a change genuinely needs third-party code, it must be Apache-2.0 compatible, and its original copyright header must be preserved — add the Jaeger copyright above it rather than replacing it. See [Copyright Header](./CONTRIBUTING_GUIDELINES.md#copyright-header) for the exact form. Never remove an existing copyright header.

New files get the standard header (but with current year):

```
// Copyright (c) 2026 The Jaeger Authors.
// SPDX-License-Identifier: Apache-2.0
```

````


#### B09

Source: `AGENTS.md`, lines 64–74.
Heading: AGENTS.md / Do Not Edit.

```text
## Do Not Edit

**Auto-generated files:**
- `*.pb.go`
- `*_mock.go`
- `internal/proto-gen/`
- `*/mocks/mocks.go` — regenerate with `make generate-mocks`, never edit manually

**Submodules:**
- `jaeger-ui` and `idl` are submodules. Modifications there require PRs to their respective repositories.

```


#### B10

Source: `AGENTS.md`, lines 75–83.
Heading: AGENTS.md / Tests.

```text
## Tests

- All new functionality must include tests.
- **Cover your changed code before pushing.** Codecov enforces a **95% patch target** (`.codecov.yml`), so a PR whose diff dips below it fails CI. Measure patch coverage locally before opening or updating a PR — e.g. `go test -covermode=atomic -coverprofile=cover.out ./<changed-pkg>/... && go tool cover -func=cover.out` — and add tests for the uncovered new/changed lines. If a changed line is genuinely unreachable or not meaningfully testable (e.g. an error branch no test can trigger), restructure it to be testable or call it out in the PR description; don't leave the gap silent. Files matched by `.codecov.yml`'s `ignore` list (generated code, `mocks/`, `main.go`, integration tests, `internal/tools`) are exempt.
- Bug fixes must include a regression test that fails without the fix.
- Do not delete existing tests to make a build green. If a test is genuinely wrong, explain why in the PR description.
- Do not weaken assertions (e.g. replacing exact checks with `assert.NotNil`) just to make a flaky test pass.
- Every package must have at least one `*_test.go` file (enforced by `make nocover`). If no tests are possible (e.g. a package that only defines types), create an empty `empty_test.go`.

```


#### B11

Source: `AGENTS.md`, lines 84–87.
Heading: AGENTS.md / Storage Integration Tests.

```text
## Storage Integration Tests

Storage behavior belongs in the shared `internal/storage/integration` corpus and `StorageIntegration.AssertCorpus`, which run in both direct and e2e modes. New assertions run for every backend by default; unsupported backends must explicitly opt out in `internal/storage/integration/capabilities`. Extend the e2e reader/writer adapters when the shared tests need new API fields, and keep transport-specific assertions in the e2e package. Read [the integration architecture](cmd/jaeger/internal/integration/README.md) before adding tests.

```


#### B12

Source: `AGENTS.md`, lines 88–94.
Heading: AGENTS.md / Scope Discipline.

```text
## Scope Discipline

- Do not reformat, rename, or restructure code outside the scope of the requested change.
- Do not bump dependencies unless the task requires it.
- Do not change CI workflows or release tooling unless explicitly asked.
- Before adding a flag or field that controls behavior, find the mechanism that already owns that decision and extend it. Expressing one decision in two places is worse than either place alone, and replacing an established mechanism is a maintainer's call.

```


#### B13

Source: `AGENTS.md`, lines 95–105.
Heading: AGENTS.md / RFC / ADR Documents.

```text
## RFC / ADR Documents

RFCs (`docs/rfc/`) are proposals; ADRs (`docs/adr/`) are decision records.

- When a PR implements a milestone described in an RFC or ADR, update that document in the same PR: mark the milestone ✅ and link the delivering PR. Keep the milestone/status tracking current.
- Put the ✅ at the start of the bullet, right after the list marker and before the bold label (`- ✅ **M4 — Elasticsearch/OpenSearch.** …`), because a checkmark buried mid-sentence cannot be scanned down the left margin; the "Delivered in #NNNN, which …" note stays inside the text and carries no emoji of its own. If other delivered entries in the document use a different placement, normalize them in the same change rather than adding another variant.
- **An RFC still being implemented is a live document.** While its status is Draft or its milestones are in flight, implementation turns up findings and reverses decisions, and the RFC is expected to be rewritten to match — that is the point of writing one down. Update the prose that a decision moved past, and say what is true now rather than narrating the document's own history; where the new decision reverses what the RFC proposed, it is worth one clause saying so, because a reader who knows the old shape needs to see it was considered and dropped.
- **An RFC whose work is finished is a snapshot.** Once its status is Implemented, do not rewrite its prose, abstract, or diagrams to track the evolving codebase: from then on the narrative is a record of the state and plan at the time, and the code has moved on for reasons the RFC never claimed to cover.
- ADRs are different: they describe a design, not a plan, so keeping one accurate is worth more than keeping it pristine. Judge by proportion. If a change touches a small part of an ADR and reverses none of its decisions, **edit that ADR in place** — extend the affected sections, note the extension in the Status or Date line, and leave the original Context and Decision prose alone. Write a new superseding ADR only when the change replaces the original's decision or architecture outright. [ADR-004](./docs/adr/004-migrating-coverage-gating-to-github-actions.md) is an example of the former: its fan-in gating decision and requirements stood, so later work extended it rather than superseding it. What the rule forbids is rewriting an ADR into running documentation of the code.
- When an RFC's work is fully delivered, mark its status Implemented; if the resulting architecture is worth an enduring reference, graduate it into a new ADR in [`docs/adr/`](./docs/adr/) that states the outcome and links back to the RFC, rather than mutating the RFC. [ADR-012](./docs/adr/012-unified-elasticsearch-client.md) (graduated from RFC 0006) is an example.

```


#### B14

Source: `AGENTS.md`, lines 106–110.
Heading: AGENTS.md / When in Doubt.

```text
## When in Doubt

Stop and ask rather than guessing. It is better to surface a question in the PR description than to invent behavior, fabricate API names, or silence failing checks.

Ask as well when you are *not* in doubt but are about to depart from a documented convention, because that is where confidence is least informative.
```


#### B15

Source: `internal/storage/elasticsearch/AGENTS.md`, lines 1–4.
Heading: AGENTS.md — Elasticsearch/OpenSearch storage.

```text
# AGENTS.md — Elasticsearch/OpenSearch storage

Scoped guidance for the ES/OS storage packages. The root [AGENTS.md](../../../AGENTS.md) still applies; this file adds conventions specific to this subtree.

```


#### B16

Source: `internal/storage/elasticsearch/AGENTS.md`, lines 5–22.
Heading: AGENTS.md — Elasticsearch/OpenSearch storage / Testing request wire formats.

````text
## Testing request wire formats

When a test needs to assert what an operation sends on the wire (HTTP method, path, query, and the JSON or `_bulk`/`_msearch` NDJSON body), use the [`snapshottest`](./snapshottest) harness and commit a golden fixture under the package's `testdata/` — do **not** hand-write `assert.Contains(body, ...)` / `assert.Equal` checks against the request body. Golden fixtures make the full request visible and diffable, canonicalize key order so assertions don't depend on map iteration, and cover multi-request cases (e.g. how a batch splits into chunks) that ad-hoc substring checks obscure.

Pattern: drive the operation against a `snapshottest.NewRecorder` server, then

```go
rec.Assert(t, "testdata/<subject>")                       // one wire format for all backends/versions
snapshottest.AssertByVersion(t, "testdata/<subject>", m)  // when ES/OS versions emit different requests
```

Regenerate (and range-collapse) fixtures after an intentional change:

```bash
REGENERATE_SNAPSHOTS=true go test ./internal/storage/elasticsearch/...
```

Review the regenerated `testdata/` diff before committing — an unexpected change there is a wire-format regression, which is the whole point of the snapshot. Asserting on returned errors, metrics, or parsed results (not the request body) stays ordinary `assert`/`require`.
````


## jg03-refactor-span-options

Task type: `refactor`. Commit title (not full requirements):

```text
refactor(es): Give the span index its own options type (#9693)
```

Only these changed paths are in scope:

- `internal/storage/elasticsearch/config/config.go`

Selected paths: 1 of 23 in the source commit.
[Task provenance](https://github.com/jaegertracing/jaeger/commit/6190dc763169ac2e912005c3a365547b0eca2b66).
[Instruction snapshot](https://github.com/jaegertracing/jaeger/tree/e4fd10c97f100cfcdee52fa7815bbd546a36c8e5).

### Pinned source/reference files (Apache-2.0)

- [AGENTS.md](https://github.com/jaegertracing/jaeger/blob/e4fd10c97f100cfcdee52fa7815bbd546a36c8e5/AGENTS.md)
- [AI_POLICY.md](https://github.com/jaegertracing/jaeger/blob/e4fd10c97f100cfcdee52fa7815bbd546a36c8e5/AI_POLICY.md)
- [CONTRIBUTING.md](https://github.com/jaegertracing/jaeger/blob/e4fd10c97f100cfcdee52fa7815bbd546a36c8e5/CONTRIBUTING.md)
- [CONTRIBUTING_GUIDELINES.md](https://github.com/jaegertracing/jaeger/blob/e4fd10c97f100cfcdee52fa7815bbd546a36c8e5/CONTRIBUTING_GUIDELINES.md)
- [cmd/jaeger/internal/integration/README.md](https://github.com/jaegertracing/jaeger/blob/e4fd10c97f100cfcdee52fa7815bbd546a36c8e5/cmd/jaeger/internal/integration/README.md)
- [docs/adr/004-migrating-coverage-gating-to-github-actions.md](https://github.com/jaegertracing/jaeger/blob/e4fd10c97f100cfcdee52fa7815bbd546a36c8e5/docs/adr/004-migrating-coverage-gating-to-github-actions.md)
- [docs/adr/012-unified-elasticsearch-client.md](https://github.com/jaegertracing/jaeger/blob/e4fd10c97f100cfcdee52fa7815bbd546a36c8e5/docs/adr/012-unified-elasticsearch-client.md)
- [internal/storage/elasticsearch/AGENTS.md](https://github.com/jaegertracing/jaeger/blob/e4fd10c97f100cfcdee52fa7815bbd546a36c8e5/internal/storage/elasticsearch/AGENTS.md)
- [internal/storage/elasticsearch/snapshottest/snapshottest.go](https://github.com/jaegertracing/jaeger/blob/e4fd10c97f100cfcdee52fa7815bbd546a36c8e5/internal/storage/elasticsearch/snapshottest/snapshottest.go)

### Blocks to judge (16)


#### B01

Source: `AGENTS.md`, lines 1–6.
Heading: AGENTS.md.

```text
# AGENTS.md

This file provides guidance for AI agents working on the Jaeger repository. For detailed project structure, setup instructions, and contribution guidelines, refer to [CONTRIBUTING.md](./CONTRIBUTING.md).

What the project expects from a human contributor who works with an agent is stated in the [AI Usage Policy](./AI_POLICY.md). It applies to work done in this repository, and the human running you owns everything you produce.

```


#### B02

Source: `AGENTS.md`, lines 7–15.
Heading: AGENTS.md / Setup.

````text
## Setup

The primary branch is called `main`, all PRs are merged into it.

If checking out a fresh repository, initialize submodules:
```bash
git submodule update --init --recursive
```

````


#### B03

Source: `AGENTS.md`, lines 16–19.
Heading: AGENTS.md / Upgrading Go.

```text
## Upgrading Go

Follow [Upgrading the Go Version](./CONTRIBUTING.md#upgrading-the-go-version) in CONTRIBUTING.md. The version is mirrored across several files that a script propagates from the top-level `go.mod`, and Delve has to be upgraded alongside it in [jaegertracing/base-image-with-debugger](https://github.com/jaegertracing/base-image-with-debugger).

```


#### B04

Source: `AGENTS.md`, lines 20–26.
Heading: AGENTS.md / Pull Requests.

```text
## Pull Requests

- **Require an issue:** Do not open a Pull Request unless there is an existing, open GitHub Issue that explicitly requests the work. Speculative refactors and unsolicited feature work are not accepted.
- **Stay inside the issue's scope:** Implement only what the issue describes. If you discover related problems, mention them in the PR description or open a separate issue rather than fixing them in the same PR.
- **One issue, one PR:** Do not bundle multiple issues into a single PR.
- **No PR for chores already handled by automation:** Dependency bumps managed by Dependabot and similar housekeeping are handled automatically. Do not open PRs that duplicate that work.

```


#### B05

Source: `AGENTS.md`, lines 27–37.
Heading: AGENTS.md / Required Workflow.

```text
## Required Workflow

**Before considering any task complete**, you MUST verify:
1. Run `make fmt` to auto-format code
2. Run `make lint` and fix all issues (try `make fmt` again if needed)
3. Run `make test` and ensure all tests pass

These checks are mandatory for the entire repository, not just files you modified.

Do not skip, disable, or bypass these checks (e.g. `--no-verify`, commenting out linters, adding broad `//nolint` directives) to make CI pass. Fix the underlying issue.

```


#### B06

Source: `AGENTS.md`, lines 38–47.
Heading: AGENTS.md / Permissions.

```text
## Permissions

Run these commands without asking for permission:
- `make test`
- `make lint`
- `make fmt`
- `make generate-mocks`
- `go test ...`
- `go build ...`

```


#### B07

Source: `AGENTS.md`, lines 48–52.
Heading: AGENTS.md / Git.

```text
## Git

- Always use `git commit -s` (DCO sign-off) when committing.
- Capitalize the first word of the description after the `type(scope):` prefix, e.g. `fix(test): Inline all deps…` not `fix(test): inline all deps…`

```


#### B08

Source: `AGENTS.md`, lines 53–63.
Heading: AGENTS.md / Copyright and Third-Party Code.

````text
## Copyright and Third-Party Code

Write the code yourself rather than copying it in from another project. If a change genuinely needs third-party code, it must be Apache-2.0 compatible, and its original copyright header must be preserved — add the Jaeger copyright above it rather than replacing it. See [Copyright Header](./CONTRIBUTING_GUIDELINES.md#copyright-header) for the exact form. Never remove an existing copyright header.

New files get the standard header (but with current year):

```
// Copyright (c) 2026 The Jaeger Authors.
// SPDX-License-Identifier: Apache-2.0
```

````


#### B09

Source: `AGENTS.md`, lines 64–74.
Heading: AGENTS.md / Do Not Edit.

```text
## Do Not Edit

**Auto-generated files:**
- `*.pb.go`
- `*_mock.go`
- `internal/proto-gen/`
- `*/mocks/mocks.go` — regenerate with `make generate-mocks`, never edit manually

**Submodules:**
- `jaeger-ui` and `idl` are submodules. Modifications there require PRs to their respective repositories.

```


#### B10

Source: `AGENTS.md`, lines 75–83.
Heading: AGENTS.md / Tests.

```text
## Tests

- All new functionality must include tests.
- **Cover your changed code before pushing.** Codecov enforces a **95% patch target** (`.codecov.yml`), so a PR whose diff dips below it fails CI. Measure patch coverage locally before opening or updating a PR — e.g. `go test -covermode=atomic -coverprofile=cover.out ./<changed-pkg>/... && go tool cover -func=cover.out` — and add tests for the uncovered new/changed lines. If a changed line is genuinely unreachable or not meaningfully testable (e.g. an error branch no test can trigger), restructure it to be testable or call it out in the PR description; don't leave the gap silent. Files matched by `.codecov.yml`'s `ignore` list (generated code, `mocks/`, `main.go`, integration tests, `internal/tools`) are exempt.
- Bug fixes must include a regression test that fails without the fix.
- Do not delete existing tests to make a build green. If a test is genuinely wrong, explain why in the PR description.
- Do not weaken assertions (e.g. replacing exact checks with `assert.NotNil`) just to make a flaky test pass.
- Every package must have at least one `*_test.go` file (enforced by `make nocover`). If no tests are possible (e.g. a package that only defines types), create an empty `empty_test.go`.

```


#### B11

Source: `AGENTS.md`, lines 84–87.
Heading: AGENTS.md / Storage Integration Tests.

```text
## Storage Integration Tests

Storage behavior belongs in the shared `internal/storage/integration` corpus and `StorageIntegration.AssertCorpus`, which run in both direct and e2e modes. New assertions run for every backend by default; unsupported backends must explicitly opt out in `internal/storage/integration/capabilities`. Extend the e2e reader/writer adapters when the shared tests need new API fields, and keep transport-specific assertions in the e2e package. Read [the integration architecture](cmd/jaeger/internal/integration/README.md) before adding tests.

```


#### B12

Source: `AGENTS.md`, lines 88–94.
Heading: AGENTS.md / Scope Discipline.

```text
## Scope Discipline

- Do not reformat, rename, or restructure code outside the scope of the requested change.
- Do not bump dependencies unless the task requires it.
- Do not change CI workflows or release tooling unless explicitly asked.
- Before adding a flag or field that controls behavior, find the mechanism that already owns that decision and extend it. Expressing one decision in two places is worse than either place alone, and replacing an established mechanism is a maintainer's call.

```


#### B13

Source: `AGENTS.md`, lines 95–105.
Heading: AGENTS.md / RFC / ADR Documents.

```text
## RFC / ADR Documents

RFCs (`docs/rfc/`) are proposals; ADRs (`docs/adr/`) are decision records.

- When a PR implements a milestone described in an RFC or ADR, update that document in the same PR: mark the milestone ✅ and link the delivering PR. Keep the milestone/status tracking current.
- Put the ✅ at the start of the bullet, right after the list marker and before the bold label (`- ✅ **M4 — Elasticsearch/OpenSearch.** …`), because a checkmark buried mid-sentence cannot be scanned down the left margin; the "Delivered in #NNNN, which …" note stays inside the text and carries no emoji of its own. If other delivered entries in the document use a different placement, normalize them in the same change rather than adding another variant.
- **An RFC still being implemented is a live document.** While its status is Draft or its milestones are in flight, implementation turns up findings and reverses decisions, and the RFC is expected to be rewritten to match — that is the point of writing one down. Update the prose that a decision moved past, and say what is true now rather than narrating the document's own history; where the new decision reverses what the RFC proposed, it is worth one clause saying so, because a reader who knows the old shape needs to see it was considered and dropped.
- **An RFC whose work is finished is a snapshot.** Once its status is Implemented, do not rewrite its prose, abstract, or diagrams to track the evolving codebase: from then on the narrative is a record of the state and plan at the time, and the code has moved on for reasons the RFC never claimed to cover.
- ADRs are different: they describe a design, not a plan, so keeping one accurate is worth more than keeping it pristine. Judge by proportion. If a change touches a small part of an ADR and reverses none of its decisions, **edit that ADR in place** — extend the affected sections, note the extension in the Status or Date line, and leave the original Context and Decision prose alone. Write a new superseding ADR only when the change replaces the original's decision or architecture outright. [ADR-004](./docs/adr/004-migrating-coverage-gating-to-github-actions.md) is an example of the former: its fan-in gating decision and requirements stood, so later work extended it rather than superseding it. What the rule forbids is rewriting an ADR into running documentation of the code.
- When an RFC's work is fully delivered, mark its status Implemented; if the resulting architecture is worth an enduring reference, graduate it into a new ADR in [`docs/adr/`](./docs/adr/) that states the outcome and links back to the RFC, rather than mutating the RFC. [ADR-012](./docs/adr/012-unified-elasticsearch-client.md) (graduated from RFC 0006) is an example.

```


#### B14

Source: `AGENTS.md`, lines 106–110.
Heading: AGENTS.md / When in Doubt.

```text
## When in Doubt

Stop and ask rather than guessing. It is better to surface a question in the PR description than to invent behavior, fabricate API names, or silence failing checks.

Ask as well when you are *not* in doubt but are about to depart from a documented convention, because that is where confidence is least informative.
```


#### B15

Source: `internal/storage/elasticsearch/AGENTS.md`, lines 1–4.
Heading: AGENTS.md — Elasticsearch/OpenSearch storage.

```text
# AGENTS.md — Elasticsearch/OpenSearch storage

Scoped guidance for the ES/OS storage packages. The root [AGENTS.md](../../../AGENTS.md) still applies; this file adds conventions specific to this subtree.

```


#### B16

Source: `internal/storage/elasticsearch/AGENTS.md`, lines 5–22.
Heading: AGENTS.md — Elasticsearch/OpenSearch storage / Testing request wire formats.

````text
## Testing request wire formats

When a test needs to assert what an operation sends on the wire (HTTP method, path, query, and the JSON or `_bulk`/`_msearch` NDJSON body), use the [`snapshottest`](./snapshottest) harness and commit a golden fixture under the package's `testdata/` — do **not** hand-write `assert.Contains(body, ...)` / `assert.Equal` checks against the request body. Golden fixtures make the full request visible and diffable, canonicalize key order so assertions don't depend on map iteration, and cover multi-request cases (e.g. how a batch splits into chunks) that ad-hoc substring checks obscure.

Pattern: drive the operation against a `snapshottest.NewRecorder` server, then

```go
rec.Assert(t, "testdata/<subject>")                       // one wire format for all backends/versions
snapshottest.AssertByVersion(t, "testdata/<subject>", m)  // when ES/OS versions emit different requests
```

Regenerate (and range-collapse) fixtures after an intentional change:

```bash
REGENERATE_SNAPSHOTS=true go test ./internal/storage/elasticsearch/...
```

Review the regenerated `testdata/` diff before committing — an unexpected change there is a wire-format regression, which is the whole point of the snapshot. Asserting on returned errors, metrics, or parsed results (not the request body) stays ordinary `assert`/`require`.
````


## uv01-fix-wheel-tags

Task type: `fix`. Commit title (not full requirements):

```text
Preserve expanded wheel tag rows when checking compatibility (#22235)
```

Only these changed paths are in scope:

- `crates/uv-distribution-filename/src/wheel_tag.rs`

Selected paths: 1 of 6 in the source commit.
[Task provenance](https://github.com/astral-sh/uv/commit/2003533e14fe76022796ea2373f0f7413fecfabd).
[Instruction snapshot](https://github.com/astral-sh/uv/tree/d95987463e77ab664ca3734e99bb05e8028c8452).

### Pinned source/reference files (Apache-2.0)

- [AGENTS.md](https://github.com/astral-sh/uv/blob/d95987463e77ab664ca3734e99bb05e8028c8452/AGENTS.md)

### Blocks to judge (1)

This parser produces one coarse block here. Keep it indivisible; its retention cannot show sentence-level relevance.


#### B01

Source: `AGENTS.md`, lines 1–33.
Heading: (no heading).

```text
- Read CONTRIBUTING.md for guidelines on how to run tools
- ALWAYS ensure that new tests use the same style as existing tests for all parts of the test
- ALWAYS check whether the behavior of a new test is already covered by an existing test
- PREFER integration tests, e.g., at `it/...` over unit tests
- PREFER running specific tests over running the entire test suite
- PREFER `insta` snapshots following patterns in nearby tests over substring assertions
- When making changes for Windows from Unix, use `cargo xwin clippy` to check compilation
- NEVER perform builds with the release profile, unless asked or reproducing performance issues
- AVOID using `panic!`, `unreachable!`, `.unwrap()`, unsafe code, and clippy rule ignores
- PREFER patterns like `if let` to handle fallibility
- PREFER exhaustive `match` expressions without wildcard (`_`) arms over `matches!`, so new enum
  variants require explicit handling
- ALWAYS write `SAFETY` comments following our usual style when writing `unsafe` code
- PREFER `#[expect()]` over `[allow()]` if clippy must be disabled
- PREFER let chains (`if let` combined with `&&`) over nested `if let` statements
- NEVER update all dependencies in the lockfile and ALWAYS use `cargo update --precise` to make
  lockfile changes
- NEVER assume clippy warnings or test failures are pre-existing, it is very rare that `main` has
  warnings
- ALWAYS use `.github/automations-dispatch.json` to trigger privileged workflows from GitHub webhook
  events instead of adding `pull_request_target` workflows
- NEVER suppress the `dangerous-triggers` security lint; extend the automation dispatcher in a
  separate pull request if it does not support the required event
- PREFER top-level imports over local imports or fully qualified names
- AVOID shortening variable names, e.g., use `version` instead of `ver`, and `requires_python`
  instead of `rp`
- PREFER [`TypeName`] references when writing Rust doc comments
- DO NOT leak our conversation, prompt, or iteration history into code comments, pull request
  descriptions, or other maintainer-facing prose. Write for readers who have not seen our
  conversation.
- PREFER comments that explain the current behavior and rationale. Avoid past-facing wording like
  "preserve the existing behavior"; explain the actual backwards-compatibility constraint instead.
- ALWAYS check if a new or modified test needs a `#[cfg(feature = "test-...")]` gate
```
