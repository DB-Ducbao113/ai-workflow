"""Deterministic tests for the isolated fframes video/audio smoke fixture."""

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import wave


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "fframes_smoke", ROOT / "scripts/skill-smoke/fframes_smoke.py"
)
smoke = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(smoke)


class FframesSmokeFixtureTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="fframes-smoke-fixture-")
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        (self.root / "src").mkdir()
        (self.root / "media").mkdir()

    def test_prepare_creates_timed_non_silent_sound_and_short_sequence(self):
        source = self.root / "src/lib.rs"
        source.write_text("Duration::Seconds(6.0)\nAudioMap::none()\n")
        smoke.prepare(self.root)
        result = source.read_text()
        self.assertIn("Duration::Seconds(1.5)", result)
        self.assertIn('AudioTrack::new(', result)
        self.assertIn('"cue.wav"', result)
        self.assertIn("Second(0.25)", result)
        with wave.open(str(self.root / "media/cue.wav"), "rb") as wav:
            self.assertEqual(wav.getnchannels(), 1)
            self.assertEqual(wav.getframerate(), 44_100)
            self.assertEqual(wav.getnframes(), 44_100)
            self.assertNotEqual(wav.readframes(100), b"\0" * 200)

    def test_prepare_refuses_changed_scaffolder_layout(self):
        source = self.root / "src/lib.rs"
        source.write_text("Duration::Seconds(6.0)\n")
        with self.assertRaisesRegex(RuntimeError, "Template API changed"):
            smoke.prepare(self.root)
        self.assertFalse((self.root / "media/cue.wav").exists())

    def test_verify_rejects_missing_video(self):
        with self.assertRaisesRegex(RuntimeError, "Missing or empty"):
            smoke.verify(self.root / "not-rendered.mp4", self.root / "frames")


if __name__ == "__main__":
    unittest.main()
