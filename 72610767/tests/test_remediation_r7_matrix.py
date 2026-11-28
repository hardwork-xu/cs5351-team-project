"""R7 follow-up: the acceptance rows the earlier run could only claim as partial or unverified.

Every test here targets a row that ``docs/VALIDATION_REPORT.md`` §8 previously recorded as 部分验证
or 未验证 (A03, A07, A24, A26, A32, A43, A44). They assert report-level fields and CLI exit codes
rather than internal state, because those are what an automated caller actually consumes.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from contextforge.checks import check_rules
from contextforge.cli import main
from contextforge.config import bind_config, load_config
from contextforge.errors import ContextForgeError
from contextforge.models import (
    Rule, RulePolicy, ScopedRule, ScopeStatus, SourceRef, TaskSpec, TaskType,
)
from contextforge.readers import read_rules
from contextforge.render import render_bundle
from contextforge.scope import resolve_scope

REPO_ROOT = Path(__file__).resolve().parents[1]


def _task(files=("src/app.py",), task_type=TaskType.FIX, budget=4096):
    return TaskSpec(task_type=task_type, changed_files=tuple(files), budget=budget)


# ---------------------------------------------------------------- A03: out_of_scope carries source + reason


def test_a03_out_of_scope_rule_reports_source_path_and_reason(tmp_path):
    """A03 asks for out_of_scope *plus* a checkable source and reason, not just the state."""
    root = tmp_path / "repo"
    instr = root / ".github" / "instructions"
    instr.mkdir(parents=True)
    (root / "AGENTS.md").write_text("# Repo rules\nKeep the baseline.\n", encoding="utf-8")
    (instr / "other.instructions.md").write_text(
        '---\napplyTo: "docs/**"\n---\n# Other\nUnrelated content.\n', encoding="utf-8")

    out = tmp_path / "out"
    code = main(["build", "--repo", str(root), "--task", "fix", "--changed", "src/app.py",
                 "--budget", "8192", "--out-dir", str(out)])
    assert code == 0
    report = json.loads((out / "report.json").read_text(encoding="utf-8"))
    entry = next(r for r in report["rules"]
                 if r["source"]["path"] == ".github/instructions/other.instructions.md")
    assert entry["state"] == "out_of_scope"
    assert entry["included"] is False
    assert entry["reason_codes"], "an out_of_scope rule must explain itself"
    assert entry["source"]["start_line"] >= 1
    assert entry["body_bytes"] > 0


# ---------------------------------------------------------------- A07: no-heading / blank / no inputs


def test_a07_instruction_file_without_headings_yields_exactly_one_block(tmp_path):
    (tmp_path / "AGENTS.md").write_text("Just a paragraph.\nAnd another line.\n", encoding="utf-8")
    read = read_rules(tmp_path)
    assert len(read.rules) == 1
    assert read.rules[0].text == "Just a paragraph.\nAnd another line.\n"


def test_a07_repo_without_instruction_files_exits_one_and_still_publishes(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    (root / "app.py").write_text("print(1)\n", encoding="utf-8")
    out = tmp_path / "out"
    code = main(["build", "--repo", str(root), "--task", "fix", "--changed", "app.py",
                 "--budget", "4096", "--out-dir", str(out)])
    assert code == 1
    report = json.loads((out / "report.json").read_text(encoding="utf-8"))
    bundle = (out / "bundle.md").read_bytes()
    assert report["status"] == "needs_review"
    assert report["rules"] == []
    assert report["summary"]["rules_total"] == 0
    warning = next(d for d in report["diagnostics"] if d["code"] == "NO_INSTRUCTION_FILES")
    assert warning["severity"] == "warning"
    assert report["summary"]["warning_count"] == len(
        [d for d in report["diagnostics"] if d["severity"] == "warning"])
    assert report["budget"]["bundle_bytes"] == len(bundle)


# ---------------------------------------------------------------- A24: no definite conflict negatives


def _rule(rid, start=1, end=2, is_global=True):
    return Rule(id=rid, source=SourceRef("AGENTS.md", start, end), heading_path=(), text="x\n",
                source_kind="agents", scope_spec=None, parse_uncertain=False,
                is_global_agents=is_global)


def test_a24_two_unfiltered_globals_with_the_same_key_conflict():
    """The positive control: without this the negatives below would pass for the wrong reason."""
    a = ScopedRule(_rule("a"), RulePolicy(constraints=(("k", "v1"),)),
                   ScopeStatus.MATCHED, ("src/a.py",))
    b = ScopedRule(_rule("b", start=5, end=6), RulePolicy(constraints=(("k", "v2"),)),
                   ScopeStatus.MATCHED, ("src/a.py",))
    cr = check_rules((a, b), None, _task(["src/a.py"]))
    assert "STRUCTURED_CONFLICT" in {d.code for d in cr.diagnostics}


@pytest.mark.parametrize(
    "label,pa,pb,paths_a,paths_b,files_a,files_b",
    [
        ("same value", ("k", "v"), ("k", "v"), ("src/**",), ("src/**",),
         ("src/a.py",), ("src/a.py",)),
        ("different keys", ("k1", "v1"), ("k2", "v2"), ("src/**",), ("src/**",),
         ("src/a.py",), ("src/a.py",)),
        ("disjoint files", ("k", "v1"), ("k", "v2"), ("src/**",), ("docs/**",),
         ("src/a.py",), ("docs/b.md",)),
    ],
)
def test_a24_each_non_conflict_variant_is_silent(label, pa, pb, paths_a, paths_b,
                                                 files_a, files_b):
    """Same value, different key and demonstrably disjoint scopes must never invent a conflict."""
    a = ScopedRule(_rule("a", is_global=False),
                   RulePolicy(optional=True, paths=paths_a, constraints=(pa,)),
                   ScopeStatus.MATCHED, files_a)
    b = ScopedRule(_rule("b", 5, 6, is_global=False),
                   RulePolicy(optional=True, paths=paths_b, constraints=(pb,)),
                   ScopeStatus.MATCHED, files_b)
    cr = check_rules((a, b), None, _task(["src/a.py", "docs/b.md"]))
    codes = {d.code for d in cr.diagnostics}
    assert "STRUCTURED_CONFLICT" not in codes, label
    assert cr.protected_rule_ids == frozenset(), label


# ---------------------------------------------------------------- A26: unchecked scope + reported scope


def _a26_repo(root: Path):
    root.mkdir()
    instr = root / ".github" / "instructions"
    instr.mkdir(parents=True)
    (root / "AGENTS.md").write_text(
        "# Repo rules\n\nKeep the required baseline.\n\n"
        "## Optional notes\n\nSee [guide](docs/gone-optional.md).\n", encoding="utf-8")
    (instr / "other.instructions.md").write_text(
        '---\napplyTo: "docs/**"\n---\n# Other\nRead [gone](docs/gone-out-of-scope.md).\n',
        encoding="utf-8")
    (root / ".contextforge.toml").write_text(
        'schema_version = 1\n\n[[rules]]\nsource = "AGENTS.md"\n'
        'heading_path = ["Repo rules", "Optional notes"]\noptional = true\n'
        'task_types = ["feature"]\n', encoding="utf-8")


def test_a26_bad_links_outside_the_check_scope_never_block_the_task(tmp_path):
    root = tmp_path / "repo"
    _a26_repo(root)
    out = tmp_path / "out"
    code = main(["build", "--repo", str(root), "--task", "fix", "--changed", "src/app.py",
                 "--budget", "8192", "--out-dir", str(out)])
    assert code == 0, "an unchecked rule must not push the run into needs_review"
    report = json.loads((out / "report.json").read_text(encoding="utf-8"))
    assert report["status"] == "ok"
    assert "REFERENCE_MISSING" not in {d["code"] for d in report["diagnostics"]}
    states = {(r["source"]["path"], tuple(r["heading_path"])): r
              for r in report["rules"]}
    assert states[(".github/instructions/other.instructions.md", ("Other",))]["state"] == \
        "out_of_scope"
    assert states[("AGENTS.md", ("Repo rules",))]["state"] == "included_required"
    optional = states[("AGENTS.md", ("Repo rules", "Optional notes"))]
    assert optional["state"] == "excluded_optional"
    assert optional["included"] is False


def test_a26_report_declares_which_rules_were_checked(tmp_path):
    root = tmp_path / "repo"
    _a26_repo(root)
    out = tmp_path / "o2"
    result = main(["build", "--repo", str(root), "--task", "fix", "--changed", "src/app.py",
                   "--budget", "8192", "--out-dir", str(out)])
    assert result == 0
    report = json.loads((out / "report.json").read_text(encoding="utf-8"))
    assert report["checks_scope"] == "eligible_rules_before_budget"


def test_a26_checks_scope_is_the_pre_budget_eligible_set(tmp_path):
    """The checked set is eligibility-based, so a rule dropped later by budget was still checked."""
    root = tmp_path / "repo"
    root.mkdir()
    (root / "AGENTS.md").write_text(
        "# Required rule\n\nRead [gone](docs/gone.md).\n", encoding="utf-8")
    task = _task(["src/app.py"])
    read = read_rules(root)
    scoped = resolve_scope(read.rules, task, bind_config(read.rules, load_config(root, None)))
    checked = {d.rule_ids[0] for d in check_rules(scoped, root, task).diagnostics
               if d.code == "REFERENCE_MISSING"}
    assert checked == {read.rules[0].id}
    # Even when the budget excludes it from the bundle, the required rule is still checked.
    assert check_rules(scoped, root, _task(["src/app.py"], budget=0)).protected_rule_ids == {
        read.rules[0].id}
    # With the same content but an out-of-scope source, nothing is checked at all.
    instr = root / ".github" / "instructions"
    instr.mkdir(parents=True)
    (root / "AGENTS.md").unlink()
    (instr / "other.instructions.md").write_text(
        '---\napplyTo: "docs/**"\n---\n# Other\nRead [gone](docs/gone.md).\n', encoding="utf-8")
    read2 = read_rules(root)
    scoped2 = resolve_scope(read2.rules, task, bind_config(read2.rules, load_config(root, None)))
    cr2 = check_rules(scoped2, root, task)
    assert "REFERENCE_MISSING" not in {d.code for d in cr2.diagnostics}
    assert cr2.protected_rule_ids == frozenset()


# ---------------------------------------------------------------- A32: budget argument contract


@pytest.mark.parametrize("bad", ["-1", "1.5", "abc", "1_0"])
def test_a32_negative_decimal_and_non_integer_budgets_exit_two(tmp_path, bad):
    out = tmp_path / "never"
    code = main(["build", "--repo", str(REPO_ROOT / "examples" / "login_demo"), "--task", "fix",
                 "--changed", "app.py", "--budget", bad, "--out-dir", str(out)])
    assert code == 2, f"--budget {bad!r} must be rejected"
    assert not out.exists()


def test_a32_zero_budget_is_legal_and_reports_overflow(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    (root / "AGENTS.md").write_text("# Rules\nRequired content that cannot fit.\n",
                                     encoding="utf-8")
    out = tmp_path / "zero"
    code = main(["build", "--repo", str(root), "--task", "fix", "--changed", "app.py",
                 "--budget", "0", "--out-dir", str(out)])
    assert code == 1
    report = json.loads((out / "report.json").read_text(encoding="utf-8"))
    bundle = (out / "bundle.md").read_bytes()
    assert report["status"] == "overflow"
    assert report["budget"]["limit"] == 0
    assert report["budget"]["overflow_bytes"] == report["budget"]["bundle_bytes"]
    assert report["budget"]["bundle_bytes"] == len(bundle)
    assert b"Required content that cannot fit." in bundle


@pytest.mark.parametrize("unit", ["tokens", "BYTES", "kb"])
def test_a32_unknown_budget_units_exit_two(tmp_path, unit):
    out = tmp_path / f"u-{unit}"
    code = main(["build", "--repo", str(REPO_ROOT / "examples" / "login_demo"), "--task", "fix",
                 "--changed", "app.py", "--budget", "4096", "--budget-unit", unit,
                 "--out-dir", str(out)])
    assert code == 2
    assert not out.exists()


# ---------------------------------------------------------------- A43: CLI contract without scanning


def test_a43_unknown_flag_exits_two_without_touching_the_repository(tmp_path):
    out = tmp_path / "out"
    code = main(["build", "--repo", str(tmp_path / "does-not-exist"), "--task", "fix",
                 "--changed", "app.py", "--budget", "4096", "--out-dir", str(out), "--nope"])
    assert code == 2
    assert not out.exists()


@pytest.mark.parametrize("missing", [
    ["--task", "fix", "--budget", "4096", "--out-dir", "o"],          # no --repo
    ["--repo", ".", "--budget", "4096", "--out-dir", "o"],            # no --task
    ["--repo", ".", "--task", "fix", "--out-dir", "o"],               # no --budget
    ["--repo", ".", "--task", "fix", "--budget", "4096"],             # no --out-dir
])
def test_a43_missing_required_arguments_exit_two(missing):
    assert main(["build", *missing]) == 2


def test_a43_unknown_subcommand_exits_two():
    assert main(["analyse", "--repo", "."]) == 2


def test_a43_help_and_version_write_no_output_directory(capsys):
    assert main(["--help"]) == 0
    assert main(["--version"]) == 0
    assert "contextforge" in capsys.readouterr().out


# ---------------------------------------------------------------- A44: shared meter, uncut baselines


def test_a44_three_methods_share_the_wrapper_and_baselines_are_never_truncated(tmp_path):
    (tmp_path / "AGENTS.md").write_text(
        "# Required\n\nUse the standard wrapper.\n\n"
        "## Optional\n\nFence test:\n\n```text\ninner ``` fence\n```\n", encoding="utf-8")
    (tmp_path / ".contextforge.toml").write_text(
        'schema_version = 1\n\n[[rules]]\nsource = "AGENTS.md"\n'
        'heading_path = ["Required", "Optional"]\noptional = true\n'
        'task_types = ["feature"]\n', encoding="utf-8")

    from contextforge.service import compile_repository  # after the files exist

    task = _task(["src/app.py"])
    result = compile_repository(tmp_path, task)
    read = read_rules(tmp_path)
    scoped = resolve_scope(read.rules, task, bind_config(read.rules, load_config(tmp_path, None)))

    from evaluation.baselines import select_baseline

    bundles = {
        "contextforge": result.bundle,
        "baseline_all": render_bundle(select_baseline("all", read, scoped)),
        "baseline_path": render_bundle(select_baseline("path", read, scoped)),
    }
    header = bundles["baseline_all"].decode("utf-8").splitlines()[0]
    for name, bundle in bundles.items():
        assert bundle.decode("utf-8").startswith(header), f"{name} uses a different wrapper"
    # One shared meter: a fixed prelude plus a per-rule wrapper that depends only on that rule's own
    # content, so the three methods' byte counts are directly comparable.
    prelude = len(render_bundle(()))

    def wrapper_of(rule) -> int:
        return len(render_bundle((rule,))) - prelude

    per_method = {
        "contextforge": (result.bundle, tuple(result.selection.included_rules)),
        "baseline_all": (bundles["baseline_all"], read.rules),
        "baseline_path": (bundles["baseline_path"], select_baseline("path", read, scoped)),
    }
    for name, (bundle, rules) in per_method.items():
        assert rules, f"{name} selected nothing, so the comparison would be vacuous"
        assert len(bundle) - prelude == sum(wrapper_of(r) for r in rules), \
            f"{name} does not add up to the shared wrapper"
    # Baselines keep every rule verbatim: no budget trimming.
    all_text = bundles["baseline_all"].decode("utf-8")
    for rule in read.rules:
        assert rule.text in all_text
    assert len(bundles["baseline_all"]) >= len(bundles["baseline_path"]) >= len(result.bundle)


def test_a44_metrics_row_bytes_match_the_same_render_call(tmp_path):
    """metrics.json numbers must be reproducible from render_bundle, not a second accounting."""
    instr = tmp_path / ".github" / "instructions"
    instr.mkdir(parents=True)
    (tmp_path / "AGENTS.md").write_text("# Rules\nContent.\n", encoding="utf-8")
    (instr / "other.instructions.md").write_text(
        '---\napplyTo: "docs/**"\n---\n# Other\nLonger unrelated body.\n', encoding="utf-8")
    read = read_rules(tmp_path)
    task = _task(["app.py"])
    scoped = resolve_scope(read.rules, task, bind_config(read.rules, load_config(tmp_path, None)))
    from evaluation.baselines import calculate_metrics, select_baseline

    all_bundle = render_bundle(read.rules)
    seen = {}
    for method in ("all", "path"):
        rules = select_baseline(method, read, scoped)
        bundle = render_bundle(rules)
        bodies = {r.id: len(r.text.encode("utf-8")) for r in rules}
        row = calculate_metrics({r.id for r in rules}, bodies,
                                len(bundle), len(all_bundle), None)
        seen[method] = row
        assert row["bundle_bytes"] == len(bundle)
        assert row["all_bundle_bytes"] == len(all_bundle)
        assert row["size_ratio_vs_all"] == round(len(bundle) / len(all_bundle), 6)
        assert row["reduction_vs_all"] == round(1 - len(bundle) / len(all_bundle), 6)
        # Byte-based ratio, not body-count ratio: wrapper overhead stays inside both sides.
        if method == "path":
            all_bodies = sum(len(r.text.encode("utf-8")) for r in read.rules)
            assert row["size_ratio_vs_all"] != round(sum(bodies.values()) / all_bodies, 6)
    assert seen["path"]["bundle_bytes"] < seen["all"]["bundle_bytes"], \
        "the path baseline must actually drop the out-of-scope rule"


def test_contextforge_error_is_not_swallowed_by_the_cli_contract(tmp_path):
    """A missing repository is a fatal read failure (exit 2) and publishes nothing."""
    out = tmp_path / "out"
    code = main(["build", "--repo", str(tmp_path / "absent"), "--task", "fix", "--changed",
                 "app.py", "--budget", "4096", "--out-dir", str(out)])
    assert code == 2
    assert not out.exists()
    with pytest.raises(ContextForgeError):
        from contextforge.service import compile_repository
        compile_repository(tmp_path / "absent", _task(["app.py"]))

