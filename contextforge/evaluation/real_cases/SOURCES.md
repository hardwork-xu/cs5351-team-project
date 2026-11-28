# Real-case sources and screening record

The 12 cases in `real_cases.cases.json` embed verbatim instruction files from
three public repositories at pinned commits. `provenance.json` is the
machine-readable companion (URLs, full SHAs, per-file SHA-256 and sizes, and
each case's source commit with its recorded changed paths). This file records
how repositories were screened and what the case snapshots omit.

All three repositories were fetched on 2026-10-06. Instruction and reference
files are byte-identical to the pinned commits; nothing was redacted,
rewritten, or synthesized. Only a recorded subset of each snapshot is carried
into the case files (see "Snapshot fidelity").

## Screening record

Candidates were probed via the GitHub API (license metadata) and
raw.githubusercontent.com (instruction-file presence) at each repository's
HEAD on 2026-10-06; trees were listed with the git-trees API.

| Repository | License at pin | Supported instruction files found | Decision |
| --- | --- | --- | --- |
| vercel/next.js | MIT | root AGENTS.md + 5 nested AGENTS.md | **selected** (rich subtree scoping) |
| jaegertracing/jaeger | Apache-2.0 | root + internal/storage/elasticsearch AGENTS.md | **selected** (nested scope + local reference links) |
| astral-sh/uv | Apache-2.0 | root AGENTS.md only | **selected** (root-only profile; exercises the no-scope-difference case) |
| rust-lang/rust | MIT OR Apache-2.0 | root + src/tools/rust-analyzer AGENTS.md | eligible, not selected (tree API truncated; three repos are the planned floor) |
| python/cpython | PSF | root AGENTS.md only | eligible, not selected (root-only profile already covered) |
| openai/codex | Apache-2.0 | none found at root | excluded (no supported instruction file at probed path) |
| zed-industries/zed | NOASSERTION (custom) | root + docs AGENTS.md | excluded (license not a standard SPDX grant) |
| gin-gonic/gin, fastapi/fastapi, pypa/pip, pytest-dev/pytest, psf/requests, microsoft/markitdown, denoland/deno | MIT/MIT/PSF-varied | none found | excluded (no supported instruction files) |

`.github/copilot-instructions.md` exists in jaeger at the pinned commit. It is
**not** a format ContextForge discovers (supported: root/nested `AGENTS.md` and
`.github/instructions/*.instructions.md`), so no method sees it. It is
recorded here rather than converted into a fake AGENTS rule.

Privacy note: jaeger's `AGENTS.md` DCO section contains the upstream
documentation example `Signed-off-by: Bender Bending Rodriguez
<bender.is.great@gmail.com>` — a fictional character address, not a real
person. It is kept verbatim (no redaction) as part of the pinned content and
is disclosed here; no other personal names, emails, or identifiers appear in
the embedded snapshot files.

## Pinned sources

| Repo | Pinned commit | License |
| --- | --- | --- |
| [vercel/next.js](https://github.com/vercel/next.js/tree/b22e5a299cb58577ce86f21b6a0f7bb31a6168f2) | `b22e5a299cb58577ce86f21b6a0f7bb31a6168f2` | MIT |
| [jaegertracing/jaeger](https://github.com/jaegertracing/jaeger/tree/e4fd10c97f100cfcdee52fa7815bbd546a36c8e5) | `e4fd10c97f100cfcdee52fa7815bbd546a36c8e5` | Apache-2.0 |
| [astral-sh/uv](https://github.com/astral-sh/uv/tree/d95987463e77ab664ca3734e99bb05e8028c8452) | `d95987463e77ab664ca3734e99bb05e8028c8452` | Apache-2.0 |

## Redistributed licenses and notices

The embedded upstream files retain their original content and attribution.
Copies of the license texts at these same pinned commits are included in
[`third_party/`](third_party/README.md): Next.js's MIT license, Jaeger's
Apache-2.0 license and NOTICE, and uv's Apache-2.0 license. Their exact URLs,
byte lengths and SHA-256 hashes are recorded in
[`third_party/sources.json`](third_party/sources.json). These grants apply
to the corresponding upstream snapshot content; they do not assign a new
license to the team's project.

## Snapshot fidelity

Each case materializes exactly the files listed for its repo in
`provenance.json`:

- All supported instruction files of that repo (next.js: 6 of 6; jaeger: 2 of
  2 supported, copilot file noted above; uv: 1 of 1).
- Every local link target referenced by those instruction files (jaeger only:
  `CONTRIBUTING.md`, `AI_POLICY.md`, `CONTRIBUTING_GUIDELINES.md`,
  `cmd/jaeger/internal/integration/README.md`, two `docs/adr/*.md` files, and
  one real file under `internal/storage/elasticsearch/snapshottest/` so the
  directory link resolves). Reference checks therefore observe the same
  targets that exist in the real snapshot.
- next.js and uv instruction files contain no local relative links, so no
  extra target files are needed.

Files of the source repositories **not** listed are absent from the case
snapshots. This matters only for local-reference checking (all referenced
targets are present) because the compiler reads instruction files only.
`changed_files` are scoping inputs; the compiler never reads them from disk,
so the absence of source code files is recorded here and is not a redaction
of instruction content.

## Task provenance

Each case's task type and changed paths come from one real commit of the same
repository (recorded per case in `provenance.json` with full SHA, message,
and changed-path list; the builder refuses paths absent from that list).
These are real commits, but the cases are **designed evaluation inputs, not
observed user workloads**: nobody observed a developer asking an agent to
work on these commits.

## Frozen expectations

`synthetic_expected` fields are program-checkable invariants (exit code,
status, budget fit, included source set, and strings verified unique to the
named files), frozen after observed dry runs of the pinned snapshots. They
are regression oracles, **not** human relevance labels; the human-label
metrics therefore remain `null` (`not_collected`).

## Rerun

From `contextforge/` (Python 3.11+, package installed):

```bash
python -m evaluation.run \
  --cases evaluation/real_cases/real_cases.cases.json \
  --output .contextforge-output/<new-directory>
```

The snapshot cache and fetch commands are not committed; reconstruct by
cloning the pinned commits and hashing against `provenance.json`.
`tools/build_real_cases.py` regenerates the cases file from such a cache.
It reads source bytes without newline conversion and rejects cache contents
whose pinned commit, file set, byte sizes or SHA-256 hashes differ from the
committed manifest. On Windows, clone with newline conversion disabled
(`git -c core.autocrlf=false clone ...`) or extract the pinned blobs directly;
a CRLF-converted checkout is intentionally rejected rather than recorded as
the original pinned content.

## Reading the results

With no `.contextforge.toml` in any source repository, every parsed rule is
required, so `contextforge` and `baseline_path` produce identical bundles on
these cases; the observed difference is against `baseline_all`, which also
renders instruction files whose source scope cannot match the changed paths.
Aggregate byte reduction on the frozen inputs (186,870 vs 216,004 bytes, see
`metrics.json` in the run output) is a property of these snapshots and these
12 tasks. Byte counts are not token counts and imply nothing about model
cost or downstream coding success.
