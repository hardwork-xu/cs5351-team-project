"""Build and verify a deterministic, allowlisted course source archive (standard library only).

This collects maintained files, never Git history, environments or runtime logs.
It checks archive integrity, not academic completion, privacy or human approval.
Run only on a stable checkout; concurrent hostile filesystem changes are unsupported.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import zipfile

PREFIX = "contextforge-course-project"
ARCHIVE_NAME = "contextforge-course-project.zip"
ROOT = Path(__file__).resolve().parents[2]
FIXED_DATE = (1980, 1, 1, 0, 0, 0)
MAX_FILE_BYTES = 20 * 1024 * 1024
MAX_TOTAL_BYTES = 128 * 1024 * 1024
MAX_FILES = 2000
DIRECTORIES = (
    "contextforge/src", "contextforge/tests", "contextforge/evaluation", "contextforge/tools",
    "contextforge/examples", "contextforge/docs", "contextforge/evidence", "contextforge/ci", "docs",
)
REQUIRED = (
    "contextforge/README.md", "contextforge/pyproject.toml", "contextforge/MANIFEST.in",
    "contextforge/requirements-dev.lock", "contextforge/src/contextforge/__init__.py",
    "contextforge/src/contextforge/__main__.py", "contextforge/evaluation/cases.json",
    "contextforge/examples/login_demo/AGENTS.md",
)
TOP_FILES = (
    "README.md", "README_ZH.md", "GITHUB-GUIDE.md", "contextforge/README.md",
    "contextforge/README_ZH.md", "contextforge/pyproject.toml", "contextforge/MANIFEST.in",
    "contextforge/requirements-dev.lock", "contextforge/.gitignore",
    ".gitignore", ".github/workflows/contextforge.yml",
    "docs/final/viewer.png",  # Reviewed synthetic screenshot; not arbitrary images.
    # These existing member records have no suffix. Keep their attribution via
    # exact paths without admitting arbitrary extensionless/private files.
    "docs/members/week-04-72610560", "docs/members/week-05-72610560",
    "docs/members/week4-72610374", "docs/members/week5-72610374",
)
SUFFIXES = {".py", ".typed", ".md", ".json", ".toml", ".html", ".txt",
            ".example", ".csv", ".svg", ".tex", ".bib", ".cls", ".pdf", ".pptx"}
EXCLUDED_PARTS = {"__pycache__", "superpowers", "node_modules", "venv", "build", "dist"}


class PackageError(ValueError):
    """An unsafe, incomplete or inconsistent submission was refused."""


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _json(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def _safe_path(path: Path) -> Path:
    path = Path(path)
    if ".." in path.parts:
        raise PackageError("Parent traversal is not allowed")
    path = path.absolute()
    for part in (path, *path.parents):
        try:
            info = part.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0):
            raise PackageError("Links and reparse points are not allowed")
    return path


def _read(path: Path) -> bytes:
    _safe_path(path)
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_FILE_BYTES:
        raise PackageError("Source must be a regular file within the size limit")
    raw = path.read_bytes()
    if len(raw) > MAX_FILE_BYTES:
        raise PackageError("Source grew beyond the size limit")
    return raw


def _excluded(name: str) -> bool:
    lowered = name.lower()
    return (lowered in EXCLUDED_PARTS or lowered.startswith(".") and lowered not in {".github", ".contextforge.toml"}
            or ".private." in lowered or "credential" in lowered
            or lowered.endswith((".key", ".pem", ".p12", ".pfx", ".egg-info")))


def _walk(directory: Path):
    _safe_path(directory)
    for item in sorted(directory.iterdir(), key=lambda p: p.name):
        if _excluded(item.name):
            continue
        _safe_path(item)
        if item.is_dir():
            yield from _walk(item)
        elif item.suffix.lower() in SUFFIXES:
            yield item


def collect_files(repo: Path) -> dict[str, bytes]:
    repo = _safe_path(repo)
    if not repo.is_dir():
        raise PackageError("Repository directory is missing")
    for relative in REQUIRED:
        if not (repo / relative).is_file():
            raise PackageError(f"Required input is missing: {relative}")
    files = {}
    for relative in TOP_FILES:
        path = repo / relative
        if path.exists():
            files[relative] = _read(path)
    for relative in DIRECTORIES:
        directory = repo / relative
        if directory.exists():
            for path in _walk(directory):
                files[path.relative_to(repo).as_posix()] = _read(path)
    if "README.md" in files:
        files["REPOSITORY_README.md"] = files.pop("README.md")
    files["README.md"] = _package_readme()
    if len(files) > MAX_FILES or sum(map(len, files.values())) > MAX_TOTAL_BYTES:
        raise PackageError("Submission exceeds the file-count or total-size limit")
    if len({name.casefold() for name in files}) != len(files):
        raise PackageError("Case-colliding archive paths cannot be extracted portably")
    return dict(sorted(files.items()))


def _package_readme() -> bytes:
    return b"""# ContextForge course submission / CS5351

