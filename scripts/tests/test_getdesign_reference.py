"""Exercise GetDesign catalog provenance, selective import and fail-closed cases."""

import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("getdesign_reference", ROOT / "scripts/getdesign_reference.py")
reference = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(reference)


class GetDesignReferenceTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="aiwf-getdesign-")
        self.addCleanup(scratch.cleanup)
        root = Path(scratch.name)
        self.source = root / "upstream"
        self.source.mkdir()
        self.project = root / "project"
        self.project.mkdir()
        self.framework = root / "framework"
        catalog_path = self.framework / reference.CATALOG
        catalog_path.parent.mkdir(parents=True)
        (self.source / "design-md/example").mkdir(parents=True)
        self.content = b"---\nname: Example\ncolors:\n  primary: '#333333'\n---\n"
        (self.source / "design-md/example/DESIGN.md").write_bytes(self.content)
        (self.source / "LICENSE").write_text(
            "MIT License\nCopyright (c) 2026 VoltAgent\n", encoding="utf-8"
        )
        subprocess.run(["git", "init", "-q", str(self.source)], check=True)
        subprocess.run(["git", "-C", str(self.source), "add", "."], check=True)
        subprocess.run(["git", "-C", str(self.source), "-c", "user.name=Test",
                        "-c", "user.email=test@example.invalid", "commit", "-qm", "test"], check=True)
        self.revision = subprocess.check_output(
            ["git", "-C", str(self.source), "rev-parse", "HEAD"], text=True
        ).strip()
        self.catalog = {
            "schema_version": 1, "repository": "https://github.com/VoltAgent/awesome-design-md",
            "commit": self.revision, "license": "MIT",
            "designs": {"example": hashlib.sha256(self.content).hexdigest()},
        }
        catalog_path.write_text(json.dumps(self.catalog), encoding="utf-8")

    def test_real_git_checkout_is_verified_and_selective_import_is_idempotent(self):
        self.assertEqual(reference.load_catalog(self.framework), self.catalog)
        reference.verify_source(self.source, self.catalog)
        copied = reference.import_reference(self.source, "example", self.project, root=self.framework)
        self.assertEqual(len(copied), 3)
        design = self.project / "design-references/example.DESIGN.md"
        self.assertEqual(design.read_bytes(), self.content)
        self.assertIn("not the referenced company's official", (
            self.project / "design-references/example.SOURCE.md").read_text())
        self.assertTrue(all("UNCHANGED" in line for line in reference.import_reference(
            self.source, "example", self.project, root=self.framework)))

    def test_dry_run_never_creates_files(self):
        lines = reference.import_reference(self.source, "example", self.project,
                                           dry_run=True, root=self.framework)
        self.assertTrue(all(line.startswith("DRY-RUN") for line in lines))
        self.assertFalse((self.project / "design-references").exists())

    def test_existing_modified_design_refuses_all_writes(self):
        dest = self.project / "design-references"
        dest.mkdir()
        (dest / "example.DESIGN.md").write_text("custom", encoding="utf-8")
        with self.assertRaisesRegex(reference.ReferenceError, "replace existing"):
            reference.import_reference(self.source, "example", self.project, root=self.framework)
        self.assertEqual((dest / "example.DESIGN.md").read_text(), "custom")
        self.assertFalse((dest / "example.SOURCE.md").exists())

    def test_unknown_and_path_traversal_slugs_rejected(self):
        for slug in ("../example", "unknown", "..", "example/../../tmp"):
            with self.assertRaises(reference.ReferenceError):
                reference.import_reference(self.source, slug, self.project, root=self.framework)

    def test_tampered_checkout_or_catalog_pin_rejected(self):
        (self.source / "design-md/example/DESIGN.md").write_text("modified", encoding="utf-8")
        with self.assertRaisesRegex(reference.ReferenceError, "checksum mismatch"):
            reference.import_reference(self.source, "example", self.project, root=self.framework)
        self.assertFalse((self.project / "design-references").exists())
        self.catalog["commit"] = "0" * 40
        with self.assertRaisesRegex(reference.ReferenceError, "pinned commit"):
            reference.verify_source(self.source, self.catalog)

    def test_destination_symlink_rejected(self):
        (self.project / "design-references").symlink_to(self.source, target_is_directory=True)
        with self.assertRaisesRegex(reference.ReferenceError, "Unsafe"):
            reference.import_reference(self.source, "example", self.project, root=self.framework)

    def test_actual_release_catalog_has_many_valid_pinned_slugs(self):
        catalog = reference.load_catalog()
        self.assertEqual(len(catalog["designs"]), 134)
        self.assertIn("vercel", catalog["designs"])
        self.assertIn("github", catalog["designs"])


if __name__ == "__main__":
    unittest.main()
