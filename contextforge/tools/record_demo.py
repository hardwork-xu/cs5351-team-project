"""Record real CLI results, then optionally replay that evidence as a silent video.

Collection uses the standard library. Video rendering additionally needs Pillow,
ffmpeg with libx264, and a TrueType font. This is an output replay, not a screen
recording. No model calls, invented results, human labels or private input data.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import textwrap


PROJECT = Path(__file__).resolve().parents[1]


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def safe_path(value):
    path = Path(value)
    if ".." in path.parts:
        raise ValueError("parent traversal is not allowed")
    path = path.absolute()
    for part in (path, *path.parents):
        if part.is_symlink():
            raise ValueError("symbolic links are not allowed")
        if part.exists():
            info = part.lstat()
            if getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0):
                raise ValueError("reparse points are not allowed")
    return path


def save_new(path, raw):
    path = safe_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)


def record(project, python, output):
    project, output = safe_path(project), safe_path(output)
    if output.exists():
        raise ValueError("output exists; choose a fresh demo run directory")
    if not (project / "examples/login_demo/AGENTS.md").is_file():
        raise ValueError("the synthetic login demo is missing")
    output.mkdir(parents=True)
    replacements = sorted(((str(output), "<RUN>"), (str(project), "<PROJECT>"),
                           (str(Path.home()), "<HOME>")), key=lambda pair: -len(pair[0]))

    def clean(value):
        for raw, label in replacements:
            value = value.replace(raw, label).replace(raw.replace("\\", "/"), label)
        return value

    records = []
    env = dict(os.environ, PYTHONPATH=str(project / "src"), PYTHONIOENCODING="utf-8")

    def run(name, args, expected):
        proc = subprocess.run([str(python), "-m", "contextforge", *map(str, args)],
                              cwd=project, env=env, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=60)
        entry = {"name": name, "command": ["python", "-m", "contextforge", *[clean(str(a)) for a in args]],
                 "stdout": clean(proc.stdout), "stderr": clean(proc.stderr),
                 "exit_code": proc.returncode, "expected_exit_code": expected,
                 "passed": proc.returncode == expected}
        records.append(entry)
        return entry

    def build(budget, name):
        return ["build", "--repo", "examples/login_demo", "--task", "fix", "--changed", "src/auth/login.py",
                "--budget", str(budget), "--out-dir", output / name]

    def verify(name, report="normal", bundle=None):
        return ["verify", "--report", output / report / "report.json",
                "--bundle", output / (bundle or report) / "bundle.md"]

    run("normal_build", build(4096, "normal"), 0)
    run("normal_verify", verify("normal_verify"), 0)
    run("overflow_build", build(1, "overflow"), 1)
    run("overflow_verify", verify("overflow_verify", "overflow"), 0)
    original = (output / "normal/bundle.md").read_bytes()
    original_report = (output / "normal/report.json").read_bytes()
    if b"Source:" not in original:
        raise ValueError("expected source marker was absent; refusing an invented tamper demonstration")
    tampered = original.replace(b"Source:", b"SOURCE:", 1)
    save_new(output / "tampered/bundle.md", tampered)
    run("tampered_verify", verify("tampered_verify", bundle="tampered"), 2)
    run("original_reverify", verify("original_reverify"), 0)
    reports = {}
    for name in ("normal", "overflow"):
        report = json.loads((output / name / "report.json").read_bytes())
        reports[name] = {key: report[key] for key in ("status", "task", "budget", "summary", "integrity", "rules")}
    artifacts = {}
    for relative in ("normal/bundle.md", "normal/report.json", "overflow/bundle.md", "overflow/report.json", "tampered/bundle.md"):
        raw = (output / relative).read_bytes()
        artifacts[relative] = {"bytes": len(raw), "sha256": digest(raw)}
    source_hashes = {}
    for folder in ("src/contextforge", "examples/login_demo"):
        for path in sorted((project / folder).rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts and path.suffix not in (".pyc", ".pyo"):
                source_hashes[path.relative_to(project).as_posix()] = digest(path.read_bytes())
    unchanged = ((output / "normal/bundle.md").read_bytes() == original
                 and (output / "normal/report.json").read_bytes() == original_report)
    evidence = {"schema_version": 1, "recorded_utc": datetime.now(timezone.utc).isoformat(),
                "kind": "actual CLI execution evidence for an output replay; not a screen recording",
                "input": "repository synthetic login_demo; no production or personal data",
                "command_working_directory": "contextforge", "run_path_placeholder": "<RUN>",
                "commands": records, "reports": reports, "artifacts": artifacts,
                "source_sha256": source_hashes,
                "tamper_operation": {"description": "Copy the original bundle; replace the first Source: with SOURCE: (same byte length).",
                                     "original_untouched": unchanged, "same_length": len(original) == len(tampered),
                                     "changed_bytes": sum(a != b for a, b in zip(original, tampered))},
                "passed": unchanged and all(entry["passed"] for entry in records)}
    raw = (json.dumps(evidence, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    save_new(output / "evidence.json", raw)
    if not evidence["passed"]:
        raise ValueError("one or more actual outcomes differ from the demo contract; see evidence.json")
    return evidence


def render(evidence, video, frames, font, ffmpeg, viewer=None):
    from PIL import Image, ImageDraw, ImageFont

    if not evidence.get("passed"):
        raise ValueError("only a successfully checked evidence run can be rendered")
    video, frames = safe_path(video), safe_path(frames)
    if video.exists() or frames.exists():
        raise ValueError("video or frames already exist; use fresh paths")
    if viewer and not safe_path(viewer).is_file():
        raise ValueError("viewer screenshot is missing")
    frames.mkdir(parents=True)
    video.parent.mkdir(parents=True, exist_ok=True)
    font = Path(font)
    regular = ImageFont.truetype(str(font), 31)
    small = ImageFont.truetype(str(font), 24)
    title = ImageFont.truetype(str(font), 50)
    entries = {entry["name"]: entry for entry in evidence["commands"]}

    def command(name):
        item = entries[name]
        lines = ["$ " + " ".join(item["command"]), "", f"ACTUAL EXIT CODE: {item['exit_code']}"]
        if item["stdout"].strip():
            try:
                lines += ["", "ACTUAL STDOUT:", json.dumps(json.loads(item["stdout"]), indent=2)]
            except ValueError:
                lines += ["", "ACTUAL STDOUT:", item["stdout"].strip()]
        if item["stderr"].strip():
            lines += ["", "ACTUAL STDERR:", item["stderr"].strip()]
        return lines

    def report(name):
        obj = evidence["reports"][name]
        return ["", "OBSERVED report.json fields:", f"status: {obj['status']}",
                f"budget.limit: {obj['budget']['limit']} UTF-8 bytes",
                f"budget.bundle_bytes: {obj['budget']['bundle_bytes']}",
                f"budget.required_bundle_bytes: {obj['budget']['required_bundle_bytes']}",
                f"budget.overflow_bytes: {obj['budget']['overflow_bytes']}",
                f"rules retained: {sum(rule['included'] for rule in obj['rules'])} / {len(obj['rules'])}"]

    scenes = [
        ("A task-aware instruction compiler", 10, [
            "ContextForge / CS5351 team project", "", "INPUT: synthetic login_demo repository",
            "TASK: fix src/auth/login.py", "", "Four behaviors, using actual CLI results:",
            "1. Build a scoped instruction bundle", "2. Verify its report/bundle integrity",
            "3. Preserve required content when the budget overflows", "4. Reject a same-length modified bundle", "",
            "Real output replay - not a live screen recording.", "Silent video. No model or network calls during compilation."]),
        ("01 / Normal build", 17, command("normal_build") + report("normal")),
        ("02 / Verify the original pair", 16, command("normal_verify")),
        ("03 / A one-byte budget", 17, command("overflow_build") + report("overflow")),
        ("An intact overflow pair still verifies", 14, command("overflow_verify")),
        ("04 / Reject a modified copy", 16, ["COPY normal/bundle.md -> tampered/bundle.md",
            "CHANGE first Source: -> SOURCE: (same length)", "Original report and bundle remain untouched.", ""] + command("tampered_verify")),
        ("The original pair remains intact", 12, command("original_reverify") + ["", "Integrity is not authorship or instruction quality.",
            "Human relevance review is a separate, unfinished activity."]),
    ]
    if viewer:
        scenes.append(("Inspect the same actual pair offline", 10, []))
    list_lines = []
    duration = sum(seconds for _, seconds, _ in scenes)
    elapsed = 0
    for index, (heading, seconds, lines) in enumerate(scenes, 1):
        image = Image.new("RGB", (1920, 1080), "#091221")
        draw = ImageDraw.Draw(image)
        draw.rectangle((0, 0, 1920, 12), fill="#5ad2ff")
        draw.text((86, 48), "CONTEXTFORGE  /  CS5351", font=small, fill="#86a2be")
        draw.text((86, 103), heading, font=title, fill="#f4f8ff")
        draw.rounded_rectangle((68, 201, 1852, 956), radius=22, fill="#111e31", outline="#263b55", width=2)
        if viewer and not lines:
            screen = Image.open(viewer).convert("RGB")
            screen.thumbnail((1710, 710))
            image.paste(screen, ((1920 - screen.width) // 2, 222))
        else:
            wrapped = []
            for line in lines:
                for paragraph in line.split("\n"):
                    wrapped.extend(textwrap.wrap(paragraph, width=88, replace_whitespace=False, drop_whitespace=False) or [""])
            body_font = regular
            spacing = 39
            if len(wrapped) > 17:
                body_font = ImageFont.truetype(str(font), 27)
                spacing = 34
            if len(wrapped) > 21:
                raise ValueError(f"scene {index} has too much real output to render legibly")
            for row, line in enumerate(wrapped):
                color = "#6de0b1" if line.startswith(("ACTUAL EXIT", "status:", "$")) else "#dbe7f6"
                draw.text((102, 228 + row * spacing), line, font=body_font, fill=color)
        draw.text((86, 994), "ACTUAL OUTPUT REPLAY  |  SYNTHETIC INPUT  |  NO AUDIO", font=small, fill="#9ab1ca")
        draw.text((1690, 994), f"{index:02d}/{len(scenes):02d}", font=small, fill="#9ab1ca")
        elapsed += seconds
        draw.rectangle((0, 1068, int(1920 * elapsed / duration), 1079), fill="#5ad2ff")
        filename = f"scene-{index:02d}.png"
        image.save(frames / filename)
        list_lines.extend([f"file '{filename}'", f"duration {seconds}"])
    list_lines.append(f"file 'scene-{len(scenes):02d}.png'")
    save_new(frames / "frames.txt", ("\n".join(list_lines) + "\n").encode())
    subprocess.run([str(ffmpeg), "-hide_banner", "-loglevel", "error", "-nostdin", "-n",
                    "-f", "concat", "-safe", "1", "-i", "frames.txt", "-t", str(duration),
                    "-r", "25", "-c:v", "libx264", "-preset", "fast", "-crf", "20",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", str(video)],
                   cwd=frames, check=True, timeout=240)
    return {"duration_seconds": duration, "width": 1920, "height": 1080,
            "scenes": len(scenes), "audio": False, "sha256": digest(video.read_bytes()),
            "kind": "real CLI output replay, not screen recording"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--output", type=Path, help="collect actual results into a fresh run directory")
    source.add_argument("--replay", type=Path, help="render an existing evidence.json without rerunning commands")
    parser.add_argument("--project", type=Path, default=PROJECT)
    parser.add_argument("--python", type=Path, default=Path(sys.executable), help="interpreter with ContextForge dependencies")
    parser.add_argument("--evidence", type=Path, help="optional new path for the redacted evidence copy")
    parser.add_argument("--video", type=Path)
    parser.add_argument("--frames", type=Path)
    parser.add_argument("--viewer", type=Path, help="optional real offline viewer screenshot as final scene")
    parser.add_argument("--font", default="C:/Windows/Fonts/CascadiaMono.ttf")
    parser.add_argument("--ffmpeg", default=shutil.which("ffmpeg") or "ffmpeg")
    args = parser.parse_args(argv)
    if args.video and not args.frames:
        parser.error("--video requires a fresh --frames directory")
    if args.evidence and args.evidence.exists():
        parser.error("--evidence already exists; refusing overwrite")
    evidence = record(args.project, args.python, args.output) if args.output else json.loads(safe_path(args.replay).read_bytes())
    if args.evidence:
        save_new(args.evidence, (json.dumps(evidence, ensure_ascii=False, indent=2) + "\n").encode())
    result = {"passed": evidence["passed"], "commands": len(evidence["commands"])}
    if args.video:
        result["video"] = render(evidence, args.video, args.frames, args.font, args.ffmpeg, args.viewer)
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
