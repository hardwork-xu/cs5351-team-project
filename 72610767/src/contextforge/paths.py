"""Repository-relative path normalization plus boundary and link security checks.

Returned relative paths use forward slashes, no leading './', collapsed separators and are sorted by
Unicode code point. Absolute paths, drive letters, UNC, empty strings, control chars and any '..'
segment are rejected.

The link helpers are the single seam for "is this path entry a symlink or a Windows junction/reparse
point?". They use only APIs available on Python 3.11 (``Path.is_symlink`` plus ``st_file_attributes``)
so changed/config/reference/output entry points all share one implementation (spec 5.2, 5.3, A37).
"""

from __future__ import annotations

import os
import re
import stat as _stat
from pathlib import Path

from .errors import ContextForgeError

_DRIVE_RE = re.compile(r"^[A-Za-z]:")
ROOT_OUTPUT_DIR = ".contextforge-output"


def _has_control(raw: str) -> bool:
    return any(ord(ch) < 32 or ord(ch) == 127 for ch in raw)


def normalize_rel_path(raw: str) -> str:
    """Normalize a single repository-relative path. Raises ContextForgeError on rejected input."""
    if raw is None:
        raise ContextForgeError("PATH_INVALID", "path is None")
    if _has_control(raw):
        raise ContextForgeError("PATH_INVALID", f"path contains control characters: {raw!r}")
    if raw.strip() == "":
        raise ContextForgeError("PATH_INVALID", "path is empty")
    if raw.startswith("//") or raw.startswith("\\\\"):
        raise ContextForgeError("PATH_INVALID", f"UNC path not allowed: {raw!r}")
    if _DRIVE_RE.match(raw):
        raise ContextForgeError("PATH_INVALID", f"drive-letter path not allowed: {raw!r}")
    unified = raw.replace("\\", "/")
    if unified.startswith("/"):
        raise ContextForgeError("PATH_INVALID", f"absolute path not allowed: {raw!r}")
    segments = [seg for seg in unified.split("/") if seg not in ("", ".")]
    if any(seg == ".." for seg in segments):
        raise ContextForgeError("PATH_INVALID", f"'..' segment not allowed: {raw!r}")
    if not segments:
        raise ContextForgeError("PATH_INVALID", f"path has no meaningful segments: {raw!r}")
    return "/".join(segments)


def normalize_path_list(raws) -> tuple[str, ...]:
    """Normalize, de-duplicate and code-point sort a sequence of paths."""
    seen: set[str] = set()
    out: list[str] = []
    for raw in raws:
        norm = normalize_rel_path(raw)
        if norm not in seen:
            seen.add(norm)
            out.append(norm)
    return tuple(sorted(out))


def is_within_dir(candidate: str, directory: str) -> bool:
    """True if ``candidate`` equals or is a descendant of ``directory`` by whole path segments.

    ``src/auth`` must NOT match ``src/author``.
    """
    if directory in ("", "."):
        return True
    cand = candidate.split("/")
    dir_parts = directory.split("/")
    if len(cand) < len(dir_parts):
        return False
    return cand[: len(dir_parts)] == dir_parts


def _abspath(path) -> str:
    return os.path.normcase(os.path.abspath(str(path)))


def same_path(a, b) -> bool:
    return _abspath(a) == _abspath(b)


def is_inside(child, parent) -> bool:
    """True when ``child`` is ``parent`` or below it, by whole normalized path segments."""
    c, p = _abspath(child), _abspath(parent)
    return c == p or c.startswith(p + os.sep)


def is_link_entry(path) -> bool:
    """True for a symlink, Windows junction or any other reparse point."""
    p = Path(str(path))
    try:
        if p.is_symlink():
            return True
    except OSError:  # cannot classify -> treat as unsafe
        return True
    if os.name == "nt":
        try:
            st = os.stat(p, follow_symlinks=False)
        except OSError:
            return False
        return bool(getattr(st, "st_file_attributes", 0) & _stat.FILE_ATTRIBUTE_REPARSE_POINT)
    return False


def assert_regular_file(path, code: str = "INPUT_NOT_REGULAR") -> None:
    """Refuse FIFOs, devices, sockets and links before a potentially blocking read.

    This is a static filesystem check, not a guarantee against another process
    replacing a path between this check and open(). Analyze a stable snapshot.
    """
    try:
        mode = Path(path).lstat().st_mode
    except OSError as exc:
        raise ContextForgeError(code, f"cannot inspect input file {path}: {exc}") from exc
    if not _stat.S_ISREG(mode):
        raise ContextForgeError(code, f"input must be a regular file: {path}")


def assert_no_link_components(path, code: str = "PATH_LINK_COMPONENT", stop_after=None) -> None:
    """Reject when ``path`` or any ancestor up to ``stop_after``/filesystem root is a link.

    Checked before any boundary or target test so a link is never used to hop outside a boundary.
    """
    cur = Path(_abspath(path))
    stop = _abspath(stop_after) if stop_after is not None else None
    while True:
        if is_link_entry(cur):
            raise ContextForgeError(code, f"path passes through a link or junction: {cur}")
        parent = str(cur.parent)
        if parent == str(cur) or (_abspath(parent) == stop if stop else False):
            return
        cur = Path(parent)


def validate_output_dir(repo_root, out_dir) -> None:
    """Output inside the analyzed repository is only allowed under ``.contextforge-output/``.

    Explicit directories outside the repository remain allowed (spec 4.2 / A42). Ancestor links are
    refused so publishing cannot be redirected outside the requested location.
    """
    root = Path(_abspath(repo_root))
    out = Path(_abspath(out_dir))
    if is_inside(out, root):
        if same_path(out, root):
            raise ContextForgeError("OUTPUT_LOCATION_FORBIDDEN",
                                    "output directory must not be the repository root itself")
        rel = Path(os.path.abspath(str(out))).relative_to(Path(os.path.abspath(str(root))))
        if rel.parts[0] != ROOT_OUTPUT_DIR:
            raise ContextForgeError(
                "OUTPUT_LOCATION_FORBIDDEN",
                f"output inside the repository must be under {root / ROOT_OUTPUT_DIR}: {out_dir}",
            )
    assert_no_link_components(out.parent, "OUTPUT_ANCESTOR_LINK")
