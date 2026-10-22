"""TOML project configuration loading, schema validation and rule binding (spec section 8).

Uses the standard-library ``tomllib`` (Python 3.11+). Malformed input raises ContextForgeError,
which the CLI converts to exit code 2.
"""

from __future__ import annotations

import hashlib
import tomllib
from pathlib import Path
from typing import Any

from . import paths, scope
from .errors import ContextForgeError
from .models import Config, Rule, RuleOverride, RulePolicy, TaskType

DEFAULT_CONFIG_NAME = ".contextforge.toml"
SUPPORTED_SCHEMA_VERSION = 1
MAX_CONFIG_BYTES = 256 * 1024  # spec 5.3

_VALID_TASKS = {t.value for t in TaskType}


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _check_unknown(table: dict, allowed: set, where: str) -> None:
    extra = set(table) - allowed
    if extra:
        raise ContextForgeError(
            "CONFIG_UNKNOWN_FIELD",
            f"unknown field(s) {sorted(extra)} in {where}",
        )


def _validate_override(raw: Any, index: int) -> RuleOverride:
    where = f"rules[{index}]"
    if not isinstance(raw, dict):
        raise ContextForgeError("CONFIG_INVALID", f"{where} must be a table")
    _check_unknown(raw, {"source", "heading_path", "optional", "task_types", "paths", "priority", "constraints"}, where)

    if "source" not in raw:
        raise ContextForgeError("CONFIG_INVALID", f"{where} missing required 'source'")
    source = raw["source"]
    if not isinstance(source, str):
        raise ContextForgeError("CONFIG_INVALID", f"{where}.source must be a string")
    try:
        source = paths.normalize_rel_path(source)
    except ContextForgeError as exc:
        raise ContextForgeError("CONFIG_INVALID", f"{where}.source is invalid: {exc.message}") from exc

    if "heading_path" not in raw:
        raise ContextForgeError("CONFIG_INVALID", f"{where} missing required 'heading_path'")
    hp = raw["heading_path"]
    if not isinstance(hp, list) or any(not isinstance(x, str) for x in hp):
        raise ContextForgeError("CONFIG_INVALID", f"{where}.heading_path must be a list of strings")

    optional = raw.get("optional", False)
    if not isinstance(optional, bool):
        raise ContextForgeError("CONFIG_INVALID", f"{where}.optional must be a boolean")

    priority = raw.get("priority", 0)
    if not _is_int(priority) or not (0 <= priority <= 100):
        raise ContextForgeError("CONFIG_INVALID", f"{where}.priority must be an integer 0-100")

    task_types = raw.get("task_types")
    paths_list = raw.get("paths")

    if task_types is not None:
        if not isinstance(task_types, list) or not task_types or any(not isinstance(x, str) for x in task_types):
            raise ContextForgeError("CONFIG_INVALID", f"{where}.task_types must be a non-empty list of strings")
        bad = sorted(set(task_types) - _VALID_TASKS)
        if bad:
            raise ContextForgeError("CONFIG_INVALID", f"{where}.task_types has undefined task(s): {bad}")
    if paths_list is not None:
        if not isinstance(paths_list, list) or not paths_list or any(not isinstance(x, str) for x in paths_list):
            raise ContextForgeError("CONFIG_INVALID", f"{where}.paths must be a non-empty list of strings")
        normalized_patterns = []
        for p in paths_list:
            try:
                normalized = paths.normalize_rel_path(p)
            except ContextForgeError as exc:
                raise ContextForgeError("CONFIG_INVALID", f"{where}.paths invalid {p!r}: {exc.message}") from exc
            # An illegal pattern in user configuration is a fatal input error, unlike an unknown
            # pattern in an input file's frontmatter, which degrades conservatively (spec 8).
            if not scope.pattern_supported(p):
                raise ContextForgeError(
                    "CONFIG_INVALID",
                    f"{where}.paths {p!r} is outside the supported glob subset",
                )
            normalized_patterns.append(normalized)
        paths_list = normalized_patterns

    # Filtering requires explicit optional=true (A19).
    if (task_types is not None or paths_list is not None) and not optional:
        raise ContextForgeError(
            "CONFIG_FILTER_REQUIRES_OPTIONAL",
            f"{where} sets task_types/paths but is not optional=true",
        )

    constraints = raw.get("constraints")
    constraint_pairs: tuple[tuple[str, str], ...] = ()
    if constraints is not None:
        if not isinstance(constraints, dict):
            raise ContextForgeError("CONFIG_INVALID", f"{where}.constraints must be a table")
        for k, v in constraints.items():
            if not isinstance(k, str) or not isinstance(v, str) or v == "":
                raise ContextForgeError(
                    "CONFIG_INVALID",
                    f"{where}.constraints needs string keys and non-empty string values",
                )
        constraint_pairs = tuple(sorted((k, v) for k, v in constraints.items()))

    return RuleOverride(
        source=source,
        heading_path=tuple(hp),
        optional=optional,
        task_types=tuple(task_types) if task_types else (),
        paths=tuple(paths_list) if paths_list else (),
        priority=priority,
        constraints=constraint_pairs,
        index=index,
    )


