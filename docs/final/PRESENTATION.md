# ContextForge - Seven-minute presentation and demonstration script

Format: eight slides or HTML sections. Total speaking/demo time: 7:00. Use the actual saved artifacts for the demonstration. Historical figures below must stay labeled with their dates and environments. This script is prepared content, not a claim that a presentation or video has already been delivered.

## Slide 1 - Problem and goal (0:00-0:45)

Authentication fix + repository-wide rules + unrelated UI guidance. Caption: “Keep obligations. Explain omissions.”

**Speaker:** “A coding assistant needs project instructions, but a small change can inherit guidance from many directories. Loading everything adds unrelated material. Cutting text aggressively can remove a rule that must be followed. ContextForge prepares a task-specific instruction bundle from explicit task and file information. Our goal is a result that a developer can inspect: what stayed, what was omitted, and why. We focus on conservative selection and evidence, rather than claiming that a shorter prompt automatically produces better code.”

## Slide 2 - Existing approaches and our contribution (0:45-1:25)

All instructions; path-only filtering; ContextForge explicit optional policy. Sources: AGENTS.md, GitHub instruction documentation, LLMLingua.

**Speaker:** “Repository instructions and path matching already exist. We do not claim to invent them. Prompt compression research also studies reducing model input, often at token level. Our prototype keeps source blocks intact. Applicable rules are required by default. Only explicit optional policies allow task or budget filtering. Uncertain content remains protected. The contribution is a bounded combination of retention, exact byte accounting, and traceable explanations, built on our team's earlier prototype.”

## Slide 3 - Architecture and two NFRs (1:25-2:10)

Read → scope → check → protect/select → render/report → verify. NFR 1: p95 ≤ 1 second, fixed 100-file/1 MiB corpus. NFR 2: byte-identical artifacts in 30 repeats.

**Speaker:** “The pipeline separates reading, scope resolution, checks, selection, and reporting. Local deterministic processing avoids network and model dependencies. For performance, we defined a fixed one-hundred-file, one-MiB workload, with five warm-ups and thirty measured runs. For reproducibility, unchanged inputs must produce identical bundle and report bytes. Every decision carries its original source path and lines. These requirements influenced the architecture: stable ordering, bounded reads, exact rendered-byte accounting, and a structured report alongside the readable bundle.”

## Slide 4 - Normal end-to-end demonstration (2:10-3:10)

**Fix an authentication function.** Supply task type, changed path, and a 4096-byte budget. Inspect `bundle.md` and `report.json`, then verify the saved pair. Run inside `contextforge/`.

```bash
python -m contextforge build --repo examples/login_demo --task fix --changed src/auth/login.py --budget 4096 --out-dir .contextforge-output/presentation-normal
python -m contextforge verify --report .contextforge-output/presentation-normal/report.json --bundle .contextforge-output/presentation-normal/bundle.md
```

**Speaker:** “Here the task is a fix to the login module. We supply the changed path and a budget of 4,096 UTF-8 bytes. The tool writes a readable bundle and a decision report. This authentication guidance is retained, and its source lines are visible. The demo's explicitly optional UI guidance does not apply to this task. We now verify that the saved report and bundle are consistent. This confirms the pair's integrity; it does not approve the meaning of every instruction.”

Use fresh output names for every rehearsal. If a real command fails, show and explain it; do not display an expected result as if it were observed.

## Slide 5 - Two meaningful negative cases (3:10-4:20)

Overflow pair, then tampered copy rejected.

```bash
python -m contextforge build --repo examples/login_demo --task fix --changed src/auth/login.py --budget 1 --out-dir .contextforge-output/presentation-overflow
python -m contextforge verify --report .contextforge-output/presentation-overflow/report.json --bundle .contextforge-output/presentation-overflow/bundle.md
```

**Speaker:** “A one-byte budget cannot hold the required content. The compiler deliberately preserves that content and reports overflow. The build returns one, while verification of the intact pair returns zero and still says that the compilation overflowed. Integrity and budget satisfaction are different questions. Next, we change one character in an independent bundle copy. Verification rejects it even if its length is unchanged, because the digest no longer matches. The untouched original pair remains valid.”

