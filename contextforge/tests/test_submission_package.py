"""Independent archive contracts; fixtures contain synthetic course material only."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile


TOOL = Path(__file__).resolve().parents[1] / "tools" / "package_submission.py"


class SubmissionPackageTests(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location("submission_package", TOOL)
        self.tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.tool)
        self.temporary = tempfile.TemporaryDirectory(prefix="cf-package-test-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.repo = self.root / "repository"
        for relative in (
            "README.md", "contextforge/README.md", "contextforge/pyproject.toml",
            "contextforge/MANIFEST.in", "contextforge/requirements-dev.lock",
            "contextforge/src/contextforge/__init__.py",
            "contextforge/src/contextforge/__main__.py", "contextforge/src/contextforge/py.typed",
            "contextforge/tests/test_example.py", "contextforge/evaluation/cases.json",
            "contextforge/evaluation/human_review/response-template.md",
            "contextforge/evaluation/real_cases/third_party/jaeger/LICENSE-APACHE.txt",
            "contextforge/evaluation/real_cases/third_party/jaeger/NOTICE.txt",
            "contextforge/tools/prepare_human_review.py",
            "contextforge/examples/login_demo/AGENTS.md",
            "contextforge/examples/login_demo/.contextforge.toml",
            "contextforge/examples/login_demo/.github/instructions/python.instructions.md",
            "contextforge/docs/ARCHITECTURE.md", "contextforge/evidence/summary.json", "docs/final/REPORT.md",
            "docs/weekly/week-04.md", "docs/burndown/sprint-1-burndown.csv",
        ):
            self.write(relative, (relative + "\n").encode())

    def write(self, relative, raw):
        path = self.repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        return path

    def package(self, name="submission"):
        output = self.root / name
        self.tool.package_submission(self.repo, output)
        return output

    def test_archive_preserves_runtime_demo_review_and_license_inputs(self):
        out = self.package()
        with zipfile.ZipFile(out / self.tool.ARCHIVE_NAME) as archive:
            names = set(archive.namelist())
            prefix = self.tool.PREFIX + "/"
            for relative in (
                "contextforge/src/contextforge/py.typed",
                "contextforge/evaluation/human_review/response-template.md",
                "contextforge/evaluation/real_cases/third_party/jaeger/LICENSE-APACHE.txt",
                "contextforge/evaluation/real_cases/third_party/jaeger/NOTICE.txt",
                "contextforge/examples/login_demo/.contextforge.toml",
                "contextforge/examples/login_demo/.github/instructions/python.instructions.md",
                "contextforge/evidence/summary.json", "docs/final/REPORT.md", "docs/weekly/week-04.md",
            ):
                self.assertIn(prefix + relative, names)
                self.assertEqual(archive.read(prefix + relative), (self.repo / relative).read_bytes())
            self.assertIn(b"Human review", archive.read(prefix + "README.md"))

    def test_deterministic_archive_and_manifests_ignore_source_mtimes(self):
        import os
        first = self.package("first")
        for path in self.repo.rglob("*"):
            if path.is_file():
                os.utime(path, (1700000000, 1700000000))
        second = self.package("second")
        for name in (self.tool.ARCHIVE_NAME, "source-manifest.json", "SHA256SUMS"):
            self.assertEqual((first / name).read_bytes(), (second / name).read_bytes())
        manifest = json.loads((first / "source-manifest.json").read_text())
        with zipfile.ZipFile(first / self.tool.ARCHIVE_NAME) as archive:
            for item in manifest["files"]:
                raw = archive.read(self.tool.PREFIX + "/" + item["path"])
                self.assertEqual(item["bytes"], len(raw))
                self.assertEqual(item["sha256"], hashlib.sha256(raw).hexdigest())
            self.assertEqual(len(archive.namelist()), len(manifest["files"]) + 1)

    def test_only_reviewed_course_screenshot_is_included(self):
        self.write("docs/final/viewer.png", b"synthetic reviewed fixture")
        self.write("docs/final/private-screenshot.png", b"not approved")
        files = self.tool.collect_files(self.repo)
        self.assertEqual(files["docs/final/viewer.png"], b"synthetic reviewed fixture")
        self.assertNotIn("docs/final/private-screenshot.png", files)

    def test_only_allowlisted_material_is_packaged(self):
        excluded = (
            "contextforge/.venv/lib/private.py", "contextforge/.contextforge-output/run/secret.json",
            "contextforge/tools/__pycache__/cached.pyc", "contextforge/tools/.env",
            "contextforge/tools/private.key", "contextforge/tools/credentials.json",
            "contextforge/src/contextforge.egg-info/SOURCES.txt",
            "contextforge/docs/.codex/state.json", "contextforge/docs/superpowers/plans/plan.md",
            "docs/final/.env.example", "docs/final/private.pem", "docs/final/backup.zip",
            ".git/config", "week4_初版方案/src/private.py", "random.py",
        )
        for relative in excluded:
            self.write(relative, b"NOT FOR SUBMISSION")
        out = self.package()
        with zipfile.ZipFile(out / self.tool.ARCHIVE_NAME) as archive:
            for relative in excluded:
                self.assertNotIn(self.tool.PREFIX + "/" + relative, archive.namelist())

    def test_private_course_material_is_excluded_even_with_allowed_suffix(self):
        private = (
            "docs/final/cover.private.tex",
            "docs/final/cover.PRIVATE.pdf",
            "docs/final/contact.private.json",
            "docs/final/notes.private.folder/reflections.md",
            "contextforge/docs/review.private.md",
        )
        for relative in private:
            self.write(relative, b"SYNTHETIC PRIVATE MATERIAL - DO NOT PACKAGE")
        out = self.package()
        with zipfile.ZipFile(out / self.tool.ARCHIVE_NAME) as archive:
            for relative in private:
                self.assertNotIn(self.tool.PREFIX + "/" + relative, archive.namelist())

    def test_known_extensionless_member_records_preserve_attribution(self):
        records = (
            "docs/members/week-04-72610560", "docs/members/week-05-72610560",
            "docs/members/week4-72610374", "docs/members/week5-72610374",
        )
        for relative in records:
            self.write(relative, b"Synthetic member contribution record\n")
        self.write("docs/members/unlisted-private-record", b"DO NOT PACKAGE")
        out = self.package()
        with zipfile.ZipFile(out / self.tool.ARCHIVE_NAME) as archive:
            for relative in records:
                self.assertEqual(archive.read(self.tool.PREFIX + "/" + relative),
                                 (self.repo / relative).read_bytes())
            self.assertNotIn(self.tool.PREFIX + "/docs/members/unlisted-private-record", archive.namelist())

    def test_active_ci_and_root_privacy_ignore_rules_are_preserved(self):
        required = {
            ".github/workflows/contextforge.yml": b"name: Synthetic test workflow\n",
            ".gitignore": b"*.private.*\n.env\n",
        }
        for relative, raw in required.items():
            self.write(relative, raw)
        out = self.package()
        with zipfile.ZipFile(out / self.tool.ARCHIVE_NAME) as archive:
            for relative, raw in required.items():
                self.assertEqual(archive.read(self.tool.PREFIX + "/" + relative), raw)

    def test_existing_output_is_refused_without_mutation(self):
        output = self.root / "existing"
        output.mkdir()
        (output / "keep").write_bytes(b"untouched")
        with self.assertRaises(self.tool.PackageError):
            self.tool.package_submission(self.repo, output)
        self.assertEqual(list(output.iterdir()), [output / "keep"])
        self.assertEqual((output / "keep").read_bytes(), b"untouched")

    def test_missing_required_input_publishes_nothing(self):
        (self.repo / "contextforge/pyproject.toml").unlink()
        output = self.root / "missing"
        with self.assertRaises(self.tool.PackageError):
            self.tool.package_submission(self.repo, output)
        self.assertFalse(output.exists())

    def test_traversal_source_and_output_are_rejected(self):
        for source, output in (
            (self.repo / "unused" / "..", self.root / "packet"),
            (self.repo, self.root / "unused" / ".." / "packet"),
        ):
            with self.subTest(source=source, output=output):
                with self.assertRaises(self.tool.PackageError):
                    self.tool.package_submission(source, output)
                self.assertFalse((self.root / "packet").exists())

    def test_output_cannot_pollute_selected_source_tree(self):
        output = self.repo / "contextforge/docs/submission"
        with self.assertRaises(self.tool.PackageError):
            self.tool.package_submission(self.repo, output)
        self.assertFalse(output.exists())

    def test_symlink_file_is_rejected_without_reading_target(self):
        target = self.root / "private.md"
        target.write_bytes(b"PRIVATE")
        link = self.repo / "contextforge/docs/link.md"
        try:
            link.symlink_to(target)
        except (OSError, NotImplementedError):
            self.skipTest("Creating symlinks is unavailable")
        with self.assertRaises(self.tool.PackageError):
            self.package()
        self.assertFalse((self.root / "submission").exists())

    def test_manifest_and_checksum_reject_tampering(self):
        out = self.package()
        archive = out / self.tool.ARCHIVE_NAME
        archive.write_bytes(archive.read_bytes() + b"extra trailing bytes")
        with self.assertRaises(self.tool.PackageError):
            self.tool.verify_submission(out)

    def test_nested_source_manifest_is_an_ordinary_input_file(self):
        self.write("contextforge/docs/source-manifest.json", b'{"scope":"historical"}\n')
        out = self.package()
        self.assertTrue(self.tool.verify_submission(out)["verified"])

    def test_io_failure_removes_only_files_created_by_this_run(self):
        sibling = self.root / "preserve.txt"
        sibling.write_bytes(b"PRESERVE")
        original = Path.open

        def fail_manifest(path, *args, **kwargs):
            if path.name == "source-manifest.json" and args and args[0] == "xb":
                raise OSError("simulated disk failure")
            return original(path, *args, **kwargs)

        with patch.object(Path, "open", fail_manifest):
            with self.assertRaisesRegex(OSError, "simulated disk failure"):
                self.package()
        self.assertFalse((self.root / "submission").exists())
        self.assertEqual(sibling.read_bytes(), b"PRESERVE")

    def test_corrupt_manifest_is_rejected_as_an_input_error(self):
        out = self.package()
        manifest = b"[]\n"
        (out / "source-manifest.json").write_bytes(manifest)
        archive_hash = hashlib.sha256((out / self.tool.ARCHIVE_NAME).read_bytes()).hexdigest()
        (out / "SHA256SUMS").write_text(
            f"{archive_hash}  {self.tool.ARCHIVE_NAME}\n{hashlib.sha256(manifest).hexdigest()}  source-manifest.json\n",
            encoding="utf-8", newline="\n")
        with self.assertRaises(self.tool.PackageError):
            self.tool.verify_submission(out)

    def test_modified_entry_is_rejected_even_with_updated_archive_checksum(self):
        out = self.package()
        archive_path = out / self.tool.ARCHIVE_NAME
        with zipfile.ZipFile(archive_path) as archive:
            entries = [(info, archive.read(info)) for info in archive.infolist()]
        with zipfile.ZipFile(archive_path, "w") as archive:
            for info, raw in entries:
                if info.filename.endswith("/src/contextforge/__init__.py"):
                    raw = b"TAMPERED"
                archive.writestr(info, raw)
        manifest = (out / "source-manifest.json").read_bytes()
        archive_hash = hashlib.sha256(archive_path.read_bytes()).hexdigest()
        (out / "SHA256SUMS").write_text(
            f"{archive_hash}  {self.tool.ARCHIVE_NAME}\n{hashlib.sha256(manifest).hexdigest()}  source-manifest.json\n",
            encoding="utf-8", newline="\n")
        with self.assertRaisesRegex(self.tool.PackageError, "Source entry hash mismatch"):
            self.tool.verify_submission(out)

    def test_metadata_contains_no_absolute_source_or_output_paths(self):
        out = self.package()
        for name in ("source-manifest.json", "SHA256SUMS"):
            self.assertNotIn(str(self.root), (out / name).read_text())
        with zipfile.ZipFile(out / self.tool.ARCHIVE_NAME) as archive:
            for info in archive.infolist():
                self.assertEqual(info.date_time, (1980, 1, 1, 0, 0, 0))
                self.assertEqual(info.comment, b"")
                self.assertEqual(info.extra, b"")


if __name__ == "__main__":
    unittest.main()
