# Task-Aware Agent Instruction Compiler: Technical Draft

**Status:** a concise technical draft for the implemented ContextForge 0.2.0 prototype, not the complete CS5351 final submission. The course's approximately 10,000-word report, required format, genuine sprint evidence, individual contributions, reflections, and team biographies still require the group's work. See [course progress](COURSE_PROGRESS.md).

## Abstract

ContextForge addresses a bounded software-engineering problem: preparing task-specific repository instructions without silently discarding essential guidance. It reads supported instruction files, explicit task metadata, and a byte budget, then emits a source-traceable bundle and decision report. Required rules and uncertain applicable content are preserved; optional blocks are selected using declared policies and deterministic priority ordering. The implementation extends an existing team prototype with defensive input handling, additive byte-cost selection, more precise applicability evidence, and independently checkable bundle integrity. Evaluation combines synthetic cases, regression and adversarial tests, reproducibility checks, and a fixed end-to-end performance workload. These measurements assess the compiler's contract, not improvements in downstream language-model coding accuracy. Current outcomes and limitations are recorded in the separate validation evidence rather than inferred from historical reports.

## 1. Introduction

Coding agents need project-specific instructions about tests, architecture, conventions, and restrictions. A repository may contain both global guidance and subsystem-specific rules. Providing every instruction can include unrelated material, while aggressive shortening can remove obligations. Our research question is therefore deliberately narrow: can explicit task and path metadata produce a reproducible, auditable instruction bundle while protecting required and uncertain content?

The target user is a developer preparing an agent task or a reviewer checking the supplied context. The user declares the task category, changed paths, and maximum UTF-8 byte budget. ContextForge does not infer the task from a conversation, edit repository files, execute instructions, or contact a model. Success means satisfying the documented selection and evidence contract; it does not mean that all natural-language instructions are correct.

## 2. Related work and provenance

The main implementation foundation is the team's existing `week4_初版方案/` prototype at repository commit `470a108548e76a38b8802383781712af4f3a3e26`. Its parser, scope model, conservative selector, tests, and offline viewer were reused. [Provenance](PROVENANCE.md) separates inherited material from this delivery's changes. Reuse is explicit: this is not a claim of sole authorship or a new implementation of every component.