Prepare the tampered copy through an explicit, reviewed local step. Do not modify the original. The correct verify syntax always supplies both `--report` and `--bundle`.

## Slide 6 - Evaluation and the neutral result (4:20-5:20)

Current Windows run, 2026-11-13: 442 tests pass; mean 897.578 ms, **p95 1126.808 ms exceeds the 1000 ms target**. All 35 output pairs are byte-identical. Real corpus: all-source 216,004 bytes; path-only = ContextForge 186,870 bytes.

**Speaker:** “The current integrated version passes 442 tests and all packaging checks. Removing repeated reader work lowered the mean to about 898 milliseconds, but p95 is still 1127 milliseconds, so this machine does not meet our one-second target. All thirty-five output pairs were identical. Our twelve frozen real cases produced about 13.5 percent fewer bytes than loading every instruction. However, ContextForge equals path-only filtering because those repositories have no optional policy. These results measure bundle bytes, not tokens, model cost, or coding accuracy.”

Historical reference p95 values were 722.018 ms on Windows (2026-10-06) and 336.518 ms on macOS (2026-10-04). They do not replace the fresh result. The fixed-workload threshold remains unchanged.

## Slide 7 - Engineering process and review (5:20-6:15)

Existing prototype → hardened implementation → Windows/CI/real cases → human-review packet → final integration. [Implementation #7](https://github.com/hardwork-xu/cs5351-team-project/pull/7) · [Windows/CI #8](https://github.com/hardwork-xu/cs5351-team-project/pull/8) · [Review packet #9](https://github.com/hardwork-xu/cs5351-team-project/pull/9).

**Speaker:** “We reused the team prototype with attribution and developed through reviewable changes. Tests exposed missing demo inputs, platform-specific path handling, and a Windows decoding issue. The real-case builder then gained exact source-byte checks and complete exclusion assertions. CI covers operating-system and Python compatibility, while timing remains tied to a reference machine. A prepared human-review packet contains three tasks and thirty-three block judgments per reviewer. Preparing it is complete technical work; collecting independent human judgments is a separate activity.”

Add authentic sprint decisions and team burndown only after the group supplies them. Do not present a personal implementation chart as the whole-team semester history.

## Slide 8 - Conclusion and limits (6:15-7:00)

Protected retention; explicit overflow; traceable decisions; reproducible artifacts. Limits: bytes ≠ tokens; no completed model-quality study; stable snapshot required.

**Speaker:** “ContextForge turns instruction preparation into a reproducible and inspectable step. It protects required and uncertain content, explains exclusions, and checks that saved artifacts belong together. The evidence supports this engineering contract and the compatible selector optimization. It does not establish universal relevance or better downstream coding. The next evidence step is genuine independent review using the prepared packet, followed by a controlled agent integration if the team pursues that claim. Our final submission keeps software results, human judgments, and team-process records distinct.”

## Demo video and optional live rehearsal

The supplied [demonstration video](DEMO_VIDEO.md) replays actual normal build, verification, required overflow, tampered-copy rejection and original-pair re-verification, followed by the real viewer and measured process improvement. It is a short silent output replay, separate from this seven-minute presentation. Its evidence records the actual environment and source hashes. For a live rehearsal, use a clean terminal and browser session and preserve the actual outcomes, including exit 1 for overflow and exit 2 for mismatch. Future features belong in a closing discussion, not in the demonstration of constructed software.

## Likely questions

- **Why bytes rather than tokens?** Exact, deterministic, model-independent accounting; tokenizer-specific budgeting is outside the current contract.
- **Why keep unknown content?** Removing an uncertain obligation is more harmful than retaining extra text; the report asks for human review.
- **What is new if path matching already exists?** The bounded combination of protected optional budgeting, explicit evidence, and compatible accounting optimization; no claim to invent formats or greedy selection.
- **Why equal to path-only on real cases?** No optional policies exist there, so conservative selection intentionally coincides.
- **Does verify authenticate an author?** No. It checks consistency of a report/bundle pair, not identity or semantic correctness.
- **Have humans completed the relevance study?** Use the actual collection status. The prepared packet alone does not establish completion.
- **What did each person contribute?** Refer to participant-confirmed contribution statements and evidence; do not infer hours or equal effort from the software.
