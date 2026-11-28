# Architecture and requirements

## Problem and scope

A coding task may touch one subsystem while a repository has instructions for many subsystems. Copying all instructions wastes context; aggressively shortening them risks removing an important rule. ContextForge selects explicit source blocks without asking a language model to rewrite or interpret their intent.

**Inputs:** a repository snapshot, task type, changed-file paths, byte budget, and optional repository-relative TOML configuration.

**Outputs:** a readable `bundle.md` and machine-readable `report.json` written together to a new output directory.

The tool does not edit the analyzed repository, execute its instructions, run its tests, call a model, or claim to understand all natural-language conflicts. An `ok` report means the implemented checks passed, not that the instructions are safe or sufficient for every task.

## User stories and acceptance conditions

| User story | Observable acceptance condition |
| --- | --- |
| As a developer, I can supply a task and changed files. | The CLI validates the task, relative paths, and budget before publishing output. |
| As a maintainer, I can keep essential instructions. | Required and uncertain eligible blocks remain present, even when they exceed the byte budget. |
| As a reviewer, I can understand selection decisions. | Every decision has a stable rule ID, original path and line range, state, and reasons where applicable. |
| As a maintainer, I can mark optional content explicitly. | Only configured optional candidates can be omitted because of task/path filters or available bytes. |
| As a reviewer, I can notice missing references and declared contradictions. | Applicable rules are checked before budgeting; warnings remain visible and protect affected rules. |
| As a developer, I can retry without losing earlier evidence. | Existing output directories are refused rather than overwritten. |
| As a reviewer, I can detect a changed or accidentally mixed output pair. | The read-only `verify` command checks the bundle digest and report consistency, and reports compilation status separately. |

## Pipeline

```text
CLI inputs + repository snapshot + explicit policy
                        |
          discover and parse source blocks
                        |
     resolve source scope and classify each rule
                        |
      check local references / declared constraints
                        |
       protect required and uncertain instructions
                        |
        select optional blocks within byte budget
                        |
       render and cross-check bundle + JSON report
                        |
            publish pair to a new directory
```

| Module | Responsibility |
| --- | --- |
| `cli.py`, `cli_inputs.py` | Command-line contract and input validation. |
| `paths.py`, `readers.py` | Bounded, local reads; discovery; Markdown blocks and original source positions. |
| `config.py` | Explicit TOML policies bound to source paths and heading paths. |
| `scope.py` | Resolve source scope and apply task and path filters. Checks and budget selection share each rule's classification and effective file list. |
| `checks.py` | Local-reference existence and explicit structured-constraint checks. |
| `selector.py`, `render.py` | Conservative retention, deterministic optional selection, and exact byte rendering. |
| `report.py`, `service.py` | Stable evidence, orchestration, and bundle/report consistency. |
| `verify.py` | Read-only validation of the reported SHA-256 digest and pair consistency. |
| `output.py` | Paired output publication without overwriting existing results. |
| `tools/report_viewer/` | Optional local display of CLI output; not a second compiler. |

## Selection contract

1. Root `AGENTS.md` applies globally; nested `AGENTS.md` applies within its directory subtree. Instruction files use supported `applyTo` patterns.
2. A definitely unrelated source can be excluded. An uncertain parse or scope is retained for review instead of silently treated as irrelevant.
3. A block is required by default. Optional status, supported task types, paths, priority, and structured constraints come only from explicit configuration.
4. Relevant rules are checked before optional budgeting. A warning can protect an optional rule from budget-based removal.
5. The required/protected set is rendered first. If it alone exceeds the budget, it is preserved in full, optional rules are skipped, and the report states `overflow`.
6. Otherwise, optional rules are considered in descending configured priority, with stable source/line/ID tie-breaking. A rule that does not fit is skipped; later smaller rules may still fit. This is a priority-greedy policy, not a claim of globally optimal relevance.
7. The final size is the UTF-8 byte length of the rendered bundle, including its header, source wrappers, and fences.

Source block content is not paraphrased. UTF-8 BOM removal and CRLF/CR-to-LF normalization are recorded; original physical source line ranges and raw input hashes remain in the report.

Reports distinguish `matched_files` (source-scope matches) from `effective_files` (matches after applicable optional path-policy filtering). This avoids presenting a broad source scope as proof that every changed file passed the narrower policy.

Each new report also records `integrity.algorithm: sha256` and `integrity.bundle_sha256`. The `verify` command checks the selected pair without rewriting it. Exit `0` means a consistent pair, even if its separate `compilation_status` is `needs_review` or `overflow`; exit `2` means an invalid or mismatched pair. This is an integrity check, not a signature or independent proof that the source claims, author, or instructions are trustworthy.

## Non-functional requirements and architecture decisions

### NFR 1 — local response time

**Target:** end-to-end CLI p95 at or below **1 second** for the fixed **100-instruction-file, 1 MiB** synthetic workload, using **5 warm-up runs and 30 measured runs** on a documented machine. The workload and measurement definition must stay fixed when comparing versions. A failure is a result to report, not a reason to redefine the target afterward.

**Decision:** a local deterministic pipeline with no model or network round trips. Work is separated into pure parsing, scoping, checking, selection, and rendering stages; their behavior can be tested independently. Bounded input reads and efficient supported-pattern matching reduce avoidable resource risk.

**Alternative considered:** model-based relevance ranking or summarization. It might capture semantics but adds latency, external data handling, nondeterminism, and a separate quality-evaluation requirement. It is outside this MVP.

**Verification:** the performance harness records all measured durations, environment information, and the p95 result. Passing on one machine does not promise the same latency on every platform.

### NFR 2 — reproducibility and traceability

**Target:** for unchanged input bytes, configuration, task, and tool version, **30 repeated builds produce byte-identical bundles and reports**. Every selection decision can be traced to its source path, line range, and stable ID.

**Decision:** stable ordering and deterministic serialization; no timestamps or absolute output paths in compiled artifacts. Source hashes distinguish snapshots. A structured JSON report is produced with the readable bundle, and consistency is checked before publication.

**Alternative considered:** a text-only summary with ad hoc log messages. It is simpler to display, but makes exact replay, omissions, source auditing, and automated verification harder.

**Verification:** byte/hash comparisons across repeated runs and tests with different output directories and Python hash seeds. Reproducibility proves stable behavior, not semantic correctness.

## Safety boundaries and known limitations

- Supported glob syntax is deliberately narrow. Uncertain instruction-file patterns produce reviewable retention; invalid explicit policy is rejected.
- Input file counts and byte sizes are bounded; the changed-files JSON input has a 1 MiB limit. Non-regular file inputs such as FIFOs are rejected. Symlink/junction and unsafe path checks are conservative; a repository containing such entries may be rejected.
- Local references are checked for existence, not truth or completeness. Remote links are not fetched.
- Only explicitly declared structured constraints can produce structured-conflict diagnostics. Arbitrary prose contradictions are not understood.
- The budget counts bytes, not tokens. No tokenizer-specific cost or downstream model-quality guarantee is claimed.
- Inputs should be a stable repository snapshot. This is not a security sandbox for a concurrently malicious filesystem.
- The output directory and its ancestors must also remain unchanged during publication. Existing destinations are checked before the atomic rename, but portable existence checks plus rename do not provide atomic no-clobber protection against another process creating or replacing that destination concurrently.
- Synthetic expected outcomes are regression oracles, not independently collected human relevance labels.

## Evidence ownership

The implementation builds on the existing team prototype; see `PROVENANCE.md`. Actual command outputs and limitations belong in `VALIDATION.md`. Course meetings, contributions, human reviews, and reflections must come from participants and remain separate from generated software evidence.