[AGENTS.md](https://agents.md/) provides a Markdown-based place for coding-agent guidance and describes precedence for instructions closer to an edited file. ContextForge deliberately **does not emulate every agent's override behavior**. It retains applicable ancestor blocks and can flag conflicting explicitly declared constraints; it does not discard a parent block merely because a nearer file exists.

[GitHub's custom-instruction documentation](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/add-custom-instructions/add-repository-instructions) describes path-specific `.instructions.md` files with `applyTo` glob patterns. ContextForge supports a conservative subset, not every frontmatter field or platform feature. Unsupported or uncertain source metadata is retained for review rather than guessed.

[LLMLingua](https://arxiv.org/abs/2310.05736), by Jiang and colleagues, studies coarse-to-fine prompt compression with budget control and token-level compression. ContextForge instead selects intact source blocks through explicit policies and counts UTF-8 bytes. It neither reproduces LLMLingua's experiments nor claims superior compression or semantic quality. Its contribution is a bounded engineering combination of conservative retention, traceability, and checkable output.

## 3. Method and implementation

Discovery collects supported instruction files from a stable repository snapshot. The reader preserves original physical line references, hashes raw inputs, and records supported encoding/newline normalization. Markdown blocks become stable rule records. Root instructions are global; nested instructions are scoped to their subtree; supported instruction-file patterns define path applicability.

Explicit TOML policies bind to source paths and heading paths. Rules are required by default. Only configured optional blocks can be filtered by task, narrower paths, or budget. The report separates source-level `matched_files` from policy-filtered `effective_files`, making the narrowing visible.

Checks precede budgeting. Missing local references or conflicting declared constraints generate diagnostics; affected optional content can become protected. References outside the permitted local boundary are not followed, and remote links are not fetched. Uncertain parsing or scope does not become a confident exclusion.

The protected set is included first. If it exceeds the budget, the compiler emits an explicit overflow result and preserves its contents. Otherwise, optional candidates are considered by descending priority, with deterministic source/line/ID tie-breaking. Candidates that do not fit are skipped without preventing later smaller candidates from being considered. The policy is greedy, not a globally optimal relevance solver.

The new selector measures each optional block's exact rendered byte cost once and adds it to the running size. The fixed header is counted once. This removes repeated full-prefix rendering during optional selection while retaining the same policy. Sorting and other pipeline stages remain separate costs; the entire compiler is not claimed to be linear. Final rendering is independently cross-checked against the selected IDs and measured size.

The report includes the bundle's SHA-256 digest. A read-only `verify` command checks the pair, while the viewer rejects a mismatched digest, including same-length substitutions. Compilation outcome remains distinct from integrity verification. Existing output directories are refused so reruns cannot silently replace earlier evidence.

## 4. Non-functional requirements and rationale

**Response time:** the target is end-to-end CLI p95 no greater than one second for a fixed 100-instruction-file, 1 MiB workload, using five warm-up and thirty measured runs on a documented machine. Local deterministic processing avoids model/network latency and limits data exposure. Additive byte accounting removes avoidable repeated work. A model-based ranking alternative might capture semantics, but requires a different latency, privacy, and correctness contract.

**Reproducibility and traceability:** thirty repeated builds of unchanged inputs, configuration, task, and tool version must produce byte-identical artifacts, with every decision traceable to its source. Stable sorting, deterministic serialization, raw-input hashes, and source line records support this requirement. A text-only summary would be simpler but less suitable for auditing omissions and comparing runs. Stable output does not establish semantic truth.

Input limits, regular-file checks, and conservative path validation support defensive operation. They are not a claim of protection against every malicious or concurrently changing filesystem.

## 5. Evaluation design and current evidence

[Validation](VALIDATION.md) is the authoritative record of actual results, environment, commands, and failures. This draft intentionally does not transplant the existing prototype's historical pass counts or timings into the new delivery.

Functional evaluation uses explicit synthetic expectations covering task/path selection, required overflow, uncertain metadata, reference checks, declared conflicts, Unicode normalization, and output protection. Automated tests compare reported selections and bytes with emitted artifacts. Negative cases include malformed inputs, unsafe paths, unsupported policy, and inconsistent output pairs.

Two simple comparison methods provide context: including all discovered instructions and selecting by path alone. Differences in bundle size show the effect of explicit policy; smaller output by itself is not evidence of improved relevance. The optimized selector must also agree with the original full-rendering policy on equivalent inputs, so speed improvements cannot conceal semantic changes.

Performance measurements include process startup, input handling, compilation, and publication. Raw durations and workload size must accompany p95. Reproducibility checks compare actual bytes across repeated builds, output locations, and hash seeds. Packaging and browser checks are separate from Python test success. An inactive CI template is not evidence of a successful CI run.

## 6. Limitations, ethics, and conclusion

Synthetic cases are regression oracles, not independently collected human relevance judgments. No downstream agent experiment establishes better coding accuracy or lower model cost. Bytes are not tokens. Arbitrary prose contradictions, all platform precedence rules, and semantic importance remain outside scope. Human-labelled evaluation should use a fixed protocol and report disagreement and negative outcomes.

A SHA-256 digest detects changed or accidentally mixed artifacts, but anyone who can replace both files can produce a matching pair. It does not authenticate authorship or prove source claims. The compiler assumes a stable snapshot; it is not a sandbox for hostile concurrent mutation.

Development evidence must describe actual actions. AI-assisted implementation does not establish six students' contributions, meetings, approvals, or hours. Those records and final reflection require real participants and must not be simulated.

ContextForge delivers a locally testable instruction-selection prototype with explicit uncertainty, traceable decisions, reproducible output, and a reviewable improvement over the inherited implementation. Completing the course project still requires human evaluation, genuine iterative teamwork, and a final report grounded in that evidence.

## 7. Follow-up delivery (October 2026)

A solo engineering follow-up by Zheng Shitao (AI-assisted, GLM 5.3 Flash)
extended the 0.2.0 delivery on `feature/cloudwallker-contextforge-followup`
without changing the selection contract or product source:

- **Windows validation.** The full acceptance run (14/14 checks) and suite
  now have current Windows 11 results (CPython 3.12.12): 346 passed, 6
  skipped with recorded reasons, p95 722.018 ms on the fixed workload, and
  byte-identical 35-run determinism. One test-infrastructure defect found on
  this platform (localized `mklink` output decoded with the wrong codec in a
  test helper) was fixed in the test only. See
  [validation](VALIDATION.md) for both environments side by side.
- **Real-repository cases.** Twelve frozen cases embed verbatim instruction
  files from three pinned public repositories (next.js, jaeger, uv;
  permissive licenses), with tasks and changed paths taken from real commits
  of each repository and every local reference target preserved. On these
  inputs ContextForge equals the path-only baseline (no source repository
  declares optional policies) and renders 13.5% fewer bytes than including
  every discovered instruction file; the reduction is a property of these
  snapshots, not a token, cost, or quality claim.
- **Cross-platform CI configuration.** A workflow adapted from the retained
  template runs per-OS functional compatibility (pytest, evaluation without
  the performance contract, wheel install and demo) on ubuntu, windows and
  macos; the p95 contract stays gated to the designated reference
  environment. It is statically checked and not yet executed on GitHub.
- **Inherited vs new.** Parser, scope model, selector, verifier, viewer and
  all 0.2.0 product code are inherited unchanged (section 2). New in this
  follow-up: one test-infrastructure fix, the CI workflow, the real-case
  corpus and builder, demonstration reruns (normal, intact overflow,
  mismatched copy), and documentation updates. No member materials,
  prototype history, or historical results were rewritten.
