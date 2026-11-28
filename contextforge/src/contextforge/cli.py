"""Argparse CLI and exit-code mapping (spec section 4).

Exit codes: 0 success, 1 complete-but-needs-review/overflow, 2 argument/config/read/security/write failure.
The ``build`` handler wires together :func:`contextforge.service.compile_repository` and
:func:`contextforge.output.write_outputs` (added in T7).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from . import __version__
from .errors import ContextForgeError
from .models import TaskSpec, TaskType

_TASK_CHOICES = [t.value for t in TaskType]
_DIGITS = re.compile(r"[0-9]+")


def _positive_int(text: str) -> int:
    # ``int()`` alone also accepts ``1_0``, ``+5`` and surrounding whitespace, so a budget that a
    # shell or a hand-written script did not mean literally would be applied. Only plain digits pass.
    if not _DIGITS.fullmatch(text):
        raise argparse.ArgumentTypeError(f"must be a non-negative integer, got {text!r}")
    return int(text)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="contextforge",
        description="Compile task-relevant repository instructions into a traceable bundle.",
    )
    parser.add_argument("--version", action="version", version=f"contextforge {__version__}")
    sub = parser.add_subparsers(dest="command", required=False)

    b = sub.add_parser("build", help="Build an instruction bundle for a repository and task.")
    b.add_argument("--repo", required=True, help="Repository root directory to analyze.")
    b.add_argument("--task", required=True, choices=_TASK_CHOICES, help="Task category.")
    b.add_argument("--changed", action="append", dest="changed_list", default=None,
                   help="A repository-relative changed file (repeatable).")
    b.add_argument("--changed-files", dest="changed_files", default=None,
                   help="Path to a JSON array of changed file paths (mutually exclusive with --changed).")
    b.add_argument("--budget", required=True, type=_positive_int, help="Byte budget (integer >= 0).")
    b.add_argument("--budget-unit", dest="budget_unit", default="bytes",
                   help="Budget unit; only 'bytes' is supported.")
    b.add_argument("--config", dest="config", default=None,
                   help="Repository-relative TOML config path (default .contextforge.toml).")
    b.add_argument("--out-dir", dest="out_dir", required=True,
                   help="Output directory; must not already exist.")
    v = sub.add_parser("verify", help="Verify a report/bundle pair without modifying files.")
    v.add_argument("--report", required=True, help="Path to report.json produced by v0.2+.")
    v.add_argument("--bundle", required=True, help="Path to its bundle.md.")
    return parser


def _make_task(args: argparse.Namespace) -> TaskSpec:
    from . import paths as _paths
    from .cli_inputs import load_changed_files  # split to keep helpers testable

    changed = load_changed_files(args.changed_list, args.changed_files)
    changed_files = _paths.normalize_path_list(changed)
    return TaskSpec(
        task_type=TaskType(args.task),
        changed_files=changed_files,
        budget=args.budget,
        budget_unit=args.budget_unit,
    )


def _run_build(args: argparse.Namespace) -> int:
    from . import paths as _paths
    from .output import write_outputs
    from .service import compile_repository

    if args.budget_unit != "bytes":
        raise ContextForgeError("BUDGET_UNIT_UNSUPPORTED", f"unsupported budget unit: {args.budget_unit!r}")
    task = _make_task(args)
    root = Path(args.repo)
    if not root.is_dir():
        raise ContextForgeError("REPO_NOT_FOUND", f"repo is not a readable directory: {args.repo}")
    # Reject an illegal output location before compiling, so a rejected run publishes nothing (A42).
    out_dir = Path(args.out_dir)
    _paths.validate_output_dir(root, out_dir)
    result = compile_repository(root, task, args.config)
    write_outputs(out_dir, result.bundle, result.report)
    return result.exit_code


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:  # argparse handles --help (0) and errors (2)
        return int(exc.code) if exc.code is not None else 0
    if args.command is None:
        parser.print_help(sys.stderr)
        return 2
    try:
        if args.command == "build":
            return _run_build(args)
        if args.command == "verify":
            import json

            from .verify import verify_pair
            result = verify_pair(Path(args.report), Path(args.bundle))
            print(json.dumps(result, sort_keys=True))
            return 0
        parser.error(f"unknown command {args.command!r}")  # -> exit 2
        return 2
    except ContextForgeError as exc:
        print(f"error: {exc.code}: {exc.message}", file=sys.stderr)
        return 2
    except Exception as exc:  # noqa: BLE001 - last-resort guard
        print(f"error: INTERNAL_ERROR: {exc}", file=sys.stderr)
        return 2


def console_main() -> None:
    sys.exit(main())