def load_config(root: Path, config_relpath: str | None) -> Config:
    """Load and validate ``.contextforge.toml`` (or an explicit relative path)."""
    rel = config_relpath if config_relpath is not None else DEFAULT_CONFIG_NAME
    try:
        rel_norm = paths.normalize_rel_path(rel)
    except ContextForgeError as exc:
        raise ContextForgeError("CONFIG_INVALID", f"config path invalid: {exc.message}") from exc

    cfg_path = root / rel_norm
    # Check links before exists(): a dangling default-config link is unsafe,
    # not the same as an absent optional configuration file.
    paths.assert_no_link_components(cfg_path, "CONFIG_LINK", stop_after=root)
    if not cfg_path.exists():
        if config_relpath is not None:
            raise ContextForgeError("CONFIG_NOT_FOUND", f"explicit config not found: {rel_norm}")
        # Default absent -> conservative empty config.
        return Config(present=False, rel_path=None, raw_sha256=None, schema_version=SUPPORTED_SCHEMA_VERSION, overrides=())

    if cfg_path.is_dir():
        raise ContextForgeError("CONFIG_INVALID", f"config path is a directory: {rel_norm}")
    try:
        paths.assert_no_link_components(cfg_path, "CONFIG_LINK", stop_after=root)
    except ContextForgeError as exc:
        raise ContextForgeError("CONFIG_LINK", f"config path is not safe to read: {exc.message}") from exc

    paths.assert_regular_file(cfg_path, "CONFIG_NOT_REGULAR")

    try:
        with open(cfg_path, "rb") as fh:
            raw = fh.read(MAX_CONFIG_BYTES + 1)
    except OSError as exc:
        raise ContextForgeError("CONFIG_INVALID", f"cannot read config: {exc}") from exc
    if len(raw) > MAX_CONFIG_BYTES:
        raise ContextForgeError("RESOURCE_LIMIT", f"config exceeds {MAX_CONFIG_BYTES} bytes")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ContextForgeError("CONFIG_INVALID", f"config is not valid UTF-8: {exc}") from exc

    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError as exc:
        raise ContextForgeError("CONFIG_PARSE_ERROR", f"invalid TOML: {exc}") from exc

    _check_unknown(data, {"schema_version", "rules"}, "top-level")

    schema_version = data.get("schema_version", SUPPORTED_SCHEMA_VERSION)
    if not _is_int(schema_version):
        raise ContextForgeError("CONFIG_INVALID", "schema_version must be an integer")
    if schema_version != SUPPORTED_SCHEMA_VERSION:
        raise ContextForgeError("CONFIG_UNSUPPORTED_VERSION", f"unsupported schema_version {schema_version}")

    raw_rules = data.get("rules", [])
    if not isinstance(raw_rules, list):
        raise ContextForgeError("CONFIG_INVALID", "rules must be an array")
    overrides = tuple(_validate_override(r, i + 1) for i, r in enumerate(raw_rules))

    # Duplicate config blocks targeting the same source+heading are errors.
    seen: set[tuple[str, tuple[str, ...]]] = set()
    for ov in overrides:
        key = (ov.source, ov.heading_path)
        if key in seen:
            raise ContextForgeError("CONFIG_DUPLICATE_RULE", f"duplicate config for {ov.source} {list(ov.heading_path)}")
        seen.add(key)

    return Config(
        present=True,
        rel_path=rel_norm,
        raw_sha256=hashlib.sha256(raw).hexdigest(),
        schema_version=schema_version,
        overrides=overrides,
    )


def _policy_from_override(ov: RuleOverride) -> RulePolicy:
    return RulePolicy(
        optional=ov.optional,
        task_types=ov.task_types,
        paths=ov.paths,
        priority=ov.priority,
        constraints=ov.constraints,
        config_ref=f"rules[{ov.index}]",
    )


def bind_config(rules: tuple[Rule, ...], config: Config) -> dict[str, RulePolicy]:
    """Match each config override to exactly one discovered rule; return {rule_id: RulePolicy}."""
    default = RulePolicy()
    policies: dict[str, RulePolicy] = {rule.id: default for rule in rules}

    for ov in config.overrides:
        matches = [r for r in rules if r.source.path == ov.source and r.heading_path == ov.heading_path]
        if len(matches) == 0:
            raise ContextForgeError(
                "CONFIG_RULE_NOT_FOUND",
                f"config rules[{ov.index}] matches no discovered block: {ov.source} {list(ov.heading_path)}",
            )
        if len(matches) > 1:
            raise ContextForgeError(
                "CONFIG_RULE_AMBIGUOUS",
                f"config rules[{ov.index}] matches {len(matches)} blocks (duplicate heading): {ov.source} {list(ov.heading_path)}",
            )
        policies[matches[0].id] = _policy_from_override(ov)

    # Every override source must belong to a discovered input file.
    discovered = {r.source.path for r in rules}
    for ov in config.overrides:
        if ov.source not in discovered:
            raise ContextForgeError(
                "CONFIG_SOURCE_NOT_FOUND",
                f"config rules[{ov.index}].source not among inputs: {ov.source}",
            )
    return policies
