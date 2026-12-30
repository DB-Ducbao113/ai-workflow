"""GFM and arrow-style regression tests: intentionally malformed samples fail."""

from __future__ import annotations

import importlib.util
import json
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

    def test_v6_mobile_source_is_required(self):
        broken = self.core.replace(
            'srcset="assets/readme/architecture-mobile/main.png"',
            'srcset="assets/readme/architecture/main.png"', 1,
        )
        self.assertNotEqual(broken, self.core)
        with self.assertRaisesRegex(ValueError, "responsive V6 mobile architecture"):
            VISUAL.validate_markdown(broken, "main")

    def test_backwards_bezier_arrow_rejected(self):
        sample = {
            "from": 1, "to": 2, "direction": "left", "stroke": 13, "head": 21,
            "start": [30, 100], "c1": [60, 95], "c2": [75, 110], "tip": [90, 100],
        }
        with self.assertRaisesRegex(ValueError, "backwards"):
            VISUAL.verify_arrow(sample, [], 1, "left", (200, 200))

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

    def test_reviewed_image_checksums_and_arrows(self):
        packs = json.loads((ROOT / "packs/CATALOG.json").read_text())["packs"]
        self.assertCountEqual(VISUAL.IMAGE_NAMES, ["main"] + [p["name"] for p in packs])
        self.assertEqual(VISUAL.validate_assets(), 1 + len(packs))

    def test_ai_workflow_architecture_dashboards_and_source(self):
        self.assertEqual(VISUAL.validate_architecture_assets(), len(VISUAL.IMAGE_NAMES))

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
