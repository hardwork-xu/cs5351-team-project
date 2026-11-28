"""Required protection and accurate UTF-8 byte budget (T6).
Matrix A15, A16, A23, A27-A32, A34.
"""

from unittest.mock import patch

from contextforge import scope
from contextforge.checks import check_rules
from contextforge.config import bind_config, load_config
from contextforge.models import RuleState, TaskSpec, TaskType
from contextforge.readers import read_rules
from contextforge.render import render_bundle
from contextforge.scope import resolve_scope
from contextforge.selector import select_rules
from contextforge.service import compile_repository


def _task(files, budget):
    return TaskSpec(task_type=TaskType.FIX, changed_files=tuple(files), budget=budget)


def _pipeline(tmp_path, files, budget, config_text=None):
    if config_text is not None:
        (tmp_path / ".contextforge.toml").write_text(config_text, encoding="utf-8")
    read = read_rules(tmp_path)
    policies = bind_config(read.rules, load_config(tmp_path, None))
    task = _task(files, budget)
    scoped = resolve_scope(read.rules, task, policies)
    checks = check_rules(scoped, tmp_path, task)
    return read, scoped, checks, select_rules(scoped, task, checks)


def _included_ids(result):
    return {r.id for r in result.included_rules}


def _state(result, rid):
    return next(d.state for d in result.decisions if d.rule.id == rid)


def test_compile_matches_optional_policy_once_across_checks_and_selection(tmp_path):
    (tmp_path / "AGENTS.md").write_text(
        "# Review\nSee [guide](missing.md).\n", encoding="utf-8"
    )
    (tmp_path / ".contextforge.toml").write_text(
        'schema_version = 1\n[[rules]]\nsource = "AGENTS.md"\n'
        'heading_path = ["Review"]\noptional = true\npaths = ["src/*.py"]\n',
        encoding="utf-8",
    )
    with patch.object(scope, "glob_match", wraps=scope.glob_match) as match:
        result = compile_repository(tmp_path, _task(["src/app.py"], budget=0))

    decision, = result.selection.decisions
    assert decision.effective_files == ("src/app.py",)
    assert decision.state is RuleState.NEEDS_REVIEW
    assert decision.included
    assert "protected_check" in decision.reason_codes
    assert any(d.code == "REFERENCE_MISSING" for d in result.diagnostics)
    match.assert_called_once_with("src/*.py", "src/app.py")


def test_required_content_kept_one_byte_over(tmp_path):
    (tmp_path / "AGENTS.md").write_text("# Rules\n必须运行测试。\n", encoding="utf-8")
    read = read_rules(tmp_path)
    full = len(render_bundle(read.rules))
    *_, res = _pipeline(tmp_path, ["app.py"], full - 1)
    assert res.overflow_bytes == 1
    assert res.bundle_bytes == full
    assert _included_ids(res) == {r.id for r in read.rules}
    assert _state(res, read.rules[0].id) is RuleState.INCLUDED_REQUIRED


def test_required_exact_fit_within_budget(tmp_path):
    (tmp_path / "AGENTS.md").write_text("# Rules\nbody text here\n", encoding="utf-8")
    read = read_rules(tmp_path)
    full = len(render_bundle(read.rules))
    *_, res = _pipeline(tmp_path, ["app.py"], full)
    assert res.overflow_bytes == 0
    assert res.bundle_bytes == full
    assert res.required_bundle_bytes == full


def test_zero_budget_still_reports_required_overflow(tmp_path):
    (tmp_path / "AGENTS.md").write_text("# Rules\nkeep me\n", encoding="utf-8")
    read = read_rules(tmp_path)
    full = len(render_bundle(read.rules))
    *_, res = _pipeline(tmp_path, ["app.py"], 0)
    assert res.overflow_bytes == full
    assert _included_ids(res) == {r.id for r in read.rules}


def test_optional_skipped_when_required_overflow(tmp_path):
    (tmp_path / "AGENTS.md").write_text(
        "# Rules\nrequired body\n# Opt\noptional body chunk\n", encoding="utf-8"
    )
    cfg = (
        'schema_version = 1\n'
        '[[rules]]\nsource = "AGENTS.md"\n'
        'heading_path = ["Opt"]\noptional = true\npriority = 50\n'
    )
    read = read_rules(tmp_path)
    full_required = len(render_bundle([r for r in read.rules if r.heading_path == ("Rules",)]))
    *_, res = _pipeline(tmp_path, ["app.py"], full_required - 1, cfg)
    opt = next(r for r in read.rules if r.heading_path == ("Opt",))
    assert _state(res, opt.id) is RuleState.EXCLUDED_OPTIONAL
    d = next(d for d in res.decisions if d.rule.id == opt.id)
    assert "optional_skipped_required_overflow" in d.reason_codes


