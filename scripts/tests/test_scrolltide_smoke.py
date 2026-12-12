"""Isolated checks for the real-browser scrollshot CI fixture."""
import importlib.util
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "scrolltide_smoke", ROOT / "scripts/skill-smoke/scrolltide_smoke.py"
)
smoke = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(smoke)


class ScrolltideFixtureTests(unittest.TestCase):
    def test_fixture_has_real_scroll_stages_and_reduced_motion(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "site"
            smoke.create(target)
            html = (target / "index.html").read_text()
            self.assertEqual(html.count("<section "), 5)
            self.assertIn("prefers-reduced-motion", html)
            self.assertIn("addEventListener('scroll'", html)

    def test_missing_browser_report_cannot_be_verified(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(FileNotFoundError):
                smoke.verify(Path(folder))


if __name__ == "__main__":
    unittest.main()