This package contains the maintained compiler, tests, frozen evaluation inputs,
third-party licenses, human-review materials and available course documents.
The active implementation is **contextforge/**. Preserve that directory layout.

## Install and verify

Python 3.11+ is required. From `contextforge/`:

```text
python -m venv .venv
```

Activate with `.venv\\Scripts\\Activate.ps1` in PowerShell or
`source .venv/bin/activate` on Linux/macOS, then run:

```text
python -m pip install -e ".[dev]"
python -m pytest -q
python -m contextforge build --repo examples/login_demo --task fix --changed src/auth/login.py --budget 4096 --out-dir .contextforge-output/submission-demo
python -m contextforge verify --report .contextforge-output/submission-demo/report.json --bundle .contextforge-output/submission-demo/bundle.md
python -m evaluation.run --cases evaluation/cases.json --output .contextforge-output/submission-synthetic
python -m evaluation.run --cases evaluation/real_cases/real_cases.cases.json --output .contextforge-output/submission-real
```

Use a new output directory for every rerun. For pinned development dependencies,
install `requirements-dev.lock` before installing the package. See
[the application README](contextforge/README.md) for command exit codes and limits.

## Contents and status

- [Final course materials](docs/final/), when supplied in the source checkout.
- [Packaging instructions](docs/SUBMISSION.md).
- [Human-review packet](contextforge/evaluation/human_review/README.md).
- [Course requirements and remaining human work](contextforge/docs/COURSE_PROGRESS.md).
- `source-manifest.json`: every packaged file's exact byte count and SHA-256.

Human review, personal reflections, meeting attendance and academic submission
are not completed by building this ZIP. Use the dated course documents to assess
what was actually done. Blank forms remain blank. Existing member attribution is
preserved; this is not a claim of sole authorship.

Maintained historical evidence is retained with its original dates. The source
Git history, old `week4_` prototype, virtual environments, build outputs,
local settings and temporary runtime logs are excluded. Some historical provenance links
refer to the complete repository: https://github.com/hardwork-xu/cs5351-team-project
The original root README is retained as `REPOSITORY_README.md` when available.

Before upload, independently review the final content for private information.
Checksums detect changes; they do not prove authenticity or absence of secrets.
"""


def package_submission(repo: Path, output: Path) -> None:
    repo, output = _safe_path(repo), _safe_path(output)
    if output.exists():
        raise PackageError("Output already exists; choose a new directory")
    if output == repo or any(output.is_relative_to(repo / name) for name in DIRECTORIES):
        raise PackageError("Output cannot be inside a selected source directory")
    files = collect_files(repo)
    manifest = _json({"schema_version": 1, "archive_prefix": PREFIX,
                      "scope": "maintained course source; integrity check is not human approval",
                      "files": [{"path": path, "bytes": len(raw), "sha256": _sha(raw)}
                                for path, raw in files.items()]})
    output.parent.mkdir(parents=True, exist_ok=True)
    output.mkdir()  # Exclusive reservation; do not overwrite another run.
    created = []
    try:
        archive_path = output / ARCHIVE_NAME
        with archive_path.open("xb") as stream:
            created.append(archive_path)
            with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_STORED) as archive:
                for relative, raw in sorted({**files, "source-manifest.json": manifest}.items()):
                    info = zipfile.ZipInfo(f"{PREFIX}/{relative}", date_time=FIXED_DATE)
                    info.create_system = 3
                    info.external_attr = (stat.S_IFREG | 0o644) << 16
                    archive.writestr(info, raw)
        for name, raw in (
            ("source-manifest.json", manifest),
            ("SHA256SUMS", f"{_sha(archive_path.read_bytes())}  {ARCHIVE_NAME}\n{_sha(manifest)}  source-manifest.json\n".encode()),
        ):
            path = output / name
            with path.open("xb") as stream:
                created.append(path)
                stream.write(raw)
        verify_submission(output)
    except Exception:
        # Remove only our reserved files, never recurse into an arbitrary path.
        for path in reversed(created):
            path.unlink()
        output.rmdir()
        raise


def verify_submission(output: Path) -> dict:
    output = _safe_path(output)
    manifest_raw = _read(output / "source-manifest.json")
    manifest = json.loads(manifest_raw.decode("utf-8"))
    archive_path = _safe_path(output / ARCHIVE_NAME)
    if not stat.S_ISREG(archive_path.lstat().st_mode) or archive_path.stat().st_size > MAX_TOTAL_BYTES + 2 * 1024 * 1024:
        raise PackageError("Archive must be a regular file within the size limit")
    checksum = f"{_sha(archive_path.read_bytes())}  {ARCHIVE_NAME}\n{_sha(manifest_raw)}  source-manifest.json\n".encode()
    if _read(output / "SHA256SUMS") != checksum:
        raise PackageError("Checksum mismatch")
    if not isinstance(manifest, dict) or manifest.get("schema_version") != 1 or manifest.get("archive_prefix") != PREFIX:
        raise PackageError("Unsupported source manifest")
    entries = manifest.get("files")
    if not isinstance(entries, list) or not entries:
        raise PackageError("Source manifest has no file inventory")
    for item in entries:
        if (not isinstance(item, dict) or set(item) != {"path", "bytes", "sha256"}
                or not isinstance(item["path"], str) or type(item["bytes"]) is not int
                or item["bytes"] < 0 or not isinstance(item["sha256"], str)
                or not re.fullmatch(r"[0-9a-f]{64}", item["sha256"])):
            raise PackageError("Malformed source manifest entry")
    expected = {f"{PREFIX}/{item['path']}": item for item in entries}
    if (len(expected) != len(entries) or len(entries) > MAX_FILES
            or len({name.casefold() for name in expected}) != len(entries)
            or f"{PREFIX}/source-manifest.json" in expected):
        raise PackageError("Duplicate paths or too many manifest entries")
    with zipfile.ZipFile(archive_path) as archive:
        names = archive.namelist()
        if len(set(names)) != len(names) or set(names) != set(expected) | {f"{PREFIX}/source-manifest.json"}:
            raise PackageError("Archive inventory mismatch")
        total = 0
        for info in archive.infolist():
            parts = info.filename.split("/")
            if (parts[0] != PREFIX or any(p in {"", ".", ".."} for p in parts)
                    or "\\" in info.filename or ":" in info.filename
                    or any(ord(c) < 32 or ord(c) == 127 for c in info.filename)
                    or not stat.S_ISREG(info.external_attr >> 16)
                    or info.file_size > MAX_FILE_BYTES):
                raise PackageError("Unsafe archive member")
            total += info.file_size
            if total > MAX_TOTAL_BYTES:
                raise PackageError("Archive expands beyond the size limit")
            raw = archive.read(info)
            if info.filename == f"{PREFIX}/source-manifest.json":
                if raw != manifest_raw:
                    raise PackageError("Embedded manifest mismatch")
            else:
                item = expected[info.filename]
                if len(raw) != item["bytes"] or _sha(raw) != item["sha256"]:
                    raise PackageError("Source entry hash mismatch")
    return {"files": len(entries), "archive_sha256": _sha(archive_path.read_bytes()), "verified": True}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=ROOT, help="repository root (defaults to this checkout)")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--output", type=Path, help="new directory for archive and checksums")
    mode.add_argument("--verify", type=Path, help="existing output directory; read-only integrity check")
    args = parser.parse_args(argv)
    try:
        if args.output is not None:
            package_submission(args.repo, args.output)
        result = verify_submission(args.output if args.output is not None else args.verify)
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile) as exc:
        parser.exit(2, f"Submission refused: {exc}\n")
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
