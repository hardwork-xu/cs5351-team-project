"""Discovery and reading of the two supported instruction formats (T2, spec sections 5-6).

Produces a read-only snapshot of rules with ORIGINAL physical line numbers, raw byte hashes and
conservative degradation for uncertain frontmatter / reference-style Markdown. Physical lines are LF
only after CRLF/CR normalization, so Unicode line separators inside text never shift a slice.
"""

from __future__ import annotations

import codecs
import hashlib
import json
import os
from pathlib import Path

import yaml
from markdown_it import MarkdownIt

from . import paths
from .errors import ContextForgeError
from .models import Diagnostic, FileRecord, ReadResult, Rule, Severity, SourceRef

EXCLUDED_DIR_NAMES = {".git", ".venv", "venv", "node_modules", "__pycache__"}
ROOT_OUTPUT_DIR = paths.ROOT_OUTPUT_DIR
AGENTS_NAME = "AGENTS.md"
INSTRUCTIONS_SUFFIX = ".instructions.md"
INSTRUCTIONS_ROOT = ".github/instructions"

MAX_FILES = 1_000
MAX_FILE_BYTES = 2 * 1024 * 1024      # 2 MiB
MAX_TOTAL_BYTES = 16 * 1024 * 1024    # 16 MiB

_STR_TAG = "tag:yaml.org,2002:str"
# MarkdownIt keeps per-document state in the supplied environment and parser
# state objects. Reuse the immutable CommonMark rule configuration; every call
# still receives a fresh env from its caller, so definitions cannot leak.
_COMMONMARK = MarkdownIt("commonmark")


