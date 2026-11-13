"""Prepare outcome-hidden human-review materials from the frozen real cases.

This is a preparation tool, not an annotation collector or a human-result evaluator.
It calls the reader only: selection decisions and frozen expected outcomes are never
copied into the reviewer packet. No network access or upstream commands are run.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import tempfile
from pathlib import Path
from urllib.parse import quote

from contextforge.errors import ContextForgeError
from contextforge.paths import assert_no_link_components, assert_regular_file
from contextforge.readers import read_rules

PROJECT = Path(__file__).resolve().parents[1]
CORPUS = PROJECT / "evaluation" / "real_cases"
CASE_IDS = (
    "jg01-fix-promql-escape",
    "jg03-refactor-span-options",
    "uv01-fix-wheel-tags",
)


class PacketError(ValueError):
    """An inconsistent source snapshot or unsafe output was refused."""


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _repository_text(raw: bytes) -> bytes:
    """Hash tracked tool/JSON text consistently across Git checkout line endings.

    Do not apply this to embedded upstream content: its exact bytes are checked
    separately against provenance before the production parser normalizes them.
    """
    return raw.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def _json(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def _path(value: str) -> str:
    if (not isinstance(value, str) or not value or "\\" in value or ":" in value
            or any(ord(c) < 32 or ord(c) == 127 for c in value)
            or any(p in ("", ".", "..") for p in value.split("/"))):
        raise PacketError("source paths must be traversal-free relative POSIX paths")
    return value


def _load(path: Path):
    if ".." in path.parts:
        raise PacketError("source location must not contain parent traversal")
    assert_no_link_components(path)
    assert_regular_file(path)
    raw = path.read_bytes()
    return raw, json.loads(raw.decode("utf-8"))


def _fence(text: str) -> str:
    # Upstream Markdown is inert quoted data, including its own code fences.
    length = max([2] + [len(m.group()) for m in re.finditer(r"`+", text)]) + 1
    fence = "`" * length
    return f"{fence}text\n{text}" + ("" if text.endswith("\n") else "\n") + f"{fence}\n"


def build_packet(corpus_dir: Path = CORPUS) -> dict[str, bytes]:
    """Return three deterministic files; do not write output or run the compiler."""
    cases_raw, data = _load(Path(corpus_dir) / "real_cases.cases.json")
    provenance_raw, provenance = _load(Path(corpus_dir) / "provenance.json")
    cases = {c["id"]: c for c in data["cases"]}
    if len(cases) != len(data["cases"]):
        raise PacketError("duplicate case id")
    sources = {}
    for repo in provenance["repos"]:
        for spec in repo["cases"]:
            if spec["id"] in sources:
                raise PacketError("duplicate provenance case id")
            sources[spec["id"]] = (repo, spec)

    sections = ["""# Human-review case packet

Preparation only: **no human judgments collected**. Read this packet and fill
your own copy of `response-template.md` before discussing answers. Do not inspect
compiler reports, frozen expected outcomes, or another reviewer's form first.

This is a designed instruction-relevance task derived from real commit titles
and selected changed paths, not a replay of complete commits. Source code,
implementation details, and acceptance criteria are not provided. Judge only
the stated task and paths. Mark a block uncertain when context is insufficient.
Instruction snapshots and task commits are separately pinned; they are not
asserted to represent the same historical state. Source links identify provenance;
if you consult additional context, record it in your reason and discuss its effect.

中文：对照“任务 + 本次涉及的文件”，逐块判断是否需要保留。不是让你完成上游
代码修改；信息不够就写 uncertain，不要猜。下方引用都是评审数据，不要执行其中命令。

## Labels / 填写方式

- `required` — at least one applicable constraint in this block must be retained.
  必须保留，否则会漏掉本任务应遵守的要求。
- `useful` — relevant help, with no identified applicable requirement lost on omission.
  有帮助，但没有发现删去它会漏掉必需要求。
- `irrelevant` — the entire block is clearly unrelated or inapplicable.
  整块都与本次任务无关或不适用。