def test_greedy_picks_small_after_large_does_not_fit(tmp_path):
    # required block is tiny; two optionals: a huge one first (by order) and a small one.
    big = "# Big\n" + ("x" * 4000) + "\n"
    small = "# Small\nok\n"
    (tmp_path / "AGENTS.md").write_text("# Req\nkeep\n\n" + big + "\n" + small, encoding="utf-8")
    cfg = (
        'schema_version = 1\n'
        '[[rules]]\nsource = "AGENTS.md"\nheading_path = ["Big"]\noptional = true\npriority = 10\n'
        '[[rules]]\nsource = "AGENTS.md"\nheading_path = ["Small"]\noptional = true\npriority = 1\n'
    )
    read = read_rules(tmp_path)
    req = [r for r in read.rules if r.heading_path == ("Req",)]
    base = len(render_bundle(req))
    small_r = next(r for r in read.rules if r.heading_path == ("Small",))
    # budget fits required + small but not the big block
    budget = base + len(render_bundle((small_r,))) - len(render_bundle(()))
    *_, res = _pipeline(tmp_path, ["app.py"], budget, cfg)
    big_r = next(r for r in read.rules if r.heading_path == ("Big",))
    assert _state(res, small_r.id) is RuleState.INCLUDED_OPTIONAL
    d = next(x for x in res.decisions if x.rule.id == big_r.id)
    assert d.state is RuleState.EXCLUDED_OPTIONAL
    assert "optional_budget_exceeded" in d.reason_codes
    assert res.bundle_bytes <= budget


def test_optional_ordering_by_priority_then_path(tmp_path):
    (tmp_path / "AGENTS.md").write_text(
        "# Req\nkeep\n# A\naaa\n# B\nbbb\n", encoding="utf-8"
    )
    cfg = (
        'schema_version = 1\n'
        '[[rules]]\nsource="AGENTS.md"\nheading_path=["A"]\noptional=true\npriority=5\n'
        '[[rules]]\nsource="AGENTS.md"\nheading_path=["B"]\noptional=true\npriority=9\n'
    )
    read = read_rules(tmp_path)
    *_, res = _pipeline(tmp_path, ["app.py"], 100000, cfg)
    # output blocks are sorted by (source_path, start_line, id), not by selection priority
    expected = sorted(res.included_rules, key=lambda r: (r.source.path, r.source.start_line, r.id))
    bundle_ids = [ln.split(" ", 2)[2] for ln in render_bundle(res.included_rules).decode("utf-8").splitlines()
                  if ln.startswith("## Rule ")]
    assert bundle_ids == [r.id for r in expected]
    # higher-priority B and lower-priority A are both within budget and included
    assert _state(res, next(r for r in read.rules if r.heading_path == ("A",)).id) is RuleState.INCLUDED_OPTIONAL
    assert _state(res, next(r for r in read.rules if r.heading_path == ("B",)).id) is RuleState.INCLUDED_OPTIONAL


def test_check_protected_optional_kept_even_over_budget(tmp_path):
    # optional block contains a broken link; it must be protected (needs_review) and kept.
    (tmp_path / "AGENTS.md").write_text(
        "# Req\nkeep\n\n# Opt\nsee [x](docs/gone.md)\n", encoding="utf-8"
    )
    cfg = 'schema_version = 1\n[[rules]]\nsource="AGENTS.md"\nheading_path=["Opt"]\noptional=true\npriority=1\n'
    read = read_rules(tmp_path)
    req = [r for r in read.rules if r.heading_path == ("Req",)]
    base = len(render_bundle(req))
    *_, res = _pipeline(tmp_path, ["app.py"], base, cfg)  # no room beyond required
    opt = next(r for r in read.rules if r.heading_path == ("Opt",))
    assert _state(res, opt.id) is RuleState.NEEDS_REVIEW
    assert opt.id in _included_ids(res)
    assert res.bundle_bytes > base  # protected block still added


def test_every_rule_has_exactly_one_state_and_bundle_matches(tmp_path):
    (tmp_path / "AGENTS.md").write_text(
        "# Req\nkeep\n# Opt1\na\n# Opt2\nb\n", encoding="utf-8"
    )
    cfg = (
        'schema_version = 1\n'
        '[[rules]]\nsource="AGENTS.md"\nheading_path=["Opt1"]\noptional=true\n'
        '[[rules]]\nsource="AGENTS.md"\nheading_path=["Opt2"]\noptional=true\n'
    )
    read = read_rules(tmp_path)
    *_, res = _pipeline(tmp_path, ["app.py"], 90, cfg)
    assert len(res.decisions) == len(read.rules)
    for r in read.rules:
        ds = [d for d in res.decisions if d.rule.id == r.id]
        assert len(ds) == 1
    # included set equals the set of rules rendered in the bundle
    rendered_ids = {ln.split(" ", 2)[2] for ln in
                    render_bundle(res.included_rules).decode("utf-8").splitlines()
                    if ln.startswith("## Rule ")}
    assert rendered_ids == _included_ids(res)
    assert res.bundle_bytes == len(render_bundle(res.included_rules))

