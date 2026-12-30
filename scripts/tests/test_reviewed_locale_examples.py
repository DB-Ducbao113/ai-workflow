"""Guard the narrowly scoped vi-VN audition fixture exception."""

from __future__ import annotations

import importlib.util
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "repo_locale_validator", ROOT / "scripts/validate-repo.py",
)
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)


class ReviewedLocaleExamplesTests(unittest.TestCase):
    def test_verbatim_task_idea_records_preserve_source_language(self):
        self.assertTrue(VALIDATOR.is_verbatim_task_idea_record(
            "tasks/2026-12-22-sample/00-idea.md",
        ))
        self.assertFalse(VALIDATOR.is_verbatim_task_idea_record(
            "tasks/2026-12-22-sample/00-spec-and-routing.md",
        ))
        self.assertFalse(VALIDATOR.is_verbatim_task_idea_record(
            "tasks/00-idea.md",
        ))

    def test_reviewed_locale_hashes_match_published_pack(self):
        self.assertEqual(len(VALIDATOR.LOCALE_DATA_HASHES), 3)
        # Actual installed examples are optional in core-only checkouts.
        for name, digest in VALIDATOR.LOCALE_DATA_HASHES.items():
            self.assertEqual(len(digest), 64)
            path = ROOT / name
            if path.is_file():
                self.assertTrue(VALIDATOR.reviewed_locale_data(name, path.read_bytes()))

    def test_modified_or_unlisted_locale_files_are_rejected(self):
        for name in VALIDATOR.LOCALE_DATA_HASHES:
            self.assertFalse(VALIDATOR.reviewed_locale_data(name, b"unreviewed contents"))
        self.assertFalse(VALIDATOR.reviewed_locale_data(
            "skills-it/skills/unreviewed/SKILL.md", b"Vietnamese data",
        ))


class RepositoryLanguageBoundaryTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="language-boundary-")
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        files = {
            ".claude-plugin/marketplace.json": json.dumps({"metadata": {"version": "1.0.0"}}),
            "CHANGELOG.md": "## [1.0.0]\n",
            "workflow/gate-checklists.json": json.dumps({"gates": {"demo": {"required": ["exists"]}}}),
            "skills-index/SKILL-REGISTRY.json": json.dumps({"skills": []}),
            "skills-index/REPOSITORY-BOUNDARIES.json": json.dumps({
                "schema_version": 1, "external_workspaces": [{
                    "path": "integrations/example/workspace",
                    "reason": "Independent integration checkout",
                }],
            }),
            "skills/demo/SKILL.md": (
                '---\nname: demo\ndescription: Test role\nlicense: MIT\n'
                'metadata: {version: "1.0.0"}\n---\n'
                + "| TC-1 | fixture |\n" * 8
            ),
            "integrations/example/workspace/README.md": chr(0x1EA0),
        }
        for name, contents in files.items():
            self.file(name, contents)

    def file(self, relative, contents):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(contents)

    def validate(self):
        output = io.StringIO()
        with patch.object(VALIDATOR, "ROOT", str(self.root)), contextlib.redirect_stdout(output):
            result = VALIDATOR.main()
        return result, output.getvalue()

    def test_external_language_is_exempt_but_adjacent_canonical_text_is_not(self):
        result, output = self.validate()
        self.assertEqual(result, 0, output)
        self.file("integrations/example/workspace-backup/README.md", chr(0x1EA0))
        result, output = self.validate()
        self.assertEqual(result, 1, output)
        self.assertIn("workspace-backup/README.md", output)
        self.assertNotIn("text found in integrations/example/workspace/", output)

    def test_canonical_skill_language_stays_enforced(self):
        self.file("skills/demo/references/notes.md", chr(0x1EA0))
        result, output = self.validate()
        self.assertEqual(result, 1, output)
        self.assertIn("skills/demo/references/notes.md", output)

    def test_registered_skill_under_boundary_blocks_language_validation(self):
        self.file("skills-index/SKILL-REGISTRY.json", json.dumps({"skills": [{
            "path": "integrations/example/workspace/demo/SKILL.md",
        }]}))
        result, output = self.validate()
        self.assertEqual(result, 1, output)
        self.assertIn("overlaps external workspace", output)

    def test_case_variant_registered_alias_blocks_language_validation(self):
        canonical = self.root / "skills/demo/SKILL.md"
        self.file("integrations/example/workspace/demo/SKILL.md", canonical.read_text())
        hidden = self.root / "integrations/example/workspace/demo/SKILL.md"
        variant = self.root / "INTEGRATIONS/EXAMPLE/WORKSPACE/demo/SKILL.md"
        if not variant.exists() or not variant.samefile(hidden):
            self.skipTest("Requires a case-insensitive filesystem")
        canonical.unlink()
        canonical.symlink_to(variant)
        self.file("skills-index/SKILL-REGISTRY.json", json.dumps({"skills": [{
            "path": "skills/demo/SKILL.md",
        }]}))
        result, output = self.validate()
        self.assertEqual(result, 1, output)
        self.assertIn("overlaps external workspace", output)


if __name__ == "__main__":
    unittest.main()
