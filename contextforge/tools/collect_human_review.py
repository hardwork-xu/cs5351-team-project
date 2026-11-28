"""Compare two original human-review forms without inventing adjudication.

Formats and declared independence are checked; identity, authorship and actual
independence cannot be verified by this offline tool. Use a stable filesystem.
Exit codes: 0 agreement/labels written, 1 disagreements/no labels, 2 bad input.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import date
import hashlib
import json
from pathlib import Path
import re

from contextforge.errors import ContextForgeError
from contextforge.paths import assert_no_link_components, assert_regular_file

if __package__:
    from .prepare_human_review import build_packet
else:
    from prepare_human_review import build_packet

PROJECT = Path(__file__).resolve().parents[1]
PACKET = PROJECT / "evaluation/human_review"
LABELS = ("required", "useful", "irrelevant", "uncertain")
MAX_INPUT_BYTES = 2 * 1024 * 1024
FIELDS = {
    "packet": "Packet SHA-256:",
    "alias": "Reviewer alias:",
    "completed": "Completed on (date and time zone):",
    "exposure": "Other reviewers' answers or compiler outcomes seen before completion?",
    "context": "Additional context consulted (links, or write none):",
}


class ReviewError(ValueError):
    """A response or packet is incomplete, ambiguous, or unsafe."""


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _json(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def _path(value):
    path = Path(value)
    # Check the lexical path before absolute()/normalization hides a linked '..'.
    if ".." in path.parts:
        raise ReviewError("input/output location must not contain parent traversal")
    if any(ord(c) < 32 or ord(c) == 127 for c in str(path)):
        raise ReviewError("input/output location contains control characters")
    assert_no_link_components(path)
    return path.absolute()


def _read(path):
    path = _path(path)
    assert_regular_file(path)
    with path.open("rb") as stream:
        raw = stream.read(MAX_INPUT_BYTES + 1)
    if len(raw) > MAX_INPUT_BYTES:
        raise ReviewError("review input exceeds the 2 MiB limit")
    return raw


def _text(raw):
    text = raw.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
    if any((ord(c) < 32 and c not in "\n\t") or ord(c) == 127 for c in text):
        raise ReviewError("review input contains unsupported control characters")
    return text


def _filled(value):
    return bool(value.strip()) and value.strip().casefold() not in {
        "___", "__", "_", "...", "todo", "tbd", "n/a", "待填写", "待填",
    }


def _trusted_packet(packet_dir):
    """Bind rule IDs to today's frozen sources, not just a self-signed manifest.

    The repository generator rechecks embedded source hashes/provenance. LF
    normalization applies only to repository text, matching its checkout policy.
    A packet from different sources must be prepared and reviewed again.
    """
    expected = build_packet()
    actual = {name: _read(packet_dir / name) for name in expected}
    for name, raw in expected.items():
        if _text(actual[name]) != _text(raw):
            raise ReviewError(f"packet differs from frozen-source generation: {name}")
    return json.loads(expected["manifest.json"]), actual["manifest.json"]


def _parse_response(raw, manifest):
    text = _text(raw)
    lines = text.splitlines()
    metadata = {}
    for key, prefix in FIELDS.items():
        matches = [line[len(prefix):].strip() for line in lines if line.startswith(prefix)]
        if len(matches) != 1 or not _filled(matches[0]):
            raise ReviewError(f"response needs exactly one completed {key} field")
        metadata[key] = matches[0]
    if metadata["packet"] != f"`{manifest['packet_sha256']}`":
        raise ReviewError("response packet SHA-256 does not match")
    if metadata["exposure"].casefold() not in {"no", "否", "未看过"}:
        raise ReviewError("independent response must explicitly declare no prior outcome/answer exposure")
    # Require a real ISO calendar date and an explicit numeric UTC offset.
    timestamp = re.fullmatch(r"(\d{4}-\d{2}-\d{2}) UTC([+-])(\d{2}):(\d{2})", metadata["completed"])
    if not timestamp:
        raise ReviewError("completion field must use YYYY-MM-DD UTC+HH:MM (or UTC-HH:MM)")
    date.fromisoformat(timestamp[1])
    hours, minutes = int(timestamp[3]), int(timestamp[4])
    if hours > 14 or minutes > 59 or (hours == 14 and minutes):
        raise ReviewError("completion time zone offset is invalid")

    cases = {case["id"]: {block["block"]: block["rule_id"] for block in case["blocks"]}
             for case in manifest["cases"]}
    seen_cases, answers = set(), {}
    current = None
    for line in lines:
        line = line.strip()
        if line.startswith("## "):
            heading = line[3:]
            if heading == "Context gaps or usability problems":
                current = None
                continue
            if heading not in cases or heading in seen_cases:
                raise ReviewError("response has an unknown or duplicate case heading")
            seen_cases.add(heading)
            current = heading
        elif line.startswith("|"):
            if current is None or not line.endswith("|"):
                raise ReviewError("table row is outside a case or lacks its final separator")
            cells = [cell.strip().replace(r"\|", "|") for cell in re.split(r"(?<!\\)\|", line[1:-1])]
            if cells == ["Block", "Label", "Reason / 理由"] or cells == ["---", "---", "---"]:
                continue
            if len(cells) != 3:
                raise ReviewError("each response row must have exactly three columns; escape literal pipes")
            block, label, reason = cells
            key = (current, block)
            if block not in cases[current] or key in answers:
                raise ReviewError("response has an unknown or duplicate block")
            if label not in LABELS or not _filled(reason):
                raise ReviewError("each block needs an allowed label and a non-placeholder reason")
            answers[key] = {"label": label, "reason": reason}
    expected = {(case, block) for case, blocks in cases.items() for block in blocks}
    if set(answers) != expected or seen_cases != set(cases):
        raise ReviewError("response must include every packet case and block exactly once")
    return metadata, answers


def collect_reviews(packet_dir, reviewer_a, reviewer_b, output):
    """Publish an exclusive, deterministic comparison; never change source forms."""
    # Validate all user paths before reading a file or creating a directory.
    packet_dir, reviewer_a, reviewer_b, output = map(_path, (packet_dir, reviewer_a, reviewer_b, output))
    if output.exists():
        raise ReviewError("output already exists; choose a new directory")
    manifest, manifest_raw = _trusted_packet(packet_dir)
    raw_a, raw_b = _read(reviewer_a), _read(reviewer_b)
    meta_a, answers_a = _parse_response(raw_a, manifest)
    meta_b, answers_b = _parse_response(raw_b, manifest)
    if meta_a["alias"].casefold() == meta_b["alias"].casefold():
        raise ReviewError("two distinct reviewer aliases are required")

    disagreements, labels = [], {}
    for case in manifest["cases"]:
        entry = {"case_id": case["id"], "annotator": meta_a["alias"],
                 "second_annotator": meta_b["alias"], "required_rule_ids": [], "irrelevant_rule_ids": []}
        for block in case["blocks"]:
            key = (case["id"], block["block"])
            first, second = answers_a[key], answers_b[key]
            if first["label"] != second["label"]:
                disagreements.append({"case_id": key[0], "block": key[1], "rule_id": block["rule_id"],
                                      "reviewer_a": first, "reviewer_b": second})
            elif first["label"] in {"required", "irrelevant"}:
                entry[f"{first['label']}_rule_ids"].append(block["rule_id"])
        labels[case["id"]] = entry

    total = len(answers_a)
    summary = {"schema_version": 1,
               "status": "disagreement_pending" if disagreements else "agreement_supplied",
               "annotation_review_status": "unverified_supplied_labels",
               "independence_verified": False,
               "limitation": "Declared independence only; this tool cannot authenticate human identity, authorship or actual independence. Agreement is not correctness.",
               "packet_sha256": manifest["packet_sha256"], "manifest_original_sha256": _sha(manifest_raw),
               "judgments_per_reviewer": total, "agreement_count": total - len(disagreements),
               "agreement_ratio": round((total - len(disagreements)) / total, 6),
               "agreement_definition": "Exact four-category label agreement across case-block pairs; descriptive, not independent task samples.",
               "labels_written": not disagreements,
               "label_export": "required and irrelevant IDs only; useful and uncertain remain in originals and counts, not relabeled as irrelevant.",
               "disagreements": disagreements, "reviewers": {}}
    for tag, meta, answers, raw in (("a", meta_a, answers_a, raw_a), ("b", meta_b, answers_b, raw_b)):
        counts = Counter(answer["label"] for answer in answers.values())
        summary["reviewers"][tag] = {
            "alias": meta["alias"], "completed": meta["completed"],
            "prior_exposure_declared": meta["exposure"], "additional_context": meta["context"],
            "original_file": f"reviewer-{tag}.md", "original_sha256": _sha(raw),
            "label_counts": {label: counts[label] for label in LABELS},
        }
    files = {"reviewer-a.md": raw_a, "reviewer-b.md": raw_b, "review-summary.json": _json(summary)}
    if not disagreements:
        files["labels.json"] = _json(labels)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.mkdir()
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
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packet", type=Path, default=PACKET)
    parser.add_argument("--reviewer-a", type=Path, required=True)
    parser.add_argument("--reviewer-b", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="new directory; originals are never overwritten")
    args = parser.parse_args(argv)
    try:
        summary = collect_reviews(args.packet, args.reviewer_a, args.reviewer_b, args.output)
    except (OSError, ValueError, ContextForgeError) as exc:
        parser.exit(2, f"Cannot collect human-review forms: {exc}\n")
    print(f"Agreement: {summary['agreement_count']}/{summary['judgments_per_reviewer']}; "
          f"labels written: {summary['labels_written']}. Human identity/independence remain unverified.")
    return 0 if summary["labels_written"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
