"""Guard the narrowly scoped vi-VN audition fixture exception."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import unittest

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


if __name__ == "__main__":
    unittest.main()