def _rule_id(rel_path: str, start: int, end: int, text: str) -> str:
    payload = json.dumps(
        {"source_path": rel_path, "start_line": start, "end_line": end, "text": text},
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _rel_posix(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


def _is_under(dirpath: Path, root: Path, rel_dir: str) -> bool:
    rel = _rel_posix(root, dirpath)
    return rel == rel_dir or rel.startswith(rel_dir + "/")


def lines_keepends(text: str) -> list[str]:
    """Split on LF only, keeping terminators; matches CommonMark after CRLF/CR -> LF."""
    parts = text.split("\n")
    out = [p + "\n" for p in parts[:-1]]
    if parts[-1] != "":
        out.append(parts[-1])
    return out


def _scan_error(error, path=None, exc_info=None):
    # os.walk passes a single OSError, unlike shutil's three-argument onerror.
    # Retain the older injected-walker form for callers exercising that seam.
    exc = exc_info[1] if exc_info else error
    path = path if path is not None else getattr(exc, "filename", "unknown path")
    raise ContextForgeError("INPUT_SCAN_ERROR", f"cannot scan repository directory {path}: {exc}")


def discover_files(root: Path) -> list[str]:
    """Sorted repo-relative POSIX paths of supported input files.

    Any symlink, junction or other reparse point on the walk (directory entries included, even
    excluded names) aborts with INPUT_SYMLINK, and scan errors are fatal rather than silently
    producing an empty repository (spec 5.3 / A37, A38).
    """
    root = Path(root)
    if not root.exists() or not root.is_dir():
        raise ContextForgeError("REPO_NOT_FOUND", f"repository root is not a directory: {root}")
    if paths.is_link_entry(root):
        raise ContextForgeError("INPUT_SYMLINK", f"repository root is itself a link or junction: {root}")
    found: set[str] = set()
    for dirpath_str, dirnames, filenames in os.walk(root, followlinks=False, onerror=_scan_error):
        dirpath = Path(dirpath_str)
        keep = []
        for name in sorted(dirnames):
            full = dirpath / name
            if paths.is_link_entry(full):
                raise ContextForgeError(
                    "INPUT_SYMLINK", f"refusing to traverse link or junction directory: {_rel_posix(root, full)}"
                )
            rel = _rel_posix(root, full)
            if name in EXCLUDED_DIR_NAMES or rel == ROOT_OUTPUT_DIR:
                continue
            keep.append(name)
        dirnames[:] = keep
        for fname in sorted(filenames):
            is_agents = fname == AGENTS_NAME
            is_instr = fname.endswith(INSTRUCTIONS_SUFFIX) and _is_under(dirpath, root, INSTRUCTIONS_ROOT)
            if not (is_agents or is_instr):
                continue
            full = dirpath / fname
            rel = _rel_posix(root, full)
            if paths.is_link_entry(full):
                raise ContextForgeError("INPUT_SYMLINK", f"input file is a link or junction: {rel}")
            found.add(rel)
            if len(found) > MAX_FILES:
                raise ContextForgeError("RESOURCE_LIMIT", f"more than {MAX_FILES} instruction files")
    return sorted(found)


def _read_text(root: Path, rel: str, totals: dict):
    """Bounded read: at most MAX_FILE_BYTES+1 bytes are taken from disk for the size decision."""
    path = root / rel
    try:
        raw = _bounded_read(path, MAX_FILE_BYTES + 1)
    except OSError as exc:
        raise ContextForgeError("INPUT_READ_ERROR", f"cannot read {rel}: {exc}") from exc
    if len(raw) > MAX_FILE_BYTES:
        raise ContextForgeError("RESOURCE_LIMIT", f"{rel} exceeds the {MAX_FILE_BYTES} byte per-file limit")
    totals["bytes"] += len(raw)
    if totals["bytes"] > MAX_TOTAL_BYTES:
        raise ContextForgeError("RESOURCE_LIMIT", f"total input exceeds {MAX_TOTAL_BYTES} bytes")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ContextForgeError("INPUT_DECODE_ERROR", f"{rel} is not valid UTF-8: {exc}") from exc
    had_bom = raw.startswith(codecs.BOM_UTF8)
    if had_bom:
        text = text[1:]
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    return raw, normalized, had_bom, normalized != text


def _bounded_read(path: Path, limit: int) -> bytes:
    paths.assert_regular_file(path)
    with open(path, "rb") as fh:
        return fh.read(limit)


def _md_parse(text: str, env: dict):
    return _COMMONMARK.parse(text, env)


def _reference_urls(env: dict) -> list[str]:
    """Reference-definition hrefs found by the full CommonMark parse (not line regexes)."""
    refs = env.get("references") or {}
    out = []
    for label in sorted(refs):
        entry = refs[label]
        href = entry.get("href") if isinstance(entry, dict) else None
        if isinstance(href, str):
            out.append(href)
    return out


def _frontmatter_applyto(fm_text: str):
    """Return the applyTo string only for a strictly supported frontmatter, else None.

    Token/node level checks: one document, one mapping, exactly one ``applyTo`` string key with a
    resolved string value, and no anchor, alias or explicit tag anywhere. Anything uncertain
    degrades the whole file instead of silently narrowing scope (spec 6.2 / A09, A10).
    """
    try:
        tokens = list(yaml.scan(fm_text, Loader=yaml.SafeLoader))
        events = list(yaml.parse(fm_text, Loader=yaml.SafeLoader))
        # The supported schema is one flat mapping of scalar strings. Reject
        # nested collections before the recursive composer can hit its stack
        # limit; unsupported frontmatter stays a protected whole-file block.
        if sum(isinstance(e, yaml.MappingStartEvent) for e in events) != 1:
            return None
        if any(isinstance(e, yaml.SequenceStartEvent) for e in events):
            return None
        node = yaml.compose(fm_text, Loader=yaml.SafeLoader)
    except (yaml.YAMLError, RecursionError):
        return None
    if sum(1 for e in events if isinstance(e, yaml.DocumentStartEvent)) != 1:
        return None
    if any(isinstance(t, (yaml.AnchorToken, yaml.AliasToken, yaml.TagToken)) for t in tokens):
        return None
    if not isinstance(node, yaml.MappingNode) or len(node.value) != 1:
        return None
    key_node, value_node = node.value[0]
    if not isinstance(key_node, yaml.ScalarNode) or not isinstance(value_node, yaml.ScalarNode):
        return None
    if key_node.tag != _STR_TAG or key_node.value != "applyTo":
        return None
    if value_node.tag != _STR_TAG or not value_node.value.strip():
        return None
    return value_node.value


def _parse_instructions(text: str):
    """Return (line_offset, apply_spec, blocks, degrade_reason, frontmatter_meta).

    ``frontmatter_meta`` is ``(start_line, end_line, verbatim_text)`` for a strictly supported
    frontmatter block; the verbatim text keeps the delimiters out but every inner line intact.
    """
    lines = lines_keepends(text)
    if not lines or lines[0].rstrip("\n") != "---":
        return 0, None, None, "MISSING_FRONTMATTER", None
    close = None
    for k in range(1, len(lines)):
        if lines[k].rstrip("\n") == "---":
            close = k
            break
    if close is None:
        return 0, None, None, "UNCLOSED_FRONTMATTER", None
    fm_text = "".join(lines[1:close])
    apply_spec = _frontmatter_applyto(fm_text)
    if apply_spec is None:
        return 0, None, None, "INVALID_OR_UNSUPPORTED_FRONTMATTER", None
    offset = close + 1
    body = "".join(lines[offset:])
    meta = (1, close + 1, fm_text)
    return offset, apply_spec, _split_heading_blocks(body, offset), None, meta


def _split_heading_blocks(text: str, line_offset: int, tokens=None):
    """Return [(start_line, end_line, heading_path, block_text)] with 1-based original line numbers.

    Concatenating the blocks in source order reproduces ``text`` exactly, including blank lines that
    precede the first heading (they fold into the first block rather than being dropped).
    """
    if text.strip() == "":
        return []
    lines = lines_keepends(text)
    n = len(lines)
    if tokens is None:
        tokens = _md_parse(text, {})

    events = []
    for i, t in enumerate(tokens):
        if t.type == "heading_open" and t.level == 0 and t.map:
            level = int(t.tag[1:])
            title = ""
            if i + 1 < len(tokens) and tokens[i + 1].type == "inline":
                title = tokens[i + 1].content
            events.append([t.map[0], level, title])

    blocks = []
    if not events:
        return [(line_offset + 1, line_offset + n, (), text)]

    if events[0][0] > 0:
        preface = "".join(lines[: events[0][0]])
        if preface.strip() != "":
            blocks.append((line_offset + 1, line_offset + events[0][0], (), preface))
        else:
            events[0][0] = 0

    stack = []
    for idx, (start0, level, title) in enumerate(events):
        while stack and stack[-1][0] >= level:
            stack.pop()
        stack.append((level, title))
        end0 = events[idx + 1][0] if idx + 1 < len(events) else n
        blocks.append((line_offset + start0 + 1, line_offset + end0,
                       tuple(s[1] for s in stack), "".join(lines[start0:end0])))
    return blocks


def _whole_file_block(text: str):
    if text.strip() == "":
        return []
    return [(1, len(lines_keepends(text)), (), text)]


def _degrade_diag(rel: str, code: str, message: str, line_count: int, details=None) -> Diagnostic:
    return Diagnostic(
        code=code,
        severity=Severity.WARNING,
        message=message,
        source_refs=(SourceRef(rel, 1, line_count),),
        details=details,
    )


def _read_file(rel: str, text: str):
    """Return (rules, diagnostics, frontmatter_meta) for one discovered input file."""
    diags: list[Diagnostic] = []
    is_instr = rel.endswith(INSTRUCTIONS_SUFFIX)
    line_count = len(lines_keepends(text))

    env: dict = {}
    # CommonMark reference definitions must start with a literal '[' (the
    # parser's reference rule checks that character before any other work).
    # Without it, a complete extra parse cannot produce reference metadata.
    # Do not use a narrower regex: multiline/indented definitions still count.
    full_tokens = _md_parse(text, env) if "[" in text else None
    reference_urls = _reference_urls(env)
    reference_style = bool(reference_urls)

    apply_spec = None
    frontmatter_meta = None
    parse_uncertain = False

    if is_instr and not reference_style:
        _off, apply_spec, blocks, degrade, meta = _parse_instructions(text)
        if degrade is not None:
            parse_uncertain = True
            blocks = _whole_file_block(text)
            diags.append(_degrade_diag(
                rel, "FRONTMATTER_DEGRADED",
                f"instructions file degraded to a single review block ({degrade})", line_count,
                {"reason": degrade},
            ))
        else:
            frontmatter_meta = meta
    elif is_instr:
        _off, apply_spec, _blocks, degrade, meta = _parse_instructions(text)
        parse_uncertain = True
        frontmatter_meta = meta if degrade is None else None
        blocks = _whole_file_block(text)
    else:
        # AGENTS has no frontmatter offset, so this is exactly the same input
        # already parsed for references. Instructions still parse their body
        # separately, preserving interactions with frontmatter and Markdown.
        blocks = _split_heading_blocks(text, 0, full_tokens)

    if reference_style:
        parse_uncertain = True
        blocks = _whole_file_block(text)
        diags.append(_degrade_diag(
            rel, "MARKDOWN_REFERENCE_STYLE_FALLBACK",
            "reference-style link definitions detected; whole file kept as one review block",
            line_count, {"definition_count": len(reference_urls)},
        ))

    rules = [
        Rule(
            id=_rule_id(rel, start, end, btext),
            source=SourceRef(rel, start, end),
            heading_path=path,
            text=btext,
            source_kind="instructions" if is_instr else "agents",
            scope_spec=apply_spec,
            parse_uncertain=parse_uncertain,
            is_global_agents=(rel == AGENTS_NAME),
        )
        for (start, end, path, btext) in blocks
    ]
    return rules, diags, frontmatter_meta


def read_rules(root: Path) -> ReadResult:
    root = Path(root)
    rels = discover_files(root)

    totals = {"bytes": 0}
    all_rules, all_diags, files = [], [], []
    for rel in rels:
        raw, text, had_bom, crlf = _read_text(root, rel, totals)
        rules, diags, fm = _read_file(rel, text)
        files.append(
            FileRecord(
                path=rel,
                raw_sha256=hashlib.sha256(raw).hexdigest(),
                encoding="utf-8",
                had_bom=had_bom,
                newline_normalized=crlf,
                size_bytes=len(raw),
                normalized_size_bytes=len(text.encode("utf-8")),
                frontmatter_text=(fm[2] if fm else None),
                frontmatter_start_line=(fm[0] if fm else None),
                frontmatter_end_line=(fm[1] if fm else None),
            )
        )
        all_rules.extend(rules)
        all_diags.extend(diags)

    if not rels:
        all_diags.append(
            Diagnostic(
                code="NO_INSTRUCTION_FILES",
                severity=Severity.WARNING,
                message="no AGENTS.md or .github/instructions/*.instructions.md files were discovered",
                source_refs=(),
            )
        )

    all_rules.sort(key=lambda r: (r.source.path, r.source.start_line, r.id))
    discovery_policy = tuple(["excluded_dirs:" + n for n in sorted(EXCLUDED_DIR_NAMES)]
                             + ["excluded_root:" + ROOT_OUTPUT_DIR, "links:junctions_and_symlinks_refused"])

    return ReadResult(
        rules=tuple(all_rules),
        files=tuple(sorted(files, key=lambda f: f.path)),
        diagnostics=tuple(all_diags),
        discovery_policy=discovery_policy,
    )
