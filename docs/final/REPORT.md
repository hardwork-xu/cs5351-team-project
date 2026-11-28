# ContextForge: Conservative, Traceable Compilation of Repository Instructions for Coding Tasks

**CS5351 Software Engineering - final technical manuscript**

**Team members:** 72610767, 72610903, 72610270, 72610374, 72610560, and 72610640. The repository identifies 72610767 as team leader. The repository uses the six approved student IDs. The private course cover also needs official names and the confirmed team name. This manuscript consolidates technical material and documented repository evidence. Individual biographies, reflections, contribution weights, and missing meeting records remain participant-owned material; their absence is recorded in [TEAM_INPUTS.md](TEAM_INPUTS.md).

**Evidence boundary:** historical measurements below retain their dates and environments. The final integration rerun is recorded separately in [FINAL_VALIDATION.md](../../contextforge/docs/FINAL_VALIDATION.md). A prepared protocol is not an executed human study, a repository contribution is not evidence of every planned activity, and this manuscript does not invent either.

## Abstract

Coding assistants consume repository instructions that vary in scope, importance, and reliability. Loading every instruction can include irrelevant material, whereas aggressive compression can discard obligations. ContextForge addresses this problem through conservative compilation of task metadata and existing instruction files. It discovers supported Markdown sources, preserves source locations, checks local references and declared constraints, and selects intact optional blocks within a UTF-8 byte budget. Required and uncertain applicable content survives budget pressure, with overflow reported explicitly. A deterministic report explains every decision and binds the result to its generated bundle. Evaluation combines regression tests, synthetic comparisons, pinned real-repository cases, performance measurements, reproducibility checks, and packaging verification. Historical measurements meet the declared latency target on two reference environments; real-case selection matches the path-only baseline. These findings support the implemented contract, without demonstrating improved downstream coding quality. The project contributes a bounded, auditable workflow and documents remaining human evaluation and team-process evidence requirements.

**Index terms:** software engineering tools; coding agents; repository instructions; conservative analysis; requirements traceability; reproducible evaluation.

## 1. Introduction

### 1.1 Developer workflow and observable problem

A coding assistant operates inside a software project with conventions that are rarely contained in the immediate change request. A maintainer may require a particular test command, forbid changes to generated files, explain an architectural boundary, or identify additional checks for authentication code. Such requirements can be distributed across root instructions, subsystem instructions, and path-specific guidance. A request to repair one authentication function does not make documentation guidance for an unrelated interface equally relevant, but it also does not cancel repository-wide safety obligations. Preparing an appropriate instruction context is therefore a practical development task in its own right.

The observable difficulty is not simply that a repository contains too many characters. It is that a developer needs to decide which instructions apply, preserve the obligations that matter, and explain any exclusion. Manual copying has weak provenance: after text is pasted into a prompt, a reviewer may no longer know its source, whether the source changed, or whether an omitted rule was deliberately excluded. Loading every discovered source avoids some omissions but can include unrelated subsystem rules. A summarizer can produce a compact output while silently weakening a mandatory instruction. These are distinct failure modes, and measuring only output length would obscure their differences.

ContextForge takes the position that the first useful tool should offer a narrow, inspectable contract. A developer supplies a task category, changed-file paths, a repository snapshot, and a byte budget. The tool reads supported instructions, retains explicit source references, applies documented scope rules, and emits a bundle with a machine-readable explanation. It does not attempt to decide whether an arbitrary natural-language rule is sensible. It also does not implement an autonomous coding agent. It prepares and audits context before the coding activity, enabling a human or a later integration to make an informed decision about what to supply.

This framing matters to the course objective. The product serves developers carrying out a technical task; it is not an application for an unrelated consumer workflow. Its engineering challenge combines input interpretation, conservative decision making, reproducibility, safety boundaries, and evaluation. A successful prototype can be assessed through concrete examples and negative tests even when no external language-model service is available. The absence of a model dependency also makes classroom demonstrations repeatable and separates compiler behavior from changing model behavior.

### 1.2 Research questions and intended contribution

The main question is whether explicit task and scope information can support a deterministic instruction-selection workflow without silently losing protected content. Three supporting questions make the investigation testable. First, can the implementation distinguish definite irrelevance from uncertainty and preserve the latter? Second, can it account for the exact rendered size while explaining both included and excluded blocks? Third, can its behavior be reproduced and checked independently from a saved pair of artifacts? These questions lead to acceptance conditions that can fail visibly, rather than to a broad claim that artificial intelligence becomes better at programming.

The implemented contribution is the combination of conservative retention, explicit optional policies, exact byte budgeting, and source-based decision evidence. A second contribution is a compatible optimization of the optional-selection kernel: precomputing each rendered block's byte cost avoids repeatedly rendering the entire growing bundle. A third is the engineering of verifiable artifacts and a bounded evaluation workflow. None of these claims implies invention of repository instructions, path matching, Markdown parsing, cryptographic hashing, or greedy algorithms. The project reuses libraries and an existing team prototype, with provenance recorded separately.

The expected value is reviewability. When a rule is absent, the report should show whether its source was out of scope, its explicit optional policy filtered it, or the remaining budget could not accommodate it. When the tool is uncertain, it should expose that uncertainty and keep the associated content. When required content exceeds the requested size, it should report overflow while preserving obligations. These behaviors make trade-offs visible to a developer who can change the task specification or policy, rather than allowing a compression target to silently override correctness.

### 1.3 Scope and report structure

The supported input formats are root and nested `AGENTS.md` files and supported `.instructions.md` files under `.github/instructions/`. The configuration is explicit TOML, and task categories are a small enumerated set. The budget is measured in rendered UTF-8 bytes, including wrappers. The application does not execute source commands, modify analyzed code, fetch referenced web pages, summarize prose, train a model, or claim universal compatibility with every agent's precedence rules. Its filesystem defenses assume stable inputs and a private output destination during execution.

The remainder of this manuscript connects the problem to related approaches, defines the data model and requirements, explains the architecture and algorithms, and reports measured evidence. It also discusses the documented software process, technical debt, and the limits of the available team records. The final sections distinguish what the technical results establish from what still requires human participation. This separation is necessary because a course evaluates both a functioning prototype and the process by which a team developed and evaluated it.

## 2. Related Work and Positioning

### 2.1 Repository instruction formats