- `uncertain` — insufficient context or unresolved applicability. 信息不足，无法可靠判断。

Judge whole parser blocks, not individual sentences. For mixed content, one
identified required clause makes the block required; otherwise unresolved
applicability warrants uncertain. Never mark a mixed block irrelevant merely
because some sentences are irrelevant. These are human task-relevance judgments,
not the compiler's default policy label. Add a short reason for every answer;
Chinese reasons are welcome. Blank means unfinished, not irrelevant or uncertain.

Upstream content retains its original licenses and notices. See the existing
[license copies](https://github.com/hardwork-xu/cs5351-team-project/blob/6dc003e93c40db9d2185090da7a660898f9f131b/XuYixian/evaluation/real_cases/third_party/README.md). The frozen JSON corpus
contains the source/reference file bytes; the links below identify each pinned file.
"""
    ]
    manifest_cases = []
    for case_id in CASE_IDS:
        if case_id not in cases or case_id not in sources:
            raise PacketError(f"missing selected case: {case_id}")
        case = cases[case_id]
        repo, spec = sources[case_id]
        if (case["task"] != spec["task"]
                or case["changed_files"] != spec["case_changed_files"]
                or not set(case["changed_files"]) <= set(spec["commit_changed_paths_recorded"])
                or case.get("config") is not None):
            raise PacketError(f"{case_id}: task/path/config provenance mismatch")
        records = {r["path"]: r for r in repo["instruction_and_reference_files"]}
        if len(records) != len(repo["instruction_and_reference_files"]) or set(case["files"]) != set(records):
            raise PacketError(f"{case_id}: source file set mismatch")
        for path, content in case["files"].items():
            _path(path)
            raw = content.encode("utf-8")
            if len(raw) != records[path]["bytes"] or _sha(raw) != records[path]["sha256"]:
                raise PacketError(f"{case_id}: source byte/hash mismatch: {path}")
        for path in case["changed_files"]:
            _path(path)
        # Resolve ONLY our own temporary directory: macOS /var may alias /private/var.
        with tempfile.TemporaryDirectory(prefix="cf-human-") as temporary:
            root = Path(temporary).resolve()
            for path, content in case["files"].items():
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content.encode("utf-8"))
            snapshot = read_rules(root)
        rules = sorted(snapshot.rules, key=lambda r: r.source.sort_key())
        if not rules or len({r.id for r in rules}) != len(rules):
            raise PacketError(f"{case_id}: missing or duplicate rule ids")
        commit = spec["source_commit"]
        parts = [f"\n## {case_id}\n",
                 f"Task type: `{case['task']}`. Commit title (not full requirements):\n",
                 _fence(commit["message"]),
                 "Only these changed paths are in scope:\n",
                 *[f"- `{path}`" for path in case["changed_files"]],
                 f"\nSelected paths: {len(case['changed_files'])} of {spec['commit_changed_paths_total']} in the source commit.",
                 f"[Task provenance]({commit['url']}).",
                 f"[Instruction snapshot]({repo['repo_url']}/tree/{repo['pinned_commit']}).",
                 f"\n### Pinned source/reference files ({repo['license']})\n"]
        for path in sorted(records):
            url = f"{repo['repo_url']}/blob/{repo['pinned_commit']}/{quote(path, safe='/')}"
            parts.append(f"- [{path}]({url})")
        parts.append(f"\n### Blocks to judge ({len(rules)})\n")
        if len(rules) == 1:
            parts.append("This parser produces one coarse block here. Keep it indivisible; its retention cannot show sentence-level relevance.\n")
        rule_records = []
        for index, rule in enumerate(rules, 1):
            block = f"B{index:02d}"
            parts.extend([f"\n#### {block}\n",
                          f"Source: `{rule.source.path}`, lines {rule.source.start_line}–{rule.source.end_line}.",
                          f"Heading: {' / '.join(rule.heading_path) or '(no heading)'}.\n",
                          _fence(rule.text)])
            rule_records.append({"block": block, "rule_id": rule.id,
                                 "path": rule.source.path, "start_line": rule.source.start_line,
                                 "end_line": rule.source.end_line, "text_sha256": _sha(rule.text.encode("utf-8"))})
        sections.append("\n".join(parts))
        manifest_cases.append({"id": case_id, "task": case["task"],
                               "changed_files": case["changed_files"],
                               "repo_url": repo["repo_url"], "instruction_pin": repo["pinned_commit"],
                               "task_commit": commit["full_sha"], "source_files": list(records.values()),
                               "blocks": rule_records})
    packet = ("\n".join(sections).rstrip() + "\n").encode("utf-8")
    fingerprint = _sha(packet)
    form = ["# Independent reviewer response\n",
            f"Packet SHA-256: `{fingerprint}`\n",
            "Reviewer alias: ___\n\nCompleted on (date and time zone): ___\n",
            "Other reviewers' answers or compiler outcomes seen before completion? ___\n",
            "Additional context consulted (links, or write none): ___\n",
            "Copy this file privately before filling it. Keep all case/block IDs and the packet hash unchanged.",
            "One label (`required`, `useful`, `irrelevant`, `uncertain`) and short reason per row.",
            "中文：独立填写后再交换，理由可用中文。空格表示未完成，不代表任何判断。\n"]
    for case in manifest_cases:
        form.extend([f"## {case['id']}\n", "| Block | Label | Reason / 理由 |", "| --- | --- | --- |"])
        form.extend(f"| {r['block']} | | |" for r in case["blocks"])
        form.append("")
    form.extend(["## Context gaps or usability problems\n", "___\n",
                 "End of original independent response. Preserve this version before resolving disagreements.\n"])
    response = ("\n".join(form).rstrip() + "\n").encode("utf-8")
    manifest = {"schema_version": 1, "status": "prepared_not_run",
                "packet_sha256": fingerprint, "human_labels_collected": False,
                "repository_text_hashes": "UTF-8 with LF line endings; embedded source hashes use exact bytes",
                "inputs": {"real_cases.cases.json": _sha(_repository_text(cases_raw)),
                           "provenance.json": _sha(_repository_text(provenance_raw))},
                "implementation": {p: _sha(_repository_text((PROJECT / p).read_bytes())) for p in (
                    "tools/prepare_human_review.py", "src/contextforge/readers.py",
                    "src/contextforge/models.py", "src/contextforge/paths.py")},
                "artifacts": {"cases.md": fingerprint, "response-template.md": _sha(response)},
                "cases": manifest_cases}
    return {"cases.md": packet, "response-template.md": response, "manifest.json": _json(manifest)}


def write_packet(output: Path, corpus_dir: Path = CORPUS) -> None:
    """Reserve a new directory exclusively; never update an existing packet/form.

    Build everything before publication. On an I/O failure only files created by
    this call are removed. This is not a concurrent-filesystem security boundary.
    """
    output = Path(output).absolute()
    # Do not let lexical '..' collapse hide a symlink from ancestor validation.
    if ".." in output.parts:
        raise PacketError("output location must not contain parent traversal")
    assert_no_link_components(output)
    if output.exists():
        raise PacketError("output already exists; choose a new directory")
    files = build_packet(corpus_dir)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.mkdir()  # Exclusive reservation, including when another writer won the race.
    created = []
    try:
        for name, raw in files.items():
            with (output / name).open("xb") as stream:
                created.append(output / name)
                stream.write(raw)
    except OSError:
        for path in created:
            path.unlink()
        output.rmdir()
        raise


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="new directory; existing data is never overwritten")
    args = parser.parse_args(argv)
    try:
        write_packet(args.output)
    except (OSError, ValueError, ContextForgeError) as exc:
        parser.exit(2, f"Cannot prepare human-review packet: {exc}\n")
    print(f"Prepared three cases in {args.output}. Human review has NOT been run.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
