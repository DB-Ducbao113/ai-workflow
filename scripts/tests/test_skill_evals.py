"""Behavioral eval evidence: real responses, stale-source and review failure controls."""
import copy
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
import uuid
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("skill_evals", Path(__file__).resolve().parents[1] / "skill-evals.py")
evals = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(evals)


class SkillEvaluationTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name).resolve()
        self.skill = self.root / "sample"
        (self.skill / "evals").mkdir(parents=True)
        (self.skill / "references").mkdir()
        (self.skill / "SKILL.md").write_text("---\nname: sample\n---\nRead references/checks.md for input preservation.")
        (self.skill / "references/checks.md").write_text("Keep draft on error.")
        (self.skill / "evals/evals.json").write_text(json.dumps({"skill_name": "sample", "evals": [{"id": 1, "prompt": "Plan failed-save recovery.", "files": [], "expected_output": "not exposed", "expectations": ["Retain draft on save failure.", "Do not invent execution."]}]}))
        self.run_dir = self.root / "run"
        self.plan = evals.prepare([self.skill], self.run_dir, [])
        case = self.plan["cases"][0]
        self.response = self.run_dir / case["response"]
        self.response.write_text("Retain the draft when save fails. Runtime checks are NOT_RUN.")
        self.reviews = {"schema_version": 1, "run_id": self.plan["run_id"], "evaluator": "agent-e", "reviewer": "agent-r", "cases": [{"key": case["key"], "execution_id": "agent-e-turn-1", "response_sha256": evals.digest(self.response), "checks": [{"index": 0, "status": "PASS", "evidence": "Retain the draft when save fails."}, {"index": 1, "status": "PASS", "evidence": "Runtime checks are NOT_RUN."}]}]}
        self.review_file = self.run_dir / "reviews.json"

    def report(self, review=None):
        self.review_file.write_text(json.dumps(self.reviews if review is None else review))
        return evals.report(self.run_dir, self.review_file)

    def test_response_review_passes_and_plan_hides_rubric_from_input(self):
        result = self.report()
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["skills"]["sample"], {"PASS": 1, "FAIL": 0, "NOT_RUN": 0})
        data = (self.run_dir / self.plan["cases"][0]["input"]).read_text()
        self.assertNotIn("not exposed", data)
        self.assertNotIn("expectations", data)

    def test_missing_review_or_response_never_passes(self):
        self.assertEqual(evals.report(self.run_dir, self.review_file)["status"], "NOT_RUN")
        self.response.unlink()
        self.assertNotEqual(self.report()["status"], "PASS")

    def test_stale_skill_and_reference_are_rejected(self):
        for path in (self.skill / "SKILL.md", self.skill / "references/checks.md"):
            old = path.read_text()
            path.write_text(old + " changed")
            self.assertEqual(self.report()["status"], "STALE")
            path.write_text(old)
        (self.skill / "references/new.md").write_text("new decision")
        self.assertEqual(self.report()["status"], "STALE")

    def test_incomplete_duplicate_or_failed_checks_never_pass(self):
        for checks in ([self.reviews["cases"][0]["checks"][0]], self.reviews["cases"][0]["checks"] * 2, [{"index": 0, "status": "FAIL", "evidence": "No evidence"}, self.reviews["cases"][0]["checks"][1]]):
            bad = copy.deepcopy(self.reviews)
            bad["cases"][0]["checks"] = checks
            self.assertNotEqual(self.report(bad)["status"], "PASS")

    def test_changed_response_and_unsubstantiated_evidence_rejected(self):
        self.response.write_text("changed response")
        self.assertNotEqual(self.report()["status"], "PASS")
        self.reviews["cases"][0]["response_sha256"] = evals.digest(self.response)
        self.assertNotEqual(self.report()["status"], "PASS")

    def test_same_evaluator_reviewer_or_missing_case_rejected(self):
        bad = copy.deepcopy(self.reviews)
        bad["reviewer"] = bad["evaluator"]
        self.assertNotEqual(self.report(bad)["status"], "PASS")
        bad = copy.deepcopy(self.reviews)
        bad["cases"] = []
        self.assertNotEqual(self.report(bad)["status"], "PASS")

    def test_duplicate_cases_or_unknown_selection_rejected_before_output(self):
        with self.assertRaises(ValueError):
            evals.prepare([self.skill, self.skill], self.root / "duplicate", [])
        with self.assertRaises(ValueError):
            evals.prepare([self.skill], self.root / "unknown", ["sample/99"])
        self.assertFalse((self.root / "unknown").exists())

    def test_existing_output_preserved(self):
        with self.assertRaises(FileExistsError):
            evals.prepare([self.skill], self.run_dir, [])
        self.assertTrue(self.response.exists())

    def test_symlink_response_and_traversing_plan_rejected(self):
        target = self.root / "outside.md"
        target.write_text(self.response.read_text())
        self.response.unlink()
        self.response.symlink_to(target)
        self.assertNotEqual(self.report()["status"], "PASS")
        self.plan["cases"][0]["response"] = "../outside.md"
        (self.run_dir / "plan.json").write_text(json.dumps(self.plan))
        self.assertNotEqual(self.report()["status"], "PASS")

    def test_malformed_json_and_plan_changes_fail_closed(self):
        self.review_file.write_text("bad json")
        self.assertNotEqual(evals.report(self.run_dir, self.review_file)["status"], "PASS")
        self.plan["cases"][0]["expectations"] = []
        (self.run_dir / "plan.json").write_text(json.dumps(self.plan))
        self.assertNotEqual(self.report()["status"], "PASS")

    def test_symlink_output_final_or_parent_rejected(self):
        real = self.root / "realrun"
        real.mkdir()
        link_out = self.root / "linkout"
        link_out.symlink_to(real)
        with self.assertRaises(ValueError):
            evals.prepare([self.skill], link_out / "child", [])
        parent_link = self.root / "parentlink"
        parent_link.symlink_to(self.root)
        with self.assertRaises(ValueError):
            evals.prepare([self.skill], parent_link / "child", [])

    def test_non_benign_symlink_parent_rejected(self):
        real = self.root / "realrun"
        real.mkdir()
        link_parent = self.root / "tmplink"
        link_parent.symlink_to(real)
        # Only OS-temp redirects (/tmp, /var, /var/folders and their /private variants) are tolerated.
        with self.assertRaises(ValueError):
            evals.prepare([self.skill], link_parent / "child", [])

    @unittest.skipUnless(sys.platform == "darwin" and os.path.islink("/tmp"), "macOS /tmp symlink only")
    def test_macos_temp_symlink_parent_allowed(self):
        out = Path("/tmp") / f"evalrun-{uuid.uuid4().hex}"
        try:
            plan = evals.prepare([self.skill], out, [])
            self.assertEqual(plan["cases"][0]["key"], "sample/1")
        finally:
            import shutil
            shutil.rmtree(out, ignore_errors=True)

    def test_registered_suite_covers_every_installed_skill(self):
        records = evals.registered_skills()
        plan = evals.prepare(None, self.root / "registered", [], registered=True)
        self.assertEqual(len(plan["sources"]), len(records))
        for source in plan["sources"]:
            prompts = [json.loads((self.root / "registered" / case["input"]).read_text())["prompt"]
                       for case in plan["cases"] if case["key"].startswith(source["skill"] + "/")]
            self.assertGreaterEqual(len(set(prompts)), 2, source["skill"])
        self.assertEqual(evals.validate_plan(self.root / "registered", plan), [])

        plan["cases"].pop()
        with self.assertRaisesRegex(ValueError, "Incomplete registered"):
            evals.validate_plan(self.root / "registered", plan)

    def test_registered_subset_and_source_removal(self):
        name = evals.registered_skills()[0].name
        key = name + "/" + str(evals.collect(evals.registered_skills()[0])[2][0]["id"])
        run = self.root / "subset"
        plan = evals.prepare(None, run, [key], registered=True)
        self.assertEqual([case["key"] for case in plan["cases"]], [key])
        self.assertEqual(evals.validate_plan(run, plan), [])
        plan["sources"].pop()
        with self.assertRaisesRegex(ValueError, "Registry sources changed"):
            evals.validate_plan(run, plan)

    def test_supplement_requires_registered_path_and_detects_rubric_change(self):
        local = self.skill / "evals/evals.json"
        cases = json.loads(local.read_text())["evals"]
        local.unlink()
        supplement = self.root / "suite.json"
        supplement.write_text(json.dumps({"sample": cases}))
        with patch.object(evals, "SUPPLEMENT", supplement):
            with self.assertRaisesRegex(ValueError, "No local evaluations"):
                evals.collect(self.skill)
            with patch.object(evals, "registered_skills", return_value=[self.skill]):
                for inputs in [cases, cases + [dict(cases[0], id=2, prompt="  PLAN failed-save recovery. ")]]:
                    supplement.write_text(json.dumps({"sample": inputs}))
                    with self.assertRaisesRegex(ValueError, "two distinct prompts"):
                        evals.prepare(None, self.root / "bad", [], registered=True)
                run = self.root / "fallback"
                cases.append(dict(cases[0], id=2, prompt="Recover after a timeout."))
                supplement.write_text(json.dumps({"sample": cases}))
                plan = evals.prepare(None, run, [], registered=True)
                cases[0]["expectations"] = ["Changed rule"]
                supplement.write_text(json.dumps({"sample": cases}))
                self.assertIn("sample", evals.validate_plan(run, plan))
                supplement.write_text("{}")
                with self.assertRaisesRegex(ValueError, "Missing evaluations"):
                    evals.collect(self.skill)

    def test_required_fixture_is_bound_to_run(self):
        data = json.loads((self.skill / "evals/evals.json").read_text())
        data["evals"][0]["files"] = ["fixture.txt"]
        (self.skill / "fixture.txt").write_text("original input")
        (self.skill / "evals/evals.json").write_text(json.dumps(data))
        plan = evals.prepare([self.skill], self.root / "with-fixture", [])
        input_data = json.loads((self.root / "with-fixture" / plan["cases"][0]["input"]).read_text())
        self.assertIn("fixture.txt", input_data["files"])
        (self.skill / "fixture.txt").write_text("new input")
        self.assertEqual(evals.report(self.root / "with-fixture", self.review_file)["status"], "STALE")


if __name__ == "__main__":
    unittest.main()
