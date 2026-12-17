"""Project-scoped Codex skill export keeps sources intact and avoids global installs."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("codex_skill_export", ROOT / "scripts/export-codex-skills.py")
exporter = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(exporter)


class CodexSkillExportTests(unittest.TestCase):
    def test_exports_complete_skill_tree_into_project_local_location(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "source" / "example-skill"
            (source / "references").mkdir(parents=True)
            original = source / "SKILL.md"
            original.write_text("---\nname: example-skill\ndescription: Example task skill\n---\n")
            reference = source / "references" / "guide.md"
            reference.write_text("Reusable task-specific reference.\n")
            project = root / "consumer"
            project.mkdir()
            destination = project / ".agents" / "skills"
            with patch.object(exporter, "collect", return_value=(
                [("example-skill/SKILL.md", original),
                 ("example-skill/references/guide.md", reference)], ["web"]
            )):
                result = exporter.export(destination, project_root=project, packs_root=root / "packs")
            self.assertEqual(result["skills"], 1)
            self.assertEqual(result["files"], 2)
            self.assertEqual((destination / "example-skill/SKILL.md").read_text(), original.read_text())
            self.assertEqual((destination / "example-skill/references/guide.md").read_text(), reference.read_text())
            self.assertEqual(original.read_text(), "---\nname: example-skill\ndescription: Example task skill\n---\n")

    def test_export_refuses_codex_home_layout(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(exporter.ExportError, "project-local"):
                exporter.export(Path(folder) / ".codex" / "skills", project_root=Path(folder),
                                packs_root=Path(folder))

    def test_export_refuses_home_as_project_root(self):
        destination = Path.home() / ".agents" / "skills"
        with self.assertRaisesRegex(exporter.ExportError, "home directory"):
            exporter.export(destination, project_root=Path.home(), packs_root=Path("/missing"))

    def test_export_preserves_nonempty_destination(self):
        with tempfile.TemporaryDirectory() as folder:
            destination = Path(folder) / "consumer" / ".agents" / "skills"
            destination.mkdir(parents=True)
            keep = destination / "user-skill" / "SKILL.md"
            keep.parent.mkdir()
            keep.write_text("User-owned skill.\n")
            with patch.object(exporter, "collect", return_value=([], [])):
                with self.assertRaisesRegex(exporter.ExportError, "not empty"):
                    exporter.export(destination, project_root=destination.parents[1],
                                    packs_root=Path(folder))
            self.assertEqual(keep.read_text(), "User-owned skill.\n")


if __name__ == "__main__":
    unittest.main()
