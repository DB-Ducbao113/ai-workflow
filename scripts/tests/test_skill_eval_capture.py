"""Capture actual emitted skill bytes; reject incomplete or stale evidence."""
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest


def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).resolve().parents[1] / filename)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


evals = module("capture_evals_test", "skill-evals.py")
capture = module("capture_test", "skill-eval-capture.py")


class CaptureTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name).resolve()
        self.skill = self.root / "sample"
        (self.skill / "evals").mkdir(parents=True)
        (self.skill / "references").mkdir()
        (self.skill / "SKILL.md").write_text("Read references/check.md before planning.")
        (self.skill / "references/check.md").write_text("Preserve input on failure.")
        (self.skill / "evals/evals.json").write_text(json.dumps({
            "skill_name": "sample", "evals": [
                {"id": n, "prompt": "Plan recovery " + str(n),
                 "expectations": ["SECRET_RUBRIC"]} for n in [1, 2]]}))
        self.run = self.root / "run"
        self.plan = evals.prepare([self.skill], self.run, [])
        capture.initialize(self.run, "observed-worker-id")
        self.output = io.StringIO()
        self.session = capture.Capture(self.run, self.output)

    def request(self):
        return {"key": "sample/1", "answer": "Runtime NOT_RUN; retain draft.",
                "execution_id": "actual-host-turn-id"}

    def edit_state(self, change):
        path = self.run / "capture/state.json"
        state = json.loads(path.read_text())
        change(state)
        path.write_text(json.dumps(state))
        self.session = capture.Capture(self.run, self.output)

    def test_begin_emits_and_records_actual_skill_without_rubric(self):
        self.session.begin("sample/1")
        text = self.output.getvalue()
        self.assertIn("Plan recovery 1", text)
        self.assertIn((self.skill / "SKILL.md").read_text(), text)
        self.assertNotIn("SECRET_RUBRIC", text)
        self.assertNotIn("SECRET_RUBRIC", (self.run / "capture/index.json").read_text())
        self.session.save(self.request())
        state = json.loads((self.run / "capture/state.json").read_text())
        self.assertTrue(any(e["path"] == str(self.skill / "SKILL.md")
                            for e in state["completed"][0]["emissions"]))
        self.assertEqual(self.session.verify()["status"], "in_progress")
        self.session.begin("sample/2")
        self.session.save(dict(self.request(), key="sample/2"))
        self.assertEqual(self.session.verify()["status"], "complete")

    def test_save_without_begin_cannot_create_response(self):
        with self.assertRaisesRegex(ValueError, "active"):
            self.session.save(self.request())
        self.assertFalse((self.run / "responses/sample--1.md").exists())

    def test_missing_mandatory_emission_blocks_save_and_verification(self):
        self.session.begin("sample/1")
        self.edit_state(lambda s: s["active"].update(
            emissions=[e for e in s["active"]["emissions"] if e["kind"] == "input"]))
        with self.assertRaisesRegex(ValueError, "skill emission"):
            self.session.save(self.request())
        self.assertFalse((self.run / "responses/sample--1.md").exists())

    def test_save_cannot_manufacture_source_reads(self):
        self.session.begin("sample/1")
        with self.assertRaisesRegex(ValueError, "fields"):
            self.session.save(dict(self.request(), sources_read=[str(self.skill / "SKILL.md")]))

    def test_sources_are_emitted_and_limited_to_current_case(self):
        self.session.begin("sample/1")
        self.session.sources([str(self.skill / "references/check.md")])
        self.assertIn("Preserve input on failure.", self.output.getvalue())
        before = self.output.getvalue()
        with self.assertRaisesRegex(ValueError, "allowed"):
            self.session.sources([str(self.skill / "evals/evals.json")])
        self.assertEqual(self.output.getvalue(), before)

    def test_source_drift_before_begin_and_after_emission_rejected(self):
        skill = self.skill / "SKILL.md"
        original = skill.read_text()
        skill.write_text("changed")
        with self.assertRaisesRegex(ValueError, "hash"):
            self.session.begin("sample/1")
        skill.write_text(original)
        self.session.begin("sample/1")
        self.session.sources([str(self.skill / "references/check.md")])
        (self.skill / "references/check.md").write_text("changed")
        with self.assertRaisesRegex(ValueError, "hash"):
            self.session.save(self.request())

    def test_changed_input_blocks_save(self):
        self.session.begin("sample/1")
        (self.run / "inputs/sample--1.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "hash"):
            self.session.save(self.request())

    def test_duplicate_save_and_begin_preserve_first_answer(self):
        self.session.begin("sample/1")
        self.session.save(self.request())
        first = (self.run / "responses/sample--1.md").read_bytes()
        with self.assertRaises(ValueError):
            self.session.save(dict(self.request(), answer="replacement"))
        with self.assertRaises(ValueError):
            self.session.begin("sample/1")
        self.assertEqual(first, (self.run / "responses/sample--1.md").read_bytes())

    def test_changed_response_and_removed_source_record_fail_verify(self):
        self.session.begin("sample/1")
        self.session.save(self.request())
        path = self.run / "responses/sample--1.md"
        original = path.read_bytes()
        path.write_text("replacement")
        with self.assertRaisesRegex(ValueError, "hash"):
            self.session.verify()
        path.write_bytes(original)
        self.edit_state(lambda s: s["completed"][0].update(emissions=[]))
        with self.assertRaisesRegex(ValueError, "emission"):
            self.session.verify()

    def test_failed_output_does_not_record_a_read(self):
        class BrokenOutput:
            def write(self, value):
                raise BrokenPipeError("consumer closed")
        self.session = capture.Capture(self.run, BrokenOutput())
        with self.assertRaises(BrokenPipeError):
            self.session.begin("sample/1")
        state = json.loads((self.run / "capture/state.json").read_text())
        self.assertIsNone(state["active"])

    def test_index_changes_and_existing_capture_rejected(self):
        with self.assertRaises(FileExistsError):
            capture.initialize(self.run, "other-worker")
        index = self.run / "capture/index.json"
        index.write_text(index.read_text() + " ")
        with self.assertRaisesRegex(ValueError, "index"):
            capture.Capture(self.run, self.output)

    def test_symlink_source_and_response_rejected(self):
        original = self.skill / "SKILL.md"
        other = self.root / "outside.md"
        other.write_bytes(original.read_bytes())
        original.unlink()
        original.symlink_to(other)
        with self.assertRaises(ValueError):
            self.session.begin("sample/1")
        original.unlink()
        original.write_bytes(other.read_bytes())
        self.session.begin("sample/1")
        response = self.run / "responses/sample--1.md"
        response.symlink_to(other)
        with self.assertRaises(ValueError):
            self.session.save(self.request())
        self.assertEqual(other.read_text(), "Read references/check.md before planning.")


if __name__ == "__main__":
    unittest.main()
