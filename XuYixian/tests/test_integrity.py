"""Independent negative cases for the new digest-bound artifact pair."""
import hashlib
import json

import pytest

from contextforge.cli import main
from contextforge.errors import ContextForgeError
from contextforge.models import TaskSpec, TaskType
from contextforge.service import compile_repository
from contextforge.verify import verify_pair


@pytest.fixture
def pair(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    (root / "AGENTS.md").write_text("# Rule\nKeep real tests.\n", encoding="utf-8")
    result = compile_repository(root, TaskSpec(TaskType.FIX, ("a.py",), 4096))
    report, bundle = tmp_path / "report.json", tmp_path / "bundle.md"
    report.write_bytes(result.report)
    bundle.write_bytes(result.bundle)
    return report, bundle


def test_digest_matches_actual_bytes(pair):
    report, bundle = pair
    info = json.loads(report.read_bytes())
    assert info["integrity"]["bundle_sha256"] == hashlib.sha256(bundle.read_bytes()).hexdigest()
    assert verify_pair(report, bundle)["verified"] is True
    assert main(["verify", "--report", str(report), "--bundle", str(bundle)]) == 0


def test_same_length_wrong_bundle_is_rejected(pair):
    report, bundle = pair
    original = bundle.read_bytes()
    changed = original.replace(b"real", b"fake")
    assert original != changed and len(original) == len(changed)
    bundle.write_bytes(changed)
    with pytest.raises(ContextForgeError, match="ARTIFACT_MISMATCH"):
        verify_pair(report, bundle)


@pytest.mark.parametrize("field", ["legacy", "ids", "bytes", "duplicate", "null"])
def test_malformed_or_inconsistent_report_is_rejected(pair, field):
    report, bundle = pair
    obj = json.loads(report.read_bytes())
    if field == "legacy":
        del obj["integrity"]
    elif field == "ids":
        obj["rules"][0]["included"] = False
    elif field == "bytes":
        obj["budget"]["bundle_bytes"] += 1
    elif field == "duplicate":
        obj["rules"].append(obj["rules"][0])
    else:
        obj = None
    report.write_text(json.dumps(obj), encoding="utf-8")
    before = report.read_bytes(), bundle.read_bytes()
    assert main(["verify", "--report", str(report), "--bundle", str(bundle)]) == 2
    assert (report.read_bytes(), bundle.read_bytes()) == before


def test_valid_overflow_pair_does_not_claim_compilation_success(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    (root / "AGENTS.md").write_text("# Rule\nKeep real tests.\n", encoding="utf-8")
    result = compile_repository(root, TaskSpec(TaskType.FIX, ("a.py",), 1))
    report, bundle = tmp_path / "report.json", tmp_path / "bundle.md"
    report.write_bytes(result.report)
    bundle.write_bytes(result.bundle)
    assert verify_pair(report, bundle)["compilation_status"] == "overflow"
    assert verify_pair(report, bundle)["authenticated"] is False
