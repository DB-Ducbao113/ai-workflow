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

    def test_ai_workflow_architecture_dashboards_and_source(self):
        self.assertEqual(VISUAL.validate_architecture_assets(), 11)

    def test_ai_workflow_brand_is_primary(self):
        self.assertIn("AI Workflow", self.core)
        self.assertNotIn("Agent Company OS", self.core)
        self.assertIn("github.com/DB-Ducbao113/ai-workflow", self.core)

    def test_architecture_image_is_required(self):
        broken = self.core.replace('src="assets/readme/architecture/main.png"',
                                   'src="assets/readme/architecture/missing.png"', 1)
        with self.assertRaisesRegex(ValueError, "architecture preview"):
            VISUAL.validate_markdown(broken, "main")


if __name__ == "__main__":
    unittest.main()
