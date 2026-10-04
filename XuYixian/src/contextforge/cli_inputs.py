"""Reading of the mutually-exclusive --changed / --changed-files inputs (spec section 4.1)."""

from __future__ import annotations

import json
from pathlib import Path

from . import paths
from .errors import ContextForgeError

MAX_CHANGED_FILES_BYTES = 1024 * 1024


def load_changed_files(changed_list: list[str] | None, changed_files_path: str | None) -> list[str]:
    both_given = bool(changed_list) and changed_files_path is not None
    neither_given = not changed_list and changed_files_path is None
    if both_given:
        raise ContextForgeError("CHANGED_ARGS_EXCLUSIVE", "provide either --changed or --changed-files, not both")
    if neither_given:
        raise ContextForgeError("CHANGED_ARGS_MISSING", "one of --changed or --changed-files is required")
    if changed_list:
        return list(changed_list)
    p = Path(changed_files_path)
    paths.assert_no_link_components(p, "CHANGED_FILES_UNREADABLE")
    paths.assert_regular_file(p, "CHANGED_FILES_UNREADABLE")
    try:
        with open(p, "rb") as fh:
            raw = fh.read(MAX_CHANGED_FILES_BYTES + 1)
    except OSError as exc:
        raise ContextForgeError("CHANGED_FILES_UNREADABLE", f"cannot read {changed_files_path}: {exc}") from exc
    if len(raw) > MAX_CHANGED_FILES_BYTES:
        raise ContextForgeError("RESOURCE_LIMIT", f"changed-file list exceeds {MAX_CHANGED_FILES_BYTES} bytes")
    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as exc:
        raise ContextForgeError("CHANGED_FILES_INVALID_JSON", f"{changed_files_path} is not a valid JSON array: {exc}") from exc
    if not isinstance(data, list) or any(not isinstance(x, str) for x in data):
        raise ContextForgeError("CHANGED_FILES_INVALID_JSON", f"{changed_files_path} must contain a JSON array of strings")
    return list(data)
