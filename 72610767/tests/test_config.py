"""Config loading, schema validation and rule binding (T1). Maps to matrix A17, A18, A19."""

import pytest

from contextforge.config import bind_config, load_config
from contextforge.errors import ContextForgeError
from contextforge.models import Rule, RulePolicy, SourceRef


def _rule(path="AGENTS.md", heading=("Rules",), start=1, end=2, rid="r1"):
    return Rule(
        id=rid,
        source=SourceRef(path, start, end),
        heading_path=heading,
        text="# x\n",
        source_kind="agents",
        scope_spec=None,
        parse_uncertain=False,
    )


def test_default_config_absent_is_conservative(tmp_path):
    cfg = load_config(tmp_path, None)
    assert cfg.present is False
    assert cfg.overrides == ()
    assert cfg.schema_version == 1


def test_explicit_config_missing_is_error(tmp_path):
    with pytest.raises(ContextForgeError):
        load_config(tmp_path, "nope.toml")


def test_valid_optional_override(tmp_path):
    (tmp_path / ".contextforge.toml").write_text(
        'schema_version = 1\n'
        '[[rules]]\n'
        'source = "AGENTS.md"\n'
        'heading_path = ["Rules", "UI"]\n'
        'optional = true\n'
        'task_types = ["feature", "refactor"]\n'
        'paths = ["src/ui/**"]\n'
        'priority = 10\n',
        encoding="utf-8",
    )
    cfg = load_config(tmp_path, None)
    assert cfg.present is True
    ov = cfg.overrides[0]
    assert ov.optional is True and ov.priority == 10
    assert ov.task_types == ("feature", "refactor")


def test_filter_without_explicit_optional_is_error(tmp_path):
    (tmp_path / ".contextforge.toml").write_text(
        'schema_version = 1\n'
        '[[rules]]\n'
        'source = "AGENTS.md"\n'
        'heading_path = ["Rules"]\n'
        'task_types = ["fix"]\n',
        encoding="utf-8",
    )
    with pytest.raises(ContextForgeError):
        load_config(tmp_path, None)


def test_unknown_top_level_field_error(tmp_path):
    (tmp_path / ".contextforge.toml").write_text(
        'schema_version = 1\nnet_access = true\n', encoding="utf-8"
    )
    with pytest.raises(ContextForgeError):
        load_config(tmp_path, None)


def test_unsupported_schema_version(tmp_path):
    (tmp_path / ".contextforge.toml").write_text("schema_version = 2\n", encoding="utf-8")
    with pytest.raises(ContextForgeError):
        load_config(tmp_path, None)


def test_bool_not_accepted_as_priority(tmp_path):
    (tmp_path / ".contextforge.toml").write_text(
        'schema_version = 1\n[[rules]]\nsource = "AGENTS.md"\nheading_path = ["R"]\npriority = true\n',
        encoding="utf-8",
    )
    with pytest.raises(ContextForgeError):
        load_config(tmp_path, None)


def test_invalid_task_enum(tmp_path):
    (tmp_path / ".contextforge.toml").write_text(
        'schema_version = 1\n[[rules]]\nsource = "AGENTS.md"\nheading_path = ["R"]\n'
        'optional = true\ntask_types = ["deploy"]\n',
        encoding="utf-8",
    )
    with pytest.raises(ContextForgeError):
        load_config(tmp_path, None)


def test_bind_default_policy_for_all_rules():
    rules = (_rule(rid="a"), _rule(rid="b"))
    policies = bind_config(rules, _empty_cfg())
    assert policies["a"] == RulePolicy()
    assert policies["b"] == RulePolicy()


def test_bind_no_match_is_error():
    rules = (_rule(heading=("Rules",)),)
    cfg = _cfg_with(source="AGENTS.md", heading=("Missing",))
    with pytest.raises(ContextForgeError):
        bind_config(rules, cfg)


def test_bind_ambiguous_duplicate_heading_is_error():
    rules = (_rule(heading=("Dup",), rid="a"), _rule(heading=("Dup",), rid="b", start=5, end=6))
    cfg = _cfg_with(source="AGENTS.md", heading=("Dup",))
    with pytest.raises(ContextForgeError):
        bind_config(rules, cfg)


def _empty_cfg():
    from contextforge.models import Config
    return Config(present=False, rel_path=None, raw_sha256=None, schema_version=1, overrides=())


def _cfg_with(source, heading, optional=False, priority=0):
    from contextforge.models import Config, RuleOverride
    ov = RuleOverride(
        source=source, heading_path=heading, optional=optional, task_types=(), paths=(),
        priority=priority, constraints=(), index=1,
    )
    return Config(present=True, rel_path=".contextforge.toml", raw_sha256="x", schema_version=1, overrides=(ov,))