The AGENTS.md project defines a predictable Markdown location for coding-agent guidance and supports nested instructions with more local scope. GitHub documents repository-wide, path-specific, and agent instruction mechanisms; path-specific files use `applyTo` metadata, while agent-specific behavior depends on the product. These mechanisms establish that collecting instructions or matching them to paths is existing functionality. ContextForge uses a conservative subset and keeps applicable ancestor content rather than claiming to reproduce every precedence rule. Its added emphasis is the auditable treatment of protected content under a declared byte budget. [AGENTS.md documentation](https://agents.md/), [GitHub repository custom instructions](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/add-custom-instructions/add-repository-instructions).

An important consequence follows for evaluation. A fair comparison cannot describe path-only selection as an incapable straw baseline. When a repository supplies no optional policy, preserving every applicable block is exactly the expected conservative behavior. In that setting ContextForge may match a path-only baseline, and that equality should be reported. Evidence of additional benefit must come from cases that actually contain explicit optional task or path policies, from clearer diagnostics, or from improved auditability. A tool that produces the same text may still expose useful provenance, but that requires its own usability evidence.

The chosen source formats also constrain compatibility. A user may already rely on an agent that automatically loads instructions, interprets additional frontmatter, or applies a different override policy. Adding a generated bundle to that agent without controlling the original loading path could duplicate context. The current prototype therefore evaluates standalone bundle construction. A future integration would need to show precisely where the bundle enters the agent, which original sources are suppressed, and whether the resulting behavior still honors the repository's intended instruction precedence.

### 2.2 Prompt compression

LLMLingua studies coarse-to-fine prompt compression using budget control and token-level iterative compression. It evaluates downstream language-model tasks, whereas ContextForge selects intact source blocks through declared policies and counts bytes. This project does not reproduce LLMLingua's experiments or compare accuracy with that system. The relationship identifies an alternative design space: learned compression can target semantic efficiency, while the present prototype prioritizes simple source preservation and deterministic explanations. [H. Jiang et al., LLMLingua](https://arxiv.org/abs/2310.05736).

This distinction changes the unit of analysis. Token-level compression can modify the internal wording of an instruction, so its evaluation must examine the consequences of that rewriting. ContextForge's principal unit is a parser block. It can omit an eligible optional block, but it does not paraphrase the retained block. This simplifies provenance and makes line-level inspection possible. It also creates a limitation: a long block can contain both required and irrelevant sentences. Preserving the entire block may be conservative yet inefficient. The human-review pilot explicitly preserves this mixed-content issue instead of pretending every block is semantically uniform.

### 2.3 Baselines selected for this project

Two structural baselines are implemented on the same parsed inputs. The all-source baseline includes every discovered instruction block. The path-only baseline excludes sources that are definitely outside the supplied changed-file scope, but does not apply the compiler's optional task or budget policy. These baselines are small enough to inspect and isolate the contribution of task-aware policy. They are not emulations of proprietary assistants, and they do not establish comparative performance against a commercial tool.

Using shared parsing controls one source of experimental variation. If each method had a different parser, a size difference might come from losing text or splitting blocks differently rather than from selection. Shared parsing does not make the comparison independent in every respect: a shared parser defect could affect all methods. For this reason the test suite also checks parsing, source positions, byte preservation, and output integrity separately. The comparison is a targeted engineering experiment with explicit dependencies, rather than a comprehensive benchmark of instruction systems.

### 2.4 Reuse and attribution

The active implementation under `contextforge/` extends the team's earlier `week4_初版方案/` prototype. The provenance record identifies the earlier repository commit and describes which modules and tests were inherited. Parser, scope model, conservative selector, and viewer foundations were reused; later work hardened input handling, optimized selection accounting, restored complete demo inputs, bound report and bundle integrity, and improved evaluation evidence. The project therefore presents an evolution of a team artifact, not an independent implementation by one student.

Third-party real-case instruction text is also reused material. The frozen corpus includes sources from Next.js, Jaeger, and uv, with pinned commits, file hashes, license copies, and the applicable NOTICE file. Those upstream maintainers are not course-team contributors, and the team does not claim authorship of their instructions. Including provenance and license material is part of making the benchmark reproducible. It allows a reader to distinguish synthetic policy examples created for this project from verbatim external instructions used to explore realistic source scope.

## 3. Preliminaries and Terminology

### 3.1 Repository snapshot and task specification

A repository snapshot is the set of source bytes and relative paths observed during one compilation. The implementation expects those bytes and the relevant filesystem structure to remain stable throughout the run. The term does not imply that the tool creates a version-control checkout or locks the filesystem. For a reliable experiment, the operator should provide a fixed checkout and avoid concurrent modifications. Raw source hashes in the report identify what was read, but cannot prevent a malicious process from changing files during discovery and reading.

A task specification contains a task type, changed-file paths, budget, and budget unit. Supported task types are `feature`, `fix`, `refactor`, `test`, and `docs`. Paths are repository-relative and normalized for consistent comparison. The command line accepts repeated changed paths or a JSON array from a file. A changed path can describe an intended modification; the tool's selection logic should not infer the developer's unstated plan from conversation history. Explicit metadata is less convenient than free-form inference, but it makes the experiment repeatable and the policy inspectable.

The budget is a non-negative number of UTF-8 bytes. Counting bytes gives an exact, model-independent quantity, including non-ASCII text and the source wrappers inserted by the renderer. It does not estimate the number of tokens consumed by a particular model. Different tokenizers can encode the same characters differently, and system instructions or duplicated context can dominate the final prompt. A reported reduction in bundle bytes must therefore remain a statement about the generated artifact, not a claim about price, latency, or model quality.

### 3.2 Source blocks and provenance

A rule is an intact parser block with an identifier, source reference, heading path, text, source kind, scope metadata, and parsing state. A source reference records a repository-relative path and one-based physical line range. Heading paths permit explicit configuration to identify a logical block without embedding its full content in the policy file. Stable identifiers connect the parser result, selection decision, output bundle, and evaluation labels. These identifiers are not a substitute for source hashes: they serve different traceability purposes.

The reader records original bytes separately from normalized text. UTF-8 byte-order marks and line-ending normalization can affect parsing and rendering while still allowing the report to identify the exact original file. CRLF and CR line endings are normalized to LF for consistent processing. Raw hashes are computed from the input bytes, so a reader can detect source drift even when normalized text looks the same. Original physical line references remain important when a maintainer opens the source in an editor to investigate a decision.

Block granularity has consequences for both safety and measurement. If a block contains a mandatory rule and several optional suggestions, treating the whole block as optional would risk losing the mandatory rule. The default therefore treats applicable content as required unless a configuration explicitly opts a block into optional handling. A maintainer who wants finer selection should first structure the source into independently meaningful blocks and review the resulting policy. Automatically splitting arbitrary prose into obligations is outside the implemented contract.

### 3.3 Scope, eligibility, and decision states

Scope asks whether a source applies to the changed paths. The implementation uses three states: matched, not matched, and unknown. Matched means a supported interpretation identifies at least one relevant path or a global source. Not matched means the supported interpretation confidently excludes the source. Unknown captures uncertainty, such as unsupported source metadata or insufficient changed-file information. This three-valued model prevents a parser limitation from being silently treated as evidence of irrelevance.

Eligibility adds explicit policy information after source scope is resolved. A required rule remains protected. An optional rule may have task and narrower path conditions. The report distinguishes source-level matched files from the effective files remaining after optional policy filtering. Without that distinction, a report could show a broad source match while hiding that the optional policy applied only to a subset. That would make its explanation misleading even if the final selected text happened to be correct.

Final decisions include required inclusion, optional inclusion, optional exclusion, out-of-scope exclusion, and needs-review retention. An included flag and reason codes accompany these states. The needs-review state is not an error that permits removal; it represents content preserved because the compiler cannot justify a confident exclusion. The application also derives an overall status such as `ok`, `needs_review`, or `overflow`. A successful process exit alone should never replace inspection of these semantic states.

### 3.4 Explicit policy and constraints

The optional `.contextforge.toml` file specifies a supported schema and rule overrides. An override binds to a source and heading path, then may declare optional status, allowed task types, narrower paths, priority, and structured constraints. Unknown configuration fields are rejected so that a misspelled safety-relevant setting does not silently do nothing. Filtering fields require explicit optional status. Priority is a bounded integer, and booleans are not accepted as integers merely because Python's type hierarchy would otherwise permit them.

Structured constraints represent declared key-value expectations. The checker can identify incompatible declared values under the implemented applicability rules. It does not extract arbitrary logical propositions from prose. A sentence saying that a function should be fast and another saying that security matters are not automatically a formal contradiction. Restricting the conflict model keeps its meaning explainable and testable. The limitation must be understood before a developer interprets an absence of conflict warnings as approval of all natural-language content.

### 3.5 Integrity and reproducibility

Integrity concerns whether a saved report and bundle remain a consistent pair. The report records a SHA-256 digest of the bundle and information that can be checked against it, including byte count and included rule identifiers. The verifier is read-only and rejects a changed bundle or inconsistent metadata. A matching pair can still report overflow because integrity and compilation outcome are separate questions. This distinction is especially useful when artifacts are copied for a demonstration or attached to a review.

Reproducibility concerns whether unchanged inputs and tool version produce the same bytes across repeated executions. It requires stable ordering, deterministic rendering, and the absence of volatile fields such as timestamps or absolute output paths in compiled artifacts. A cryptographic digest is a convenient way to compare bytes, but the digest itself does not create reproducibility. Nor does reproducibility establish semantic truth: the same incorrect decision can be reproduced perfectly. Both properties are useful, and both require interpretation within their proper boundaries.

## 4. Requirements and Acceptance Contract

### 4.1 Stakeholders and user stories

The immediate user is a developer preparing a bounded coding task. That developer needs a command that can be repeated without changing the repository, an output that can be inspected before use, and a clear response when the requested budget is too small. The reviewer is a second stakeholder: they need to see how the bundle was constructed and whether omitted content was explicitly optional or definitely unrelated. A project maintainer supplies policy and cares about preserving mandatory conventions. The course assessor needs evidence connecting requirements, implementation, tests, and actual team activity.

These stakeholders suggest several user stories. A developer can specify a task and changed paths without writing a custom program. A maintainer can keep required content protected and mark selected blocks optional. A reviewer can trace a decision to a source location and reason. A developer can retry with a fresh output name without overwriting earlier evidence. A reviewer receiving two files can check that they belong together. Each story has an observable acceptance condition, making it possible to demonstrate both successful and rejected use.

The most important negative acceptance condition is preservation under pressure. If required content exceeds the budget, an implementation that returns a short bundle by dropping a required rule violates the contract. The correct response is an overflow result with required content intact. Similarly, unsupported source scope should not be converted into definite exclusion, and a malformed explicit configuration should not be guessed into a usable policy. These cases distinguish conservative correctness from merely producing a file under all circumstances.

### 4.2 Functional requirements

Discovery must locate supported instruction sources within the configured repository boundary, apply documented exclusions, and enforce resource limits. Parsing must preserve source references and distinguish recoverable uncertainty from fatal read failures. Configuration must validate types, fields, paths, and bindings. Scope resolution must evaluate supported patterns deterministically and expose uncertainty. Checks must inspect relevant local references and declared constraints before optional budgeting. Selection must preserve the protected set, apply a stable optional ordering, and report the reason for each decision.

Rendering must account for the exact bytes written, including headers and fences. Reporting must retain selection and diagnostic information in a stable structure. Publication must create the bundle and report together in a new destination and refuse ordinary overwriting. Verification must reject inconsistent pairs without modifying them. The optional viewer must treat imported content as data and make the compiler's decisions easier to inspect. These requirements form a pipeline, so testing isolated modules is necessary but insufficient: end-to-end tests must verify that the contracts remain consistent when the stages are combined.

### 4.3 Non-functional requirement: response time

The declared latency target is an end-to-end CLI p95 of at most one second on a fixed workload of 100 instruction files containing exactly one MiB of raw instruction text. Five warm-up runs precede thirty measured runs. Measurement includes process startup, reading, compilation, publication, and exit. The environment and raw durations accompany the result. Fixing the corpus and threshold before measurement prevents a favorable-looking result obtained by reducing the input after observing a failure.

The architectural response is a local deterministic pipeline with no model or network round trips. Stages have explicit inputs and outputs, allowing performance investigation without mixing in external service latency. Bounded reads and supported-pattern matching reduce avoidable resource risks. Additive rendered-size accounting removes repeated work in the selector while preserving its policy. The requirement is tied to a documented reference environment; compatibility jobs on shared CI runners do not assert that every host must satisfy the same timing threshold.

### 4.4 Non-functional requirement: reproducibility and traceability

The second declared requirement is byte-identical bundles and reports across thirty repeated builds with unchanged source bytes, task, configuration, and tool version. Every decision should be traceable to a source path, line range, stable identifier, and reason. Stable ordering, deterministic serialization, source hashes, and explicit decision records address this requirement. Tests vary output paths and Python hash seeds so that accidental dependency on those values can be detected rather than hidden by repeated runs in an identical directory.

Traceability includes exclusions as well as inclusions. A report that lists only emitted blocks cannot explain whether an absent source was ignored, unreadable, or intentionally excluded. The real-case builder therefore asserts the full set of non-expected instruction sources, rather than confirming only a few expected matches. This is an example of a quality requirement shaping the evaluation design: completeness of exclusion evidence matters even when output text and aggregate byte counts are unchanged.

### 4.5 Operational and evidence constraints

The installed compiler runs without network access or model credentials. Installing dependencies and building in a clean environment may require downloads, which are separate operations. Paths are local and bounded, input sizes are capped, and non-regular files are rejected. The application is not a sandbox against hostile concurrent filesystem mutation. Both input and output ancestors must remain stable during a run; ordinary existence checks and rename behavior do not create a portable atomic no-clobber guarantee against a racing process.

Evidence constraints are equally concrete. Synthetic expected outcomes are not human relevance labels. A generated review form is not an answered form. A recorded contributor name is not proof of a number of work hours. A passing local test is not a successful remote CI run. The repository keeps these distinctions because the project is assessed on engineering process as well as software output. The remaining team-owned evidence is listed explicitly rather than inferred from implementation activity.

## 5. Architecture and Design Rationale

### 5.1 Pipeline and module boundaries

The command-line layer validates user-facing arguments and constructs the task specification. The path and reader layers discover bounded local sources and turn them into rule records. Configuration binds explicit policy to those records. Scope resolution identifies source applicability and narrower optional conditions. The checker produces diagnostics and protected conditions. The selector chooses blocks, the renderer creates the Markdown bundle, and the report builder serializes evidence. The service layer orchestrates these steps and cross-checks the final artifacts before publication.

The boundaries are intentionally narrower than the whole application. A reader should not decide that a block is optional merely because it looks unimportant, and a renderer should not silently change selection to fit a budget. A verifier should not rerun compilation and pretend the resulting new pair validates the old pair. Separating these responsibilities reduces hidden coupling and allows unit tests to target a failure precisely. It also gives team members reviewable modules with explicit interfaces, even though the actual history does not prove that every proposed work package had a formally confirmed owner.

The data model provides immutable records for many stage outputs. This makes the flow easier to inspect: a scoped rule is a rule plus scope and policy evidence, and a decision is a rule plus a final state and reasons. The report need not reverse-engineer the selector's intent from the emitted text. Conversely, end-to-end consistency checks prevent the structured explanation from drifting away from the actual bundle. The architecture thus treats explanation as part of the output contract rather than as optional logging added afterward.

### 5.2 Conservative defaults versus aggressive filtering

An aggressive design might infer relevance scores from instruction text and keep only the highest-scoring fragments. That could reduce size more often, but its failures would be harder to audit and it would require a labeled semantic evaluation. ContextForge instead defaults applicable blocks to required and allows filtering only when the maintainer explicitly marks a block optional. This places responsibility for weakening retention on a visible configuration change. It also explains why some realistic cases show no difference from path-only filtering.

The cost of this choice is potential over-retention. Unknown scope, ambiguous parsing, and warning-affected content can expand a bundle beyond what a semantic expert would choose. The tool reports this behavior rather than concealing it. A developer can improve source structure or supply a reviewed optional policy, but cannot expect an arbitrary tight budget to force safe compression. The design favors a predictable error mode: it may retain extra content, but it does not claim certainty it does not have.

### 5.3 Explicit configuration versus source modification

Keeping policy in a separate TOML file avoids requiring upstream instruction files to adopt a new syntax. The source remains readable to existing agents and maintainers, while the compiler's optionality and priority decisions are reviewable in one place. Binding to source and heading path makes the policy understandable, but introduces a maintenance concern when headings move or become ambiguous. Configuration validation and tests must catch invalid bindings; a missing target must not quietly broaden or weaken the policy.

The design also distinguishes uncertain source metadata from invalid explicit policy. Source files may contain formats the compiler does not fully understand, so uncertainty can justify retention and review. The operator's configuration is the direct mechanism for authorizing omissions; an unsupported pattern or unknown field there should be rejected. Treating both situations identically would either make the compiler unnecessarily unusable on external files or allow unsafe guessing in a safety-relevant configuration.

### 5.4 Structured artifacts versus console-only output

A console summary is useful during a run but insufficient as the only evidence. Output can be truncated, copied without context, or disconnected from the bundle it describes. A stable JSON report supports automated checking, a local viewer, regression comparison, and later human analysis. The Markdown bundle remains readable without special software. Producing both files together gives different consumers appropriate representations while preserving a common set of selected identifiers and byte counts.

The digest binding addresses a common operational mistake: selecting a report from one run and a bundle from another. Same-length substitutions also need detection because a byte count alone cannot distinguish them. SHA-256 serves this integrity purpose without introducing signing infrastructure. Its limitation is explicit: anyone able to replace both files can construct a matching pair. Authenticating authorship or approval would require a separate trust mechanism, which is not part of this prototype.

### 5.5 Offline viewer and accessibility of evidence

The viewer is a local presentation layer for saved artifacts, not a second implementation of the compiler. It lets a reviewer inspect summary information, warnings, and individual decisions, with filtering and search. Both files must be selected for pair verification. Imported text is displayed as data rather than executed as HTML. That property is necessary because repository instructions can contain code fences or markup that should remain visible source content during review.

A graphical view lowers the effort of inspecting a long JSON file, but visual polish does not prove correctness. Browser checks therefore cover valid pairs, invalid structures, required overflow, and same-length tampering, in addition to filtering and clearing. Historical browser evidence is identified as historical and is not silently reused as a new test of later viewer changes. If the interface changes, the affected interactions must be rerun and the evidence updated.

## 6. Algorithms and Implementation

### 6.1 Bounded discovery and parsing

Discovery begins at a validated repository root and searches supported locations while excluding documented development directories. Input limits protect against unexpectedly large repositories or instruction files. The reader checks file type and path components before reading. Symlinks, junctions, FIFOs, and other unusual objects require conservative handling because an apparent local file can otherwise redirect reads or block execution. These defenses are static checks; the stable-snapshot assumption remains necessary during the whole operation.

Parsing converts supported Markdown into source blocks while preserving provenance. The parser must handle nested headings, fences, empty content, Unicode, and line-ending differences consistently. Malformed or unsupported frontmatter can yield a reviewable conservative state rather than a confident scope exclusion. Errors that prevent a safe read remain fatal. The distinction is purposeful: uncertainty about interpretation can be retained, but an unsafe input operation must not be disguised as a successful partial read.

The original team upload exposed an end-to-end fixture problem: demo instruction inputs were missing, and seven tests failed. Restoring explicitly synthetic demo sources fixed the test environment without claiming those files came from a real repository. This incident illustrates why a packaged example must include every input it needs. Tests that pass only on a developer's working tree do not demonstrate that a reviewer can reproduce the project from a clean checkout.

### 6.2 Scope matching and uncertainty propagation

Root instructions are global. Nested AGENTS files apply to their directory subtree. Supported instruction-file patterns identify matching changed paths. The pattern language is deliberately bounded rather than delegated to an unrestricted interpretation of every glob extension. Unsupported source syntax becomes unknown where appropriate. Invalid explicit configuration patterns fail validation. Matching code avoids the uncontrolled recursive behavior that can arise from poorly chosen pattern implementations on adversarial inputs.

An empty changed-file list deserves special attention. It can mean that the operator has not supplied enough information, not that no rule applies. Path-dependent rules therefore cannot simply be excluded. Unknown scope propagates into protected retention and the report. This behavior makes an incomplete task specification visible and avoids a deceptively short bundle created by treating missing input as a negative match.

Source scope and optional policy are evaluated separately. Suppose a source applies to Python files generally but an optional block is configured only for an authentication subtree. The source may match several changed files, while the block's effective files contain only the authentication file. Recording both sets allows a reviewer to understand the narrowing. It also prevents later diagnostic code from treating a broad source match as evidence that a specific optional constraint applies everywhere.

### 6.3 Checks before budgeting

Relevant instructions are checked before optional selection. Local reference checks can identify a referenced file that does not exist within the allowed boundary. Structured constraints can identify incompatible declared values under applicable scope. Diagnostics contain codes, severities, source references, rule identifiers, and explanatory details. Stable sorting keeps their order deterministic. Remote references are not fetched, and existence checking does not establish that the referenced content is correct.

Performing checks before budgeting avoids a circular result. If an optional block contains a problematic reference, discarding it early could hide the warning that should protect it for review. The checker can therefore promote affected optional content into the protected set. This makes the report useful as an audit trail even when the content cannot fit the original size target. A smaller bundle is not allowed to conceal evidence that the compiler cannot confidently interpret its instructions.

### 6.4 Protected selection and overflow

Let P denote the set of eligible protected blocks, O the eligible optional candidates, and B the requested byte budget. The renderer defines H as the fixed header cost and c(r) as the exact rendered byte contribution of block r. The protected size is H plus the sum of c(r) over P. If that size exceeds B, all protected blocks remain included, optional candidates are skipped, and the report records overflow. The overflow quantity is the amount by which the emitted bundle exceeds the requested budget.

Otherwise, optional candidates are ordered by descending priority and deterministic tie-breakers based on source, line, and identifier. The algorithm scans the ordered candidates. If adding a candidate fits, it is selected and the running total increases by its rendered cost. If it does not fit, the candidate is excluded and scanning continues. Continuing matters: a later smaller block may fit even when an earlier larger block does not. Stopping at the first non-fitting block would implement a different policy and unnecessarily waste available space.

This is a priority-greedy policy, not a globally optimal knapsack solver and not a learned relevance optimizer. Priority expresses a declared ordering, so the algorithm is predictable and easy to explain. A global optimizer could select a different combination, but would require an agreed value function and evaluation of the resulting trade-offs. The present contract intentionally avoids implying that the numeric priority represents a calibrated semantic utility.

### 6.5 Additive byte accounting

The earlier selection approach repeatedly rendered each tentative whole bundle to determine whether another candidate would fit. For many optional blocks, most of that rendering work was repeated. The optimized selector calculates each block's exact rendered byte contribution and adds it to the current total. The fixed header is counted once. The optimization preserves the same ordering and acceptance condition, so it changes accounting cost without intentionally changing selection semantics.

Exactness is essential because source wrappers, Unicode encoding, and code fences contribute bytes. Counting only the raw instruction text would underestimate the final bundle. The renderer and selector must agree about separators and wrapper construction. Independent tests compare actual rendered bytes, selected identifiers, and a reference implementation using the original full-rendering policy. The benchmark separately checks equality outside the timed interval, so a faster incorrect selection cannot be accepted as a performance improvement.

The kernel optimization does not make the entire application linear. Sorting optional candidates, reading files, parsing Markdown, matching patterns, and writing outputs have their own costs. The report therefore distinguishes selection-kernel timings from whole-CLI latency. That separation avoids exaggerating a local microbenchmark into a system-level speedup. It also helps future maintainers identify whether further optimization should target the selector or another stage.

### 6.6 Rendering, report consistency, and publication

Rendering preserves the retained block text subject to documented normalization and adds source wrappers. The report records the final byte count, budget, required-content size, overflow, decisions, diagnostics, and source metadata. Before publication, the service checks that the reported selection corresponds to the emitted bundle. These checks are a defense against integration mistakes between selection and reporting, not an independent proof of every upstream decision.

Publication writes a pair to a new output directory. Ordinary existing destinations are refused, protecting earlier evidence from accidental overwriting. Operators should use a fresh name for each run, including demos and evaluation. The documented concurrency limitation remains: portable checking and renaming do not guarantee exclusive no-clobber behavior against a hostile process racing to create or replace the destination. A private, stable output location is therefore part of the operational contract.

The verifier validates report structure, byte arithmetic, states, included identifiers, status derivation, digest, and bundle consistency. It returns success for an intact pair while separately reporting the original compilation status. A valid overflow pair is still overflow. Invalid input or mismatch yields a nonzero result and does not rewrite the files. This behavior enables a meaningful tamper demonstration: modify an independent bundle copy, observe rejection, and then reverify the untouched original pair.

### 6.7 Collecting supplied review responses

Final integration adds `tools/collect_human_review.py` to bridge the prepared packet and later real responses. It regenerates the expected packet from frozen sources and compares the supplied packet, including its identifiers and fingerprint. Each response must contain every case and block exactly once, an allowed four-category label and non-placeholder reason, a distinct reviewer alias, completion date and time-zone offset, and an explicit declaration of no prior outcome or answer exposure. Invalid, incomplete, ambiguous, oversized, or unsafe-path inputs fail before publication.

The collector preserves the original response bytes and their hashes in a new directory. It reports exact four-category agreement, category counts, and every disagreement with both reasons. If any label differs, it produces a disagreement result and withholds the evaluation-label export. Only complete agreement permits `labels.json`, which exports required and irrelevant identifiers for the existing evaluation interface. Useful and uncertain responses remain in the originals and counts; they are not converted into irrelevant labels. The metadata says `unverified_supplied_labels` because format checks cannot authenticate human identity or actual independence.

This implementation completes response-processing software, not data collection. Its agreement ratio is descriptive over case-block decisions, with repeated source material across tasks. It neither measures correctness nor treats agreement as expert adjudication. The strict all-agreement export rule prevents an automated tool from silently settling disagreements; participants can retain dissent and provide a separately documented resolution process before any later export policy is adopted.

### 6.8 Reproducible source packaging

The final source-packaging tool, `tools/package_submission.py`, builds an allowlisted archive with a fixed member order, fixed archive timestamps, and content hashes. It includes the active implementation, tests, fixtures, documented evidence, required licenses, and maintained course documents while excluding environments, runtime caches, Git history, private configuration patterns, and development-process directories. Required inputs, regular-file boundaries, resource limits, and case-colliding paths are checked before packaging. A source package is built from a stable checkout, and its integrity can be verified independently.

Deterministic packaging makes delivery auditable: equivalent allowed bytes should produce the same archive bytes, and the manifest identifies its contents. It does not certify privacy or academic completion. Human review still checks whether an allowed document contains personal information, whether the course report has participant-owned sections, and whether the tested source state matches the delivered one. This keeps the packager's technical guarantee precise rather than treating an archive as proof that every course requirement has been satisfied.

### 6.9 Removing redundant reader work

The final integration profiling identified avoidable repeated Markdown parsing in the reader. One full parse collected reference definitions, and another split the same AGENTS text into heading blocks. The optimized reader reuses tokens when both passes would consume the identical input. For text without a literal opening square bracket, CommonMark cannot produce a reference definition, so the reference-only parse is omitted. This is a necessary-character check, not a regular expression attempting to reimplement Markdown. Instruction frontmatter retains its existing separate body parsing behavior.

The fixed CommonMark parser configuration is reused, while each document receives its own environment. Regression cases include multiline and indented reference definitions, escaped and entity-encoded brackets, fenced examples, and definition isolation between files. A full fixed-corpus regression checks that both bundle and report hashes remain exactly equal to the pre-optimization artifacts. Path validation, bounded reads, raw-source hashing, scope rules, and conservative fallback remain in place. The final validation record reports fresh whole-CLI timing, including failures before this change; parser-call reduction is not itself evidence that the end-to-end target passed.

## 7. Software Process and Repository Evidence

### 7.1 Required process and evidence method

The course requires at least three sprints, weekly standing meetings, a burndown chart, and repository evidence of activities. The suggested schedule is Sprint 1 in Weeks 2-5, Sprint 2 in Weeks 6-9, and Sprint 3 in Weeks 10-13. These are course requirements, not proof that the team performed every scheduled activity. This section organizes the available evidence against those expectations and identifies gaps. It does not reconstruct missing attendance, estimates, conversations, or effort from the number of commits.

The repository's collaboration guide uses an Issue-to-branch-to-commit-and-test-to-PR-to-review-to-merge workflow. It asks members to keep evidence links in weekly records and prohibits unreviewed self-merging. Those rules support reviewable work and preserve the distinction between proposed changes and accepted integration. The coding-agent contract in the course material also leaves ownership with team members: generated output must be challenged and can be rejected. Automated implementation and automated review do not replace that ownership.

### 7.2 Sprint 1 evidence: problem selection and bounded design

Early records preserve several candidate developer-tool ideas rather than rewriting the history as if ContextForge had been selected immediately. The archived material includes technical-debt, contribution, documentation, and environment-related proposals. The current project brief records that the topic was selected in Week 3, with confirmation supplied by the team leader on September 21. The brief carefully distinguishes confirmed topic choice from technical details and work-package assignments that had not all been explicitly confirmed at that time.

72610903's Week 3 proposal made the bounded implementation more concrete through modules, interfaces, six proposed work packages, acceptance scenarios, and evaluation design. Issue 2 and PR 3 provide links to a documentation contribution. Their existence does not prove that every proposal was implemented or approved as a technical decision. 72610640's Week 3 material expresses interest in reading and scope matching. Other archived contributions remain visible and attributable even when their candidate topic was not selected.

The Week 4 prototype then supplies an implementation foundation. Its parser, scoping, selection, tests, and viewer show that the work progressed beyond a topic description. The later implementation explicitly cites this source rather than silently copying it under a new author. This is a practical application of reuse: the project can focus improvement on a bounded problem while preserving the original code and historical documentation. It also creates a responsibility to distinguish inherited behavior from newly validated behavior.

Available weekly records do not provide complete measured sprint estimates or a whole-team burndown series. The CSV files under `docs/burndown/` are not evidence of a completed trajectory when they contain no observations. A personal acceptance-item chart in the implementation evidence describes one implementation session, not a semester-long team sprint. The report keeps those scales separate. If participants supply genuine estimates and completion dates, a whole-project chart can be produced without manufacturing intermediate points.

### 7.3 Sprint 2 evidence: quality and integration

The ContextForge 0.2 work under `contextforge/` adds a self-contained installable implementation and reproducible technical evidence. Issue 6 and PR 7 describe the delivery scope. The validation record captures both successful checks and failures encountered during the work. Missing demo inputs, platform-specific temporary-path handling, and localized Windows subprocess output each produced concrete remediation. Recording such failures provides stronger evidence of engineering practice than presenting only the final green test count.

72610903's follow-up adds Windows validation, compatibility CI, twelve pinned real-repository cases, byte-exact source validation, complete excluded-source assertions, and license material. The Windows test-helper fix captures command output as bytes where only the exit code is needed, avoiding an incorrect text-decoding assumption. This is a targeted repair to test infrastructure rather than a change to product semantics. The distinction matters because an environment-specific test warning should not be used as an excuse to weaken the compiler's filesystem safety policy.

The real-case builder work shows a second quality feedback loop. An initial set of new regression checks exposed provenance and exclusion-evidence defects; subsequent fixes preserved original bytes, rejected drift, and asserted every non-expected source. The recorded complete suite reached 354 passes and six Windows skips on October 7. The repository also records a successful six-job GitHub workflow for the associated code commit, covering operating-system and Python-version compatibility. Earlier prose saying that CI had not run remains historical context, while the later dated section establishes the newer state.

The merge timeline needs care. PR 8 was merged into the feature branch before PR 7 entered `main`; treating those events as identical would distort when the shared default branch contained the implementation. PR 11 contains later member self-reports, but review comments identify command and timeline inconsistencies that require correction or supporting evidence. Those statements cannot substitute for raw test logs. The report can acknowledge a member's submitted account without promoting every assertion to independently verified result.

### 7.4 Sprint 3 evidence: human-review preparation and delivery

PR 9 prepares a three-case human-review pilot after the main implementation merge. It supplies task descriptions, all thirty-three case-block decisions, blank response forms, and a hash-bound manifest linking those blocks to compiler identifiers. Preparation tests check packet regeneration, source traceability, and handling of unsafe output paths. The technical work is meaningful because it lowers the cost of collecting interpretable human evidence. It does not establish that the collection occurred.

The pilot intentionally keeps reviewers from seeing compiler outcomes before recording their original judgments. It preserves useful and uncertain categories instead of forcing every response into required or irrelevant. Testers have separate roles and can perform normal, overflow, and tampering demonstrations. The coordinator should collect original responses before facilitating disagreement discussion. These constraints support a small outcome-hidden annotation exercise; they are not a double-blind study, and the task sample is not representative of all repositories.

Final integration work consolidates runnable software, validation entrypoints, report material, presentation content, and an explicit handoff for missing participant evidence. The current validation record should identify exactly which combined source state was tested. Integration of prepared tooling should not silently transfer historical test counts to the new state. The report therefore links the final rerun separately and retains historical measurements as dated observations.

The remaining process work cannot be generated from code. Three actual sprint narratives, weekly meeting details, a measured project burndown, contribution weights, and individual reflections must be supplied or confirmed by participants. If those activities occurred but are poorly recorded, the team can reconstruct records from authentic calendars, messages, commits, and notes while labeling reconstruction honestly. If they did not occur, the report must acknowledge the gap rather than invent plausible meetings.

### 7.5 Technical debt and risk management

Several resolved debts have a clear trigger and verification path. Missing demo inputs prevented clean reproduction; restored synthetic fixtures and tests addressed that gap. Repeated bundle rendering created avoidable selector work; additive accounting and equality checks addressed it. Unbound artifact pairs allowed accidental mixing; digest verification and negative tests addressed it. Real-case provenance drift weakened evaluation credibility; exact source hashes and complete assertions addressed it. Each example connects a failure mode to a change and a way to assess the change.

Remaining debt is also concrete. The compiler supports a bounded format subset rather than every agent ecosystem. It cannot guarantee safety under hostile concurrent filesystem mutation. It lacks a completed independent relevance study and a controlled downstream-agent experiment. Human labels would add evidence about applicability judgments, but would not automatically validate model quality. These debts should be prioritized according to the next intended use, rather than accumulated as an unbounded feature list.

Stop rules follow from the contract. A reproducible loss of a protected instruction blocks release. A changed source corpus invalidates earlier benchmark results until rerun. A failed latency target is reported on the fixed workload, not hidden by redefining it. An incomplete human response is not converted into an uncertain label, because blank and uncertain have different meanings. A teammate's self-report with inconsistent commands remains unverified until corrected with real evidence. These rules help preserve the value of the evaluation even when they make the final status less convenient.

## 8. Evaluation Design

### 8.1 Questions, units, and evidence separation

The evaluation asks whether the implementation follows its contract, whether the optimization preserves behavior, whether the declared non-functional targets are met on documented environments, and how selection differs from structural baselines. The units vary: a regression assertion, a synthetic task case, a frozen real-repository case, a performance invocation, or a human case-block judgment. These units must not be mixed when reporting sample size. Thirty-three pilot judgments do not mean thirty-three independent tasks, and repeated timing runs do not create independent repositories.

Evidence is separated into automated correctness, measured performance, packaging and portability, browser behavior, and human assessment. Each can expose failures the others miss. A unit suite can pass while a wheel lacks a required file. A wheel can run while a viewer accepts mismatched artifacts. A deterministic bundle can still retain irrelevant text. A human reviewer can find source guidance useful without proving that a coding model performs better. The evaluation design keeps these dimensions visible instead of collapsing them into a single pass label.

### 8.2 Synthetic contract cases

The synthetic corpus contains eighteen cases with declared expectations. Seventeen produce artifacts; one intentionally invalid configuration is expected to fail safely. Cases exercise task and path filtering, required overflow, uncertain metadata, local references, declared conflicts, normalization, and output protection. Expected outcomes are regression oracles created to test the design. They are not independently collected relevance judgments and should not be presented as human ground truth.

Comparisons use the same parsed inputs and rendered accounting conventions. The all-source baseline measures the cost of including every discovered rule. The path baseline measures source applicability without optional task-aware selection. ContextForge adds the explicit optional policy and budget contract. Aggregating only non-fatal cases avoids treating a rejected input as a zero-byte successful compression. Per-case records remain available so that an aggregate improvement cannot hide a case with intentional retention or overflow.

### 8.3 Frozen real-repository cases

The real corpus contains twelve cases, four each from Next.js, Jaeger, and uv. Instruction snapshots and task-related changes are pinned, source text is preserved, local reference targets are included, and licensing is recorded. The builder validates file and task provenance rather than accepting a loosely named example as authentic. Freezing the input allows offline reruns and prevents upstream edits from silently changing a result between machines or report revisions.

Real provenance does not make the tasks a representative benchmark. Task descriptions and selected paths are bounded extracts, and the instruction snapshot is not necessarily the exact historical repository state at the task commit. The corpus is useful for testing source-scope behavior on realistic instructions, but it does not reproduce an entire developer session. These limitations are particularly important for human labeling: a reviewer may need more code or issue context than the packet supplies and should be allowed to mark uncertainty.

No upstream optional policy is present in these cases. Consequently, every applicable parsed block is required by default, and the compiler's selection is expected to coincide with the path-only baseline. This is a negative or neutral result for claims of extra task-budget compression on that corpus. It is still useful evidence that the implementation does not invent optionality in external repositories. Additional cases with independently reviewed optional policies would be necessary to evaluate that feature under realistic conditions.

### 8.4 Performance and determinism protocol

The performance fixture materializes exactly one hundred instruction files and 1,048,576 raw UTF-8 bytes. It yields 496 parsed blocks in the recorded run. The task is `fix`, the changed path is `src/mod07/app.py`, and the byte budget is 262,144. The harness counts the actual materialized files and bytes before measurement. Each invocation starts a fresh process and includes the complete CLI path, rather than timing only an already initialized in-process function.

Five warm-ups precede thirty measured observations. Nearest-rank p95 is the twenty-ninth value in the sorted thirty observations. The raw duration list is retained, along with environment details and minimum, maximum, mean, and median. The final complete run is reported rather than selecting the fastest among several attempts. Shared CI runners are used for compatibility and functional checks, while the one-second contract is interpreted only on the designated reference environment.

Determinism compares artifact bytes across the same workload invocations, including warm-ups. Separate tests repeat a demo thirty times and vary output locations and Python hash seeds. Source manifests identify executable inputs, tests, fixtures, and tools so that a reported run can be connected to a concrete state. Narrative documentation added later does not retroactively change the measured code, but changes to executable inputs require new validation before the old results are applied.

### 8.5 Independent oracle and negative tests

The selector oracle uses the original full-rendering decision method rather than reproducing the optimized additive calculation. Seeded cases exercise boundary budgets, input permutation, required and unknown retention, Unicode, and fence accounting. Equality of selected identifiers and rendered bytes gives stronger evidence than asserting that both implementations return a nonempty result. Keeping equality checking outside timed intervals also avoids measuring different workloads in the benchmark methods.

Negative tests deliberately challenge unsupported patterns, malformed frontmatter, invalid configuration, missing references, conflicting declared constraints, unsafe paths, non-regular files, and repeated output destinations. These cases help establish the bounded safety contract. They do not exhaust every operating-system behavior or race condition. Platform-specific tests are skipped with reasons when a host cannot exercise them; a skip count is part of the reported result, not evidence that the skipped capability was verified.

### 8.6 Human-review protocol

The prepared pilot uses two Jaeger cases with sixteen blocks each and one uv case with a single parser block. Each reviewer labels all thirty-three decisions as required, useful, irrelevant, or uncertain, with a reason. A mixed block containing a required clause is treated as required at the block level. Blank entries remain incomplete. The original forms retain the packet fingerprint, and additional context or prior exposure is disclosed. These details make the analysis interpretable if actual responses are later collected.

Reviewers should not inspect compiler outputs, frozen expectations, or each other's answers before submitting originals. Discussion happens afterward, and consensus is recorded separately instead of overwriting disagreements. The collector described in Section 6.7 now validates supplied forms and computes agreement and category counts. Possible subsequent analyses include required-block retention and irrelevant emitted body bytes. Each metric needs its denominator and treatment of useful and uncertain answers. With no genuine responses collected, human relevance metrics remain unavailable rather than being filled with synthetic labels.

## 9. Results and Interpretation

### 9.1 Historical functional acceptance

The recorded October 4 acceptance on macOS completed all fourteen checks. The suite reported 351 passed and one Windows-junction skip. Eighteen synthetic cases met their expected outcomes, including the intentionally fatal configuration case, and ten CLI demonstrations passed. Wheel and source distribution builds succeeded; the wheel was installed into a fresh environment outside the source import path and compiled and verified the quickstart example. The executable input manifest remained unchanged during the run.

The October 6 Windows acceptance reported 346 passed and six skips, reflecting platform-specific FIFO and symlink limitations. It also passed fourteen acceptance checks. The October 7 real-case remediation extended the suite to 354 passed and six skipped. These counts describe different source states and must not be combined as if they were one larger experiment. Later human-review preparation adds its own tests and has a separately recorded macOS result of 379 passed and one skipped. The final integration result is recorded independently in the linked final validation document.

### 9.2 Non-functional results

The macOS reference run measured p95 at 336.518 ms, with a median of 279.149 ms and a range from 267.184 to 341.583 ms. The Windows reference run measured p95 at 722.018 ms, with a median of 684.758 ms and a range from 658.824 to 755.932 ms. Both satisfy the predeclared one-second target on their documented environments. These observations do not establish that every future machine, Python version, background load, or filesystem will satisfy the same threshold.

All thirty-five invocations in each recorded performance protocol produced one unique bundle hash and one unique report hash. This supports deterministic artifact generation for the fixed inputs. The separate tests for changed output locations and hash seeds provide additional evidence against common sources of accidental nondeterminism. The result remains bounded to the tested contract and source version; it does not prove semantic correctness, source authenticity, or identical performance timing.

### 9.3 Structural baseline results

Across seventeen non-fatal synthetic cases, the all-source baseline rendered 6,006 bytes, the path-only baseline 5,656 bytes, and ContextForge 5,386 bytes. The reduction reflects explicit optional policies and source applicability. These totals include wrappers and come from a small constructed corpus. They should not be interpreted as an expected savings percentage for arbitrary projects, and they do not measure the final prompt consumed by a coding assistant.

Across the twelve frozen real cases, ContextForge and the path-only baseline each rendered 186,870 bytes, compared with 216,004 bytes for the all-source baseline. The approximate 13.5 percent reduction therefore comes from excluding out-of-scope sources. It is not evidence that the optional-budget selector outperforms path filtering on these inputs. Reporting equality is central to the interpretation: the compiler behaves conservatively when external repositories have not declared optional content.

Human required-rule retention, irrelevance rates, and diagnostic precision or recall are not reported as achieved scores because genuine labels have not been collected. Structural assertions confirm expected behavior under the designed contract, which is a different claim. The baselines also do not implement comparable diagnostics, so assigning them artificial warning-quality scores would be misleading. Future analysis should preserve these distinctions even if labeled examples become available.

### 9.4 Selector kernel results

The compatible selector benchmark uses two warm-ups and seven measured repetitions per fixed corpus, alternating method order. At thirty optional rules, the reference median was 2.377 ms and the additive version 0.247 ms. At one hundred rules, the medians were 25.700 and 0.795 ms. At three hundred rules, they were 216.079 and 2.395 ms. Selection and bundle bytes were identical for the compared inputs.

The increasing difference is consistent with avoiding repeated whole-bundle rendering as the candidate list grows. It supports the optimization's intended local mechanism. It does not establish a corresponding end-to-end speedup because discovery, parsing, checking, sorting, and writing remain outside the kernel timing. No speedup threshold was asserted, and no downstream coding task was measured. The proper conclusion is narrower: a compatible accounting implementation substantially reduced measured kernel work on the fixed benchmark.

### 9.5 Packaging, CI, and viewer evidence

The packaging checks address a deployment failure mode that unit tests alone cannot catch. A fresh wheel install outside the source tree demonstrates that imports and the CLI entrypoint work without accidentally resolving local development files. The quickstart then compiles and verifies an actual output pair. The project retains documented installation commands and locked development versions so that another reviewer can reproduce the environment rather than relying on a copied virtual environment.

The recorded six-job GitHub workflow covers Ubuntu, Windows, and macOS compatibility with Python 3.12, together with an Ubuntu Python-version matrix. It runs synthetic and real-case evaluations and wheel-install demonstrations. The historical successful run is associated with a specific code commit; new integration work needs its own run. The p95 contract is excluded from shared runners to avoid confusing variable infrastructure load with a change in the compiler's acceptance target.

Historical browser interactions verified valid-pair display, filtering and search, clearing, invalid JSON structure, visible overflow, and rejection of a same-length modified bundle. The viewer did not execute imported text as HTML, and no page error-level log entry was observed in that check. These findings support the tested interactions and viewport, not a comprehensive accessibility or usability study. Any final UI changes require new browser validation rather than inheritance of an old pass statement.

### 9.6 Observed failures and lessons

The validation history includes failures that affected the work. Missing example inputs initially caused seven test failures. A macOS temporary directory alias triggered the compiler's link protection during an acceptance attempt. The harness corrected its handling by canonicalizing only the temporary directory it had created, rather than disabling product safety checks. A Windows localized command output caused a test-helper decoding warning, which was repaired by capturing bytes when text interpretation was unnecessary.

Real-case builder regressions exposed source-byte and provenance issues before the follow-up was accepted. Human-review packet preparation also identified a symlink-plus-parent-traversal path bypass, which was fixed with targeted read and write regressions. These examples show the value of negative tests and independent review. They also caution against presenting the final software as if it had been correct from the start: the development process improved the evidence and the implementation through observed failures.

### 9.7 Final integration evidence, November 13

The integrated source was tested afresh on Windows 11 build 26200 with CPython 3.12.12. The final run completed 442 tests successfully, with six platform-conditioned skips and two passing subtests. Fourteen of fifteen acceptance checks passed, including source import, dependency consistency, all functional expectations in eighteen synthetic cases, twelve frozen real cases, selector equivalence, ten demonstration scenarios, the documented quickstart, wheel/source-distribution builds, and installation and operation of the wheel in a fresh environment. The source manifest was unchanged throughout the run. Commands, environment details and raw samples are retained in the final evidence directory; later manuscript and layout changes do not change the tested implementation bytes.

The remaining check is the original end-to-end latency requirement. On the fixed one-hundred-file, one-MiB workload, the final mean was 897.578 ms, median 882.480 ms, p95 1126.808 ms and maximum 1145.908 ms. Thus the p95 requirement of at most 1000 ms is not met on this machine. Five warm-ups and all thirty measured runs were retained. Every bundle and every report across the thirty-five runs was byte-identical. The integration evaluator correctly returns failure for latency instead of treating the passing mean as a passing p95.

A preceding normal-execution run measured a mean of 1159.182 ms and p95 of 1299.076 ms. Profiling identified repeated parser construction and redundant full-document parsing in the reader. The compatible optimization described in Section 6.9 reduces reader parses from two hundred to one hundred on this corpus while retaining separate reference checking, conservative uncertainty handling and physical source references. Regression tests preserve the exact pre-optimization bundle and report hashes. The observed mean improvement is approximately 22.6 percent and the p95 improvement approximately 13.3 percent; neither proves a universal speedup or eliminates the remaining tail-latency deficit. Earlier unsuccessful runs remain disclosed, including the restricted execution environment's packaging permission failure. The threshold was not relaxed and slow samples were not removed.

Current real-case totals remain 216,004 bytes for the all-source baseline and 186,870 bytes for both path-only and ContextForge. The neutral comparison and lack of human relevance labels therefore remain unchanged. A separate actual demonstration records exit codes zero, zero, one, zero, two and zero for normal build, normal verification, overflow build, intact-overflow verification, tampered-copy rejection and original-pair re-verification. Its silent video explicitly identifies itself as an actual-output replay. A real viewer screenshot and an evidence-based process-improvement segment accompany the demonstration. These artifacts support reproducibility of the shown behavior; they do not establish a completed human study or authentic sprint attendance.

The prepared delivery includes this manuscript in editable Markdown and LaTeX, an IEEEtran Computer Society journal-layout PDF, eight offline HTML slides with a seven-minute speaking script, a demonstration video, a deterministic source ZIP and per-file integrity hashes. Independent review responses, genuine sprint and meeting records, whole-team burndown, contribution agreements, reflections, biographies and the private team cover remain outstanding participant inputs. The final integration record is available at [Final validation](../../contextforge/docs/FINAL_VALIDATION.md).

## 10. Threats to Validity and Limitations

### 10.1 Internal and construct validity

Shared parsing between structural baselines improves comparability but can conceal a shared parser defect. Independent source-byte checks, line-reference tests, and renderer consistency checks reduce that risk without eliminating it. Synthetic expected outcomes are designed by implementers, so passing them demonstrates agreement with a specification rather than independent relevance. The selector oracle uses a different accounting implementation, but both methods still share assumptions about the selection policy and renderer contract.

The main measured construct is generated instruction bytes. It is not model tokens, developer time, coding correctness, or financial cost. Even a perfectly selected bundle could be supplied incorrectly to an agent that also loads every original instruction. The project therefore avoids inferring downstream benefit from size alone. A future agent experiment must control model, prompt construction, source-loading behavior, task difficulty, and outcome assessment; otherwise an apparent improvement could be caused by unrelated configuration differences.

### 10.2 External validity

Twelve cases from three repositories provide realistic source text but a small and selected sample. The corpus's lack of optional policy limits conclusions about budgeted task selection. The three-case human pilot is smaller still, with repeated Jaeger source blocks and a single large uv block. It is appropriate for checking feasibility and identifying ambiguous judgments, not for broad statistical claims about repositories or developers.

Performance results are machine-specific. Process startup, storage, interpreter version, security software, and concurrent load can affect end-to-end latency. The fixed workload and retained raw samples make the result interpretable, but do not create a universal bound. Compatibility checks on multiple operating systems increase confidence that the program runs, while skipped platform-specific tests and the stable-filesystem assumption limit the safety claims that can be made.

### 10.3 Human evidence and process validity

No complete pair of genuine independent relevance responses is present in the prepared pilot material. A PR approval can establish review activity, but it cannot fill the missing thirty-three judgments or prove a completed smoke test. Member narratives can provide useful context, but claims with inconsistent commands or dates need clarification. The report distinguishes observed repository events, historical machine evidence, member self-reports, and plans so that readers can assess each source appropriately.

The available weekly records do not establish every required standing meeting or a complete measured three-sprint trajectory. Personal implementation progress is not interchangeable with team burndown. Contribution weights cannot be inferred from commit count because research, review, testing, and documentation differ in effort and difficulty. Individual reflections and biographies are first-person material and must be supplied by the participants. Completing the technical manuscript cannot ethically or methodologically replace those records.

### 10.4 Safety and trust boundaries

The compiler treats repository text as data and does not execute its commands. Nevertheless, it can emit unsafe or incorrect instructions if those instructions exist in the source and satisfy the retention contract. An `ok` result means implemented checks passed, not that every sentence is safe to follow. The user remains responsible for deciding whether to supply the bundle to an agent and for reviewing the resulting code changes.

Filesystem checks are conservative but are not a full sandbox. A hostile process can alter files or output ancestors concurrently, and portable publication does not provide complete race-free no-clobber semantics. Digest verification detects changed or mixed artifacts but does not authenticate who produced them. Upstream hashes identify pinned bytes without proving that an upstream repository is trustworthy. These boundaries are part of the operational model and should guide deployment choices.

## 11. Maintenance, Reproduction, and Delivery

### 11.1 Reproducing a build

A reviewer should begin with the active `contextforge/` implementation, create a fresh Python environment, and install the package and declared development dependencies. Python 3.11 or newer is required. The supplied login demo offers a short deterministic task with explicit changed-file metadata. Each run uses a new output directory. The reviewer can inspect source lines in the report, compare included blocks with the bundle, and then invoke the read-only verifier on the saved pair.

The normal demonstration should be followed by two negative demonstrations. With a tiny budget, the build returns a review/overflow outcome while retaining protected content. The intact pair still verifies, and its compilation status remains overflow. In a separate copy, a same-length change to the bundle should cause verification failure. Rechecking the original pair demonstrates that the tamper test did not destroy the baseline evidence. These steps communicate the contract more clearly than an unexplained successful command.

### 11.2 Reproducing evaluation

The synthetic evaluation and real-case evaluation use separate fixed inputs and fresh output directories. The full validation runner additionally executes tests, demonstrations, selector comparison, package builds, and a clean-install smoke test. A performance rerun should retain all raw durations and the environment rather than copying a historical p95. A new source manifest ties results to the actual code under review. Generated reports and local environments belong outside the versioned source when they contain machine-specific paths or transient data.

Human review is a separate operation. The coordinator distributes the same packet to two reviewers, collects complete untouched originals, and only then allows discussion. Testers record their actual commands, interpreter, operating system, commit, exit codes, and artifact locations. An analysis script can validate a supplied response format and compute counts, but it cannot establish that a person made the judgment independently. That assertion requires the actual collection process and participant disclosure.

### 11.3 Change control and technical debt

Future changes should preserve the distinction between a selection-policy change and an implementation optimization. A policy change needs new acceptance examples and a clear explanation of which outputs can differ. An optimization should retain oracle comparisons and output equivalence where promised. Changes to parsing or source identifiers may invalidate frozen labels, so the packet and manifest must be regenerated and prior responses handled as a different dataset rather than silently remapped.

New input-format support should be introduced with explicit uncertainty and rejection behavior, not merely a parser that accepts more syntax. New filesystem behavior requires platform-specific tests and an updated threat model. A tokenizer budget would need a named tokenizer and version, plus a clear relationship between byte and token accounting. A hosted service would introduce authentication, data retention, and deployment requirements absent from the local prototype. These are possible extensions, not features claimed in the current delivery.

### 11.4 Course submission assembly

The course requires presentation slides in Week 12 and the final report with source code in Week 13. Presentation formats may include HTML, slides, or video, with a seven-minute explanation of the main work. The assessment also calls for a demonstration video covering important end-to-end usage and actual process improvement. The technical manuscript is supplied in editable LaTeX and a reviewed IEEEtran Computer Society journal-layout PDF for the TSE report, alongside offline HTML slides and the actual-output demonstration video. A private cover still needs the confirmed team name and required student identifiers.

The report's core technical text is accompanied by participant-owned appendices. Those include biographies, individual reflections, justified relative contributions, authentic sprint and meeting records, and whole-project burndown data. The private repository uses the six approved student IDs as contributor labels. The private course submission can contain required identifiers in the appropriate cover or administrative attachment. The team should verify the current course portal deadlines and upload slots rather than deriving a calendar date solely from week numbers.

## 12. Conclusion

ContextForge implements a bounded developer tool for preparing task-specific repository instructions with visible retention decisions. Its central contract protects required and uncertain applicable content, uses explicit policy for optional selection, and reports overflow instead of silently discarding obligations. The architecture separates reading, scoping, checks, selection, rendering, reporting, and publication. Source references and stable identifiers make decisions inspectable, while digest-bound artifacts allow a saved result pair to be checked independently of compilation.

The evidence supports concrete conclusions. Historical functional, packaging, and compatibility checks pass for their recorded source states. The declared end-to-end latency target was met on two historical reference environments; the current integrated Windows run still exceeds the target at p95 1126.808 ms despite a lower mean and a compatible reader optimization. Its 442 passing tests, successful distribution and clean-install checks, and byte-identical artifacts support the tested functional and reproducibility contracts. Additive byte accounting preserves the greedy policy while reducing measured selector-kernel time. Real-repository cases demonstrate source-scope reduction relative to loading every instruction, but match the path-only baseline because they contain no optional policy. Human relevance and downstream coding quality remain unestablished.

The project also illustrates software-engineering practice through bounded requirements, explicit trade-offs, reuse with attribution, regression-driven remediation, and evidence tied to repository changes. Its remaining limitations are actionable: complete genuine human evaluation, document authentic team-process evidence, and validate any future integration that supplies bundles to an agent. A complete course handoff requires both the runnable technical artifact and participant-owned records. Preserving that distinction makes the result more useful to reviewers, maintainers, and the team itself.

## References

1. Zhi-An Huang, *CS5351 Software Engineering: Week 1 Project*, supplied course slides, 30 pages. Requirements used: pp. 4-6, 14, 16-20, and 25-29. Source SHA-256: `ef686c8876e516bc8c45ba5c04f2dd357ef7a74859da2033aa521bc472bc7e66`.
2. AGENTS.md, [official format documentation](https://agents.md/), accessed 2026-11-13.
3. GitHub, [Adding repository custom instructions for GitHub Copilot](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/add-custom-instructions/add-repository-instructions), accessed 2026-11-13.
4. H. Jiang, Q. Wu, C.-Y. Lin, Y. Yang, and L. Qiu, [LLMLingua: Compressing Prompts for Accelerated Inference of Large Language Models](https://arxiv.org/abs/2310.05736), EMNLP 2023, arXiv:2310.05736.
5. ContextForge team, [Architecture and requirements](../../contextforge/docs/ARCHITECTURE.md), implementation contract.
6. ContextForge team, [Provenance](../../contextforge/docs/PROVENANCE.md), inherited implementation and changes.
7. ContextForge team, [Validation](../../contextforge/docs/VALIDATION.md), dated commands, results, environments, and limitations.
8. ContextForge team, [Frozen real-case sources](../../contextforge/evaluation/real_cases/SOURCES.md), corpus selection, provenance, and licenses.
9. ContextForge team, [Human-review pilot](../../contextforge/evaluation/human_review/README.md), prepared collection protocol.
10. ContextForge team, [GitHub collaboration guide](../../GITHUB-GUIDE.md), review and privacy requirements.
11. ContextForge team, [Weekly records](../weekly/README.md) and [personal follow-up evidence](../solo-progress.md), repository process evidence.
12. IEEE, [Publication template selector](https://template-selector.ieee.org/secure/templateSelector/publicationType), select Transactions, IEEE Transactions on Software Engineering, Original Research, then Word or LaTeX as directed by the course.

## Appendix A. Evidence index

| Claim | Inspectable evidence | Interpretation boundary |
| --- | --- | --- |
| Selection contract | `contextforge/src/contextforge/` and tests | Explicit supported behavior, not universal semantics |
| Historical acceptance | `contextforge/evidence/summary.json`, `commands.json` | Dated source/environment only |
| Performance | `performance.json`, `perf-durations.json` | Fixed workload, machine-specific |
| Kernel optimization | `selector-benchmark.json` | Kernel timing, same policy |
| Real cases | `evaluation/real_cases/` | Pinned selected inputs, no human ground truth |
| Human pilot | `evaluation/human_review/` | Prepared packet, no inferred responses |
| Historical CI | [Run 37505404589](https://github.com/hardwork-xu/cs5351-team-project/actions/runs/37505404589) | Associated code commit only |
| Current integration | [Final validation](../../contextforge/docs/FINAL_VALIDATION.md) | Actual rerun results and source state |
| Participant evidence | [Team inputs](TEAM_INPUTS.md) | Genuine records required |

## Appendix B. Attribution and AI assistance

This manuscript consolidates existing team material, source code, recorded test evidence, and current integration work with AI assistance. It preserves the team's existing contributor identities and external-source attribution. AI assistance does not establish personal effort, attendance, authorship of inherited code, or approval by another student. Each participant must review the final manuscript, supply their own biography and reflection, and confirm the contribution statement before the private course submission.
