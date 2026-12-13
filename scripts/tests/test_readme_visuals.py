"""GFM and arrow-style regression tests: intentionally malformed samples fail."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "readme_visuals", ROOT / "scripts/validate-readme-visuals.py",
)
VISUAL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VISUAL)


class ReadmeVisualRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.core = (ROOT / "README.md").read_text()

    def test_main_all_four_tables_and_decision_edges(self):
        self.assertEqual(VISUAL.validate_markdown(self.core, "main"), 4)

    def test_missing_table_body_after_separator_is_rejected(self):
        broken = self.core.replace(
            "| :--- | :--- |\n| **PLAN**",
            "| :--- | :--- |\n\n| **PLAN**",
            1,
        )
        self.assertNotEqual(broken, self.core)
        with self.assertRaisesRegex(ValueError, "empty/broken"):
            VISUAL.validate_markdown(broken, "main")

    def test_mermaid_invalid_arrow_direction_is_rejected(self):
        broken = self.core.replace("Task --> O", "Task --- O", 1)
        self.assertNotEqual(broken, self.core)
        with self.assertRaisesRegex(ValueError, "directional"):
            VISUAL.validate_markdown(broken, "main")

    def test_eleven_reviewed_image_checksums_and_arrows(self):
        self.assertEqual(VISUAL.validate_assets(), 11)


if __name__ == "__main__":
    unittest.main()
