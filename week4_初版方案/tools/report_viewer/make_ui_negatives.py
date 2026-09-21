"""Synthetic UI-negative copies used only by the browser acceptance run (viewer F07-F09).

Each file is a copy of a real CLI artifact from `.contextforge-output/viewer-demo-r6b/results/` with
one field deliberately broken. They are NOT product outputs and must never be presented as such: a
real build cannot produce them. The viewer page is expected to reject or sanitize them.

Regenerate the demo artifacts first (tools/report_viewer/generate_examples.py), then run:
    .venv/Scripts/python.exe tools/report_viewer/make_ui_negatives.py [--demo-dir DIR] [--out DIR]
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DEMO = REPO_ROOT / ".contextforge-output" / "viewer-demo-r6b" / "results"
DEFAULT_OUT = REPO_ROOT / ".contextforge-output" / "viewer-ui-negatives" / "ui"
SOURCE = "01_login_ok"
PAYLOAD = "<img src=x onerror=alert(1)>"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="make_ui_negatives")
    parser.add_argument("--demo-dir", default=str(DEFAULT_DEMO))
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    args = parser.parse_args(argv)

    demo = Path(args.demo_dir)
    out = Path(args.out)
    if not (demo / SOURCE / "report.json").exists():
        print(f"missing demo artifact {demo / SOURCE / 'report.json'}; "
              f"run generate_examples.py first", file=sys.stderr)
        return 2

    def copy_pair(name: str) -> tuple[Path, Path]:
        d = out / name
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)
        bundle = d / "bundle.md"
        report = d / "report.json"
        shutil.copyfile(demo / SOURCE / "bundle.md", bundle)
        shutil.copyfile(demo / SOURCE / "report.json", report)
        return report, bundle

    def load(report: Path) -> dict:
        return json.loads(report.read_text(encoding="utf-8"))

    def save(report: Path, payload: dict) -> None:
        report.write_text(json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                          encoding="utf-8")

    # 01 invalid JSON
    p, _ = copy_pair("01_invalid_json")
    p.write_text(p.read_text(encoding="utf-8")[:-3] + "oops", encoding="utf-8")

    # 02 wrong schema_version
    p, _ = copy_pair("02_bad_schema")
    d = load(p); d["schema_version"] = 2; save(p, d)

    # 03 wrong field types (negative budget limit, non-boolean included)
    p, _ = copy_pair("03_bad_types")
    d = load(p); d["budget"]["limit"] = -5; d["rules"][0]["included"] = "yes"; save(p, d)

    # 04 duplicate rule ids
    p, _ = copy_pair("04_duplicate_ids")
    d = load(p)
    if len(d["rules"]) > 1:
        d["rules"][1]["id"] = d["rules"][0]["id"]
    else:  # keep the negative meaningful even for a one-rule report
        d["rules"].append(dict(d["rules"][0]))
    save(p, d)

    # 05 inconsistent summary counts (rules_total is off by one)
    p, _ = copy_pair("05_bad_counts")
    d = load(p); d["summary"]["rules_total"] = d["summary"]["rules_total"] + 1; save(p, d)

    # 06 bundle whose byte length differs from the report
    _, b = copy_pair("06_bundle_mismatch")
    b.write_bytes(b.read_bytes() + b"extra\n")

    # 07 HTML/script payload inside imported content; counters synced so validation still accepts it
    p, b = copy_pair("07_xss_payload")
    b.write_bytes(b.read_bytes() + f"\n{PAYLOAD}\n".encode("utf-8"))
    d = load(p)
    d["budget"]["bundle_bytes"] = b.stat().st_size
    d["budget"]["overflow_bytes"] = max(0, d["budget"]["bundle_bytes"] - d["budget"]["limit"])
    d["budget"]["within_budget"] = d["budget"]["overflow_bytes"] == 0
    d["rules"][0]["heading_path"] = list(d["rules"][0]["heading_path"]) + [PAYLOAD]
    d["diagnostics"].append({"code": "SYNTHETIC_UI_PROBE", "severity": "info",
                             "message": PAYLOAD, "source_refs": [], "rule_ids": [d["rules"][0]["id"]],
                             "details": {"note": PAYLOAD}})
    d["summary"]["info_count"] = sum(1 for x in d["diagnostics"] if x["severity"] == "info")
    save(p, d)

    print(f"wrote {len(list(out.rglob('*')))} entries under {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
