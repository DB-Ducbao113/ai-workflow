"""Offline regression for portable, self-contained Chroma Studio."""
import importlib.util
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
STUDIO = ROOT / "skills/ui-ux-design/color-studio"


def loaded_module(path):
    spec = importlib.util.spec_from_file_location("color_studio_presets",path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BUILDER = loaded_module(STUDIO / "build_presets.py")


class AssetParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.scripts = []
        self.styles = []
        self.ranges = []
        self.buttons = []
    def handle_starttag(self, tag, attrs):
        info = dict(attrs)
        if "id" in info:
            self.ids.append(info["id"])
        if tag == "script" and info.get("src"):
            self.scripts.append(info["src"])
        if tag == "link":
            self.styles.append(info.get("href"))
        if tag == "input" and info.get("type") == "range":
            self.ranges.append(info.get("id"))
        if tag == "button":
            self.buttons.append(info.get("id"))


class ColorStudioAssetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (STUDIO/"index.html").read_text()
        cls.css = (STUDIO/"studio.css").read_text()
        cls.js = (STUDIO/"studio.js").read_text()
        cls.engine = (STUDIO/"color-engine.js").read_text()
        cls.parser = AssetParser()
        cls.parser.feed(cls.html)

    def test_presets_snapshot_matches_canonical_library(self):
        self.assertEqual((STUDIO/"presets.js").read_text(), BUILDER.render())
        self.assertIn("Lavender Atelier", BUILDER.render())
        self.assertIn("Dark Orchid", BUILDER.render())

    def test_single_entrypoint_and_local_assets(self):
        self.assertEqual(self.parser.scripts,
                         ["presets.js","color-engine.js","studio.js"])
        self.assertIn("studio.css",self.parser.styles)
        self.assertEqual(len(self.parser.ids),len(set(self.parser.ids)))
        for file in self.parser.scripts+self.parser.styles:
            self.assertTrue((STUDIO/file).is_file(),file)
        self.assertNotIn("cdn.",self.html.lower())
        self.assertNotIn("fetch(",self.js)
        self.assertNotIn("XMLHttpRequest",self.js)
        self.assertNotIn("goog-api-key",self.js.lower())

    def test_private_design_preview_has_static_copyright_watermark(self):
        self.assertIn('data-ip-watermark=', self.html)
        self.assertIn('© 2026 CHROMA STUDIO', self.html)
        self.assertIn('KH\u00d4NG SAO CH\u00c9P', self.html)
        self.assertIn('ip-preview-watermark', self.css)
        self.assertIn('@media print', self.css)
        policy=(ROOT/"docs/DESIGN-IP-PROTECTION.md").read_text()
        self.assertIn("every UI/UX demo", policy)
        self.assertIn("not access",policy)

    def test_expected_visual_control_inventory(self):
        self.assertTrue({
            "hue-slider","saturation-slider","brightness-slider","pastel-slider",
            "mix-slider"
        }.issubset(self.parser.ranges))
        expected_ids = {
            "wheel","wheel-handle","preset-select","live-preview","token-list",
            "contrast-list","tone-ramp","selected-color-native","selected-hex-input",
            "lock-selected","mix-a","mix-b","mix-track","mix-cursor",
            "mix-accent","mix-accent-alt","theme-dark","theme-light",
            "tab-dashboard","tab-components","tab-gradient",
            "copy-css-btn","export-json-btn","auto-repair"
        }
        self.assertFalse(expected_ids-set(self.parser.ids))
        self.assertEqual(len(re.findall(r'data-harmony="',self.html)),6)
        self.assertEqual(len(re.findall(r'data-method="',self.html)),2)

    def test_wheel_keyboard_and_browser_pointers_supported(self):
        self.assertIn('role="slider"',self.html)
        self.assertIn('tabindex="0"',self.html)
        for event in ("pointerdown","pointermove","pointerup","pointercancel","keydown"):
            self.assertIn('"' + event + '"',self.js)
        self.assertIn("setPointerCapture",self.js)
        self.assertIn('aria-valuetext',self.js)

    def test_actual_audit_and_negative_case_ui(self):
        self.assertIn("contrast",self.engine)
        self.assertIn("Math.cbrt",self.engine)
        self.assertIn('rolePairs = [',self.engine)
        self.assertIn("18-pair", (STUDIO/"README.md").read_text())
        self.assertIn("auto-repair",self.html)
        self.assertIn("ratio",self.js)
        self.assertIn("Engine.audit",self.js)

    def test_docs_and_no_spurious_orchestrator(self):
        self.assertTrue((STUDIO/"README.md").exists())
        self.assertIn("color-studio/index.html",
            (ROOT/"skills/ui-ux-design/SKILL.md").read_text())
        self.assertIn("../color-studio/index.html",
            (ROOT/"skills/ui-ux-design/references/color-composition-playbook.md").read_text())
        self.assertNotIn("name: orchestrator", (STUDIO/"README.md").read_text())

    def test_user_facing_ux_affordances_and_failure_recovery(self):
        for control in ("boot-error", "boot-retry", "ux-flow", "advanced-controls",
                        "undo-btn", "demo-feedback", "hex-error",
                        "chart-period-select", "chart-data-summary"):
            if control == "ux-flow":
                self.assertIn('class="ux-flow"', self.html)
            else:
                self.assertIn(f'id="{control}"', self.html)
        self.assertNotIn("This week ⌄", self.html)
        self.assertIn("role=\"alert\"", self.html)
        self.assertIn("<noscript>", self.html)
        self.assertIn("This week</option>", self.html)
        self.assertIn("renderDemoPeriod", self.js)
        self.assertIn("showHexError", self.js)
        self.assertIn("undoHistory", self.js)
        self.assertIn("prefers-reduced-motion", self.css)
        self.assertIn("bar-cycling::after", self.css)
        self.assertIn("bar-walking::after", self.css)

    def test_motion_contract_and_reduced_motion_implementation(self):
        contract=(STUDIO / "MOTION.md").read_text()
        self.assertIn("540ms chart-bar", (STUDIO / "README.md").read_text())
        for css in ("@property --studio-gradient-a",
                    ".preview-switch.motion-positioned::before",
                    ".chart-bars .bar-cell>i",
                    "prefers-reduced-motion:reduce",
                    ".advanced-inner"):
            self.assertIn(css,self.css)
        for js in ("const reduceMotion", "function advanceAnimation",
                   "function updateTabIndicator", "previewHeightAnimation",
                   "getBoundingClientRect().height", "lastRenderedView"):
            self.assertIn(js,self.js)
        self.assertIn("rapid",contract.lower())
        self.assertIn("reduced-motion",contract)
        browser=(STUDIO / "browser_smoke.py").read_text()
        self.assertIn("MOTION_SCRIPT =",browser)
        self.assertIn("REDUCED_MOTION_SCRIPT =",browser)


if __name__ == "__main__":
    unittest.main()
