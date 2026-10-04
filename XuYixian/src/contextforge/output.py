"""Atomic paired publishing of bundle.md + report.json (T4, spec section 14).

Never overwrites an existing directory; publishes via same-filesystem directory rename so a
half-written result is never visible; on any failure removes only its own temp directory.
"""

from __future__ import annotations

import os
import shutil
import tempfile
from pathlib import Path

from . import paths
from .errors import ContextForgeError

BUNDLE_NAME = "bundle.md"
REPORT_NAME = "report.json"


def _write_files(tmp: Path, bundle: bytes, report: bytes) -> None:
    for name, data in ((BUNDLE_NAME, bundle), (REPORT_NAME, report)):
        target = tmp / name
        with open(target, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())


def write_outputs(out_dir: Path, bundle: bytes, report: bytes) -> None:
    out_dir = Path(out_dir)
    if out_dir.exists():
        raise ContextForgeError("OUTPUT_EXISTS", f"output directory already exists: {out_dir}")
    if out_dir.parent.is_symlink():
        raise ContextForgeError("OUTPUT_PARENT_LINK", "output parent directory must not be a symlink")

    try:
        out_dir.parent.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise ContextForgeError("OUTPUT_WRITE_ERROR", f"cannot create parent dir: {exc}") from exc

    tmp = Path(tempfile.mkdtemp(prefix="." + out_dir.name + ".tmp.", dir=out_dir.parent))
    try:
        _write_files(tmp, bundle, report)
        # verify what we wrote before publishing
        if (tmp / BUNDLE_NAME).read_bytes() != bundle or (tmp / REPORT_NAME).read_bytes() != report:
            raise ContextForgeError("OUTPUT_VERIFY_FAILED", "written bytes differ from intended output")
        if out_dir.exists():
            raise ContextForgeError("OUTPUT_EXISTS", "output directory appeared during publish; refusing to overwrite")
        os.replace(tmp, out_dir)
    except ContextForgeError:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    except OSError as exc:
        shutil.rmtree(tmp, ignore_errors=True)
        raise ContextForgeError("OUTPUT_WRITE_ERROR", f"failed to publish outputs: {exc}") from exc

