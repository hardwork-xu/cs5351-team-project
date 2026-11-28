# Five-minute demonstration

Run all commands inside `contextforge/` after the README installation. The two example `AGENTS.md` files are synthetic compiler inputs, not instructions for the rest of this course repository. The small `login.py` is a fixture, not a production authentication service.

## 1. Explain the problem — 30 seconds

“A repository can contain many instructions, but a coding agent usually works on one task at a time. We generate a task-specific bundle and explain every selection decision. Required or uncertain rules are not silently removed to make the bundle smaller.”

## 2. Build for an authentication fix — 60 seconds

```bash
python -m contextforge build \
  --repo examples/login_demo --task fix \
  --changed src/auth/login.py --budget 4096 \
  --out-dir .contextforge-output/demo-auth-01
```

Open the resulting `bundle.md` and `report.json`.

Point out:

- Global testing/safety rules, applicable Python guidance, and authentication rules are retained.
- The UI block is explicitly configured as optional for UI feature/refactoring work. It is excluded for this authentication fix.
- The testing-guide link has a real local target.
- Each rule has a source path and original line range.
- The size is measured in UTF-8 bytes, including the explanatory wrappers.

Check the output pair without changing it:

```bash
python -m contextforge verify \
  --report .contextforge-output/demo-auth-01/report.json \
  --bundle .contextforge-output/demo-auth-01/bundle.md
```

Explain that the digest binds this report to these bundle bytes. It does not prove authorship or instruction quality. A valid pair returns `0`; invalid/mismatched input returns `2`.

## 3. Change the task, not the instructions — 45 seconds

```bash
python -m contextforge build \
  --repo examples/login_demo --task feature \
  --changed src/ui/button.py --budget 4096 \
  --out-dir .contextforge-output/demo-ui-01
```

The optional UI block now applies. Authentication-subdirectory rules are out of scope. The changed path describes the intended change; the compiler does not require a source file to already exist, so this also demonstrates a new-file task.

## 4. Make the budget impossible — 45 seconds

```bash
python -m contextforge build \
  --repo examples/login_demo --task fix \
  --changed src/auth/login.py --budget 1 \
  --out-dir .contextforge-output/demo-overflow-01
```

This command intentionally returns **exit code 1**. It still produces both output files. Show `status: overflow`: required content survives, and the report says by how much the budget was exceeded. Do not describe this as a crash or claim that the tool always fits its budget.

If you run `verify` on this intact overflow pair, verification can return `0` while still showing `compilation_status: overflow`. File integrity and compilation outcome are different checks.

## 5. Show a tampered bundle is rejected — 45 seconds

Copy (never edit in place) the bundle from step 2 into a new directory,
change one same-length substitution, and verify against the untouched
report:

```bash
mkdir -p .contextforge-output/demo-mismatch-01
cp .contextforge-output/demo-auth-01/bundle.md .contextforge-output/demo-mismatch-01/bundle.md
python - <<'EOF'
from pathlib import Path
p = Path(".contextforge-output/demo-mismatch-01/bundle.md")
data = p.read_bytes()
i = data.index(b"Source:")
p.write_bytes(data[:i] + b"SOURCE" + data[i + len(b"Source:"):])
EOF
python -m contextforge verify \
  --report .contextforge-output/demo-auth-01/report.json \
  --bundle .contextforge-output/demo-mismatch-01/bundle.md
```

This intentionally returns **exit code 2** with
`ARTIFACT_MISMATCH: bundle SHA-256 does not match report`. Re-verify the
original pair afterwards: it still returns 0 — the demonstration modified
only its own copy. All three demonstrations (normal pair, intact overflow,
mismatched copy) were re-run on 2026-10-06 with these exit codes recorded in
[validation](VALIDATION.md).

## 6. Inspect a warning in the local viewer — 60 seconds

```bash
python tools/report_viewer/generate_examples.py \
  --out-dir .contextforge-output/viewer-demo-01
```

Open `tools/report_viewer/index.html` in a browser. Select:

1. `.contextforge-output/viewer-demo-01/results/02_missing_reference/report.json`
2. The paired `bundle.md` in the same directory.

Show the missing-reference warning and its source. The page only displays selected local files; it does not invoke a model or compile anything. Use the `01_login_ok` and `03_overflow_1byte` result pairs to compare the three statuses.

## 7. Show evidence and limits — 60 seconds

```bash
python -m pytest -q
```

Present the current `docs/VALIDATION.md`, including measured performance and any failures or untested environments.

“Our evidence checks deterministic selection, source traceability, byte budgeting, and defensive input/output behavior. It does not yet prove improved coding-agent accuracy. That would require a separate controlled task evaluation and real human labels.”

## Presenter checklist

- Rehearse with new output names; existing results are deliberately protected.
- Keep the source snapshot, tool version, and evaluation workload fixed for comparisons.
- Never edit a generated report to make a demonstration pass.
- Show current results only, and distinguish team prototype reuse from this delivery's changes.
- Leave time in the course's seven-minute presentation for the group to explain actual work distribution and answer questions.
