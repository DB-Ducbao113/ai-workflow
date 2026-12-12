"""Positive and negative controls for mandatory real UI evidence bundles."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import struct
import tempfile
import unittest
import zlib


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("ui_verifier", ROOT / "scripts/verify-ui-evidence.py")
ui = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ui)


def png(width: int, height: int, shade: int) -> bytes:
    def chunk(name: bytes, contents: bytes) -> bytes:
        return struct.pack(">I", len(contents)) + name + contents + struct.pack(">I", zlib.crc32(name + contents))
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    row = b"\x00" + bytes([shade, 30, 90]) * width
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(row * height, 1))
        + chunk(b"IEND", b"")
    )


class UiEvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "run.log").write_text("Executed actual website/server or simulator; no runtime errors.\n")
        (self.root / "review.md").write_text(
            "Desktop and mobile review: inspected layout, crop, overflow and transitions; "
            "all reviewed captures were readable. No remaining issues.\n"
        )
        self.file = self.root / "manifest.json"

    def web(self, scroll=False):
        captures = []
        for viewport, w, h in (("desktop", 1440, 900), ("mobile", 390, 844)):
            for stop in ((0, 25, 50, 75, 100) if scroll else (0,)):
                name = f"{viewport}-{stop:03}.png"
                (self.root / name).write_bytes(png(w, h, 20 + stop))
                captures.append({"viewport": viewport, "checkpoint": stop, "file": name, "pixels": [w, h]})
        return {
            "schema_version": 1, "surface": "web", "source_commit": "deadbee",
            "scroll_effects": scroll,
            "runtime": {"command": "npm run dev", "exit_code": 0, "log": "run.log"},
            "review": {"reviewer": "second reviewer", "status": "PASS", "notes": "review.md"},
            "captures": captures,
        }

    def mobile(self):
        file = "settings.png"
        (self.root / file).write_bytes(png(1170, 2532, 15))
        return {
            "schema_version": 1, "surface": "mobile", "source_commit": "deadbee",
            "runtime": {
                "command": "flutter run -d simulator-123", "exit_code": 0, "log": "run.log",
                "device_kind": "ios-simulator", "device_id": "simulator-123"
            },
            "review": {"reviewer": "second reviewer", "status": "PASS", "notes": "review.md"},
            "changed_screens": ["Settings"],
            "captures": [{"screen": "Settings", "file": file, "pixels": [1170, 2532]}],
        }

    def check(self, payload, target):
        self.file.write_text(json.dumps(payload))
        return ui.validate(self.file, target)

    def test_web_runtime_desktop_and_mobile_pass(self):
        self.assertEqual(self.check(self.web(), "web"), [])

    def test_scroll_five_stops_both_viewports_pass(self):
        self.assertEqual(self.check(self.web(scroll=True), "web"), [])

    def test_native_simulator_screenshots_pass(self):
        self.assertEqual(self.check(self.mobile(), "mobile"), [])

    def test_no_mobile_web_screenshot_blocks(self):
        data = self.web()
        data["captures"] = [c for c in data["captures"] if c["viewport"] != "mobile"]
        self.assertIn("missing mobile screenshot checkpoints", str(self.check(data, "web")))

    def test_missing_scroll_checkpoint_blocks(self):
        data = self.web(scroll=True)
        data["captures"] = [c for c in data["captures"] if not (c["viewport"] == "mobile" and c["checkpoint"] == 75)]
        self.assertIn("missing mobile screenshot checkpoints: [75]", str(self.check(data, "web")))

    def test_identical_scroll_frames_block(self):
        data = self.web(scroll=True)
        for shot in data["captures"]:
            if shot["viewport"] == "desktop":
                (self.root / shot["file"]).write_bytes(png(1440, 900, 10))
        self.assertIn("identical", str(self.check(data, "web")))

    def test_corrupt_png_blocks(self):
        data = self.web()
        (self.root / "desktop-000.png").write_bytes(b"not a real screenshot")
        self.assertIn("invalid PNG screenshot", str(self.check(data, "web")))

    def test_wrong_dimensions_block(self):
        data = self.web()
        data["captures"][0]["pixels"] = [100, 100]
        self.assertIn("declared pixels differ", str(self.check(data, "web")))

    def test_missing_run_log_blocks(self):
        data = self.web()
        data["runtime"]["log"] = "missing.log"
        self.assertIn("runtime.log", str(self.check(data, "web")))

    def test_failed_runtime_blocks(self):
        data = self.web()
        data["runtime"]["exit_code"] = 1
        self.assertIn("exit_code", str(self.check(data, "web")))

    def test_missing_visual_review_blocks(self):
        data = self.web()
        data["review"]["notes"] = "not-reviewed.md"
        self.assertIn("review.notes", str(self.check(data, "web")))

    def test_native_requires_simulator_and_changed_screen(self):
        data = self.mobile()
        data["runtime"]["device_kind"] = "physical-device"
        data["changed_screens"].append("Home")
        errors = str(self.check(data, "mobile"))
        self.assertIn("simulator", errors)
        self.assertIn("Home", errors)

    def test_source_and_image_cannot_escape_evidence_folder(self):
        data = self.web()
        data["captures"][0]["file"] = "../outside.png"
        self.assertIn("must stay inside", str(self.check(data, "web")))


if __name__ == "__main__":
    unittest.main()
