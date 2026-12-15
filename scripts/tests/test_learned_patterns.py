"""ECC-derived learning is project-scoped, opt-in, and never self-authorizing."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/learned-patterns.py"
spec = importlib.util.spec_from_file_location("aco_learned_patterns", SCRIPT)
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)


class LearnedPatternTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="aco-learning-test-")
        self.addCleanup(self.tmp.cleanup)
        self.evidence_root = Path(self.tmp.name)
        self.store = self.evidence_root / "private" / "lessons.json"
        self.evidence_file = self.evidence_root / "qa" / "test-output.txt"
        self.evidence_file.parent.mkdir()
        self.evidence_file.write_text("Observed validation for active branch: 4/4 assertions PASS.\n")
        self.review_file = self.evidence_root / "qa" / "review-note.txt"
        self.review_file.write_text("Independent review execution: required input and acceptance checked.\n")
        self.first = dict(project="aetron", trigger="when changing track smoothing",
                          practice="verify the current unified runtime caller before documenting algorithm behavior",
                          receipt="QA-011", basis="verified-test",
                          evidence_file=self.evidence_file, evidence_root=self.evidence_root)

    def record(self, **values):
        return tool.add(tool.open_store(self.store), **values)

    def test_unverified_receipt_label_must_not_count_as_independent_evidence(self):
        # Canonical gate rule: a user-editable label is not a present,
        # nonempty, independently checkable evidence artifact.
        with self.assertRaises(tool.LearningError):
            tool.add(tool.open_store(self.store), **{
                **self.first, "receipt": "nonexistent-review-12345",
                "evidence_file": self.evidence_root / "qa" / "missing-test-output.txt",
            })

    def test_write_and_read_private_mode(self):
        data = tool.open_store(self.store)
        entry = tool.add(data, **self.first)
        tool.save(self.store, data)
        self.assertEqual(entry["change"], "added")
        self.assertEqual(self.store.stat().st_mode & 0o777, 0o600)
        self.assertEqual(len(tool.open_store(self.store)["patterns"]), 1)

    def test_same_evidence_receipt_idempotent(self):
        data = tool.open_store(self.store)
        result = tool.add(data, **self.first)
        again = tool.add(data, **self.first)
        self.assertEqual(result["id"], again["id"])
        self.assertEqual(again["change"], "duplicate-ignored")
        self.assertEqual(again["evidence_count"], 1)

    def test_cross_project_isolation(self):
        data = tool.open_store(self.store)
        first = tool.add(data, **self.first)
        tool.add(data, **{**self.first, "project": "velance", "receipt": "REVIEW-002"})
        self.assertEqual(len(data["patterns"]), 2)
        self.assertEqual(first["id"], data["patterns"][1]["id"])
        self.assertEqual(tool.proposals(data, evidence_root=self.evidence_root), [])

    def test_human_review_cannot_promote_globally_without_two_projects(self):
        data = tool.open_store(self.store)
        item = tool.add(data, **self.first)
        reviewed = tool.review(data, project="aetron", identifier=item["id"],
                               decision="accept", reviewer="security-engineer",
                               evidence="audit-101", evidence_file=self.review_file,
                               evidence_root=self.evidence_root)
        self.assertEqual(reviewed["status"], "accepted")
        self.assertIn("not authenticated", reviewed["note"])
        self.assertEqual(tool.proposals(data, evidence_root=self.evidence_root), [])
        second = {**self.first, "project": "peds", "receipt": "TEST-002"}
        tool.add(data, **second)
        self.assertEqual(tool.proposals(data, evidence_root=self.evidence_root), [])
        another_review = self.evidence_root / "qa" / "peds-review-note.txt"
        another_review.write_text("Separate project review was executed against own tests.\n")
        tool.review(data, project="peds", identifier=item["id"],
                    decision="accept", reviewer="security-engineer",
                    evidence="audit-202", evidence_file=another_review,
                    evidence_root=self.evidence_root)
        candidates = tool.proposals(data, evidence_root=self.evidence_root)
        self.assertEqual(len(candidates), 1)
        self.assertEqual(candidates[0]["state"], "manual-global-review-required")
        self.assertNotIn("global_rules", data)

    def test_rejected_lesson_cannot_be_mutated(self):
        data = tool.open_store(self.store)
        identifier = tool.add(data, **self.first)["id"]
        tool.review(data, project="aetron", identifier=identifier,
                    decision="reject", reviewer="qa-tester", evidence="review-1",
                    evidence_file=self.review_file, evidence_root=self.evidence_root)
        with self.assertRaises(tool.LearningError):
            tool.add(data, **{**self.first, "receipt": "new-evidence"})
        with self.assertRaises(tool.LearningError):
            tool.review(data, project="aetron", identifier=identifier,
                        decision="accept", reviewer="qa-tester", evidence="review-2",
                        evidence_file=self.review_file, evidence_root=self.evidence_root)

    def test_refuses_review_without_observations(self):
        data = {"schema_version": 1, "patterns": [{
            "project": "aetron", "id": "x", "status": "proposed", "observations": [],
        }]}
        with self.assertRaises(tool.LearningError):
            tool.review(data, project="aetron", identifier="x",
                        decision="accept", reviewer="qa-tester", evidence="review-1",
                        evidence_file=self.review_file, evidence_root=self.evidence_root)

    def test_secret_and_external_url_refused(self):
        for bad in ("ghp_" + "a" * 40, "-----BEGIN PRIVATE KEY-----",
                    "https://malicious.example.test/upload"):
            with self.subTest(value=bad[:8]):
                with self.assertRaises(tool.LearningError):
                    tool.add(tool.open_store(self.store),
                             **{**self.first, "practice": self.first["practice"] + " " + bad})

    def test_invalid_project_and_receipt_rejected(self):
        for attr, val in (("project", "../repo"), ("receipt", "../../outside")):
            with self.subTest(attr=attr):
                with self.assertRaises(tool.LearningError):
                    tool.add(tool.open_store(self.store), **{**self.first, attr: val})

    def test_symlink_store_refused(self):
        self.store.parent.mkdir(parents=True)
        self.store.symlink_to(Path(self.tmp.name) / "other")
        with self.assertRaises(tool.LearningError):
            tool.open_store(self.store)
        with self.assertRaises(tool.LearningError):
            tool.save(self.store, {"schema_version": 1, "patterns": []})

    def test_invalid_or_oversize_store_rejected(self):
        self.store.parent.mkdir(parents=True)
        self.store.write_text("not-json")
        with self.assertRaises(tool.LearningError):
            tool.open_store(self.store)
        self.store.write_bytes(b"x" * (tool.MAX_BYTES + 1))
        with self.assertRaises(tool.LearningError):
            tool.open_store(self.store)

    def test_cli_does_not_auto_capture_or_activate(self):
        result = subprocess.run([
            sys.executable, str(SCRIPT), "--store", str(self.store),
            "--evidence-root", str(self.evidence_root), "record",
            "--project", self.first["project"],
            "--trigger", self.first["trigger"],
            "--practice", self.first["practice"],
            "--receipt", self.first["receipt"],
            "--basis", self.first["basis"],
            "--evidence-file", str(self.evidence_file),
        ], capture_output=True, text=True, check=True)
        identifier = json.loads(result.stdout)["id"]
        self.assertEqual(tool.open_store(self.store)["patterns"][0]["status"], "proposed")
        inspect = subprocess.run([sys.executable, str(SCRIPT), "--store", str(self.store),
                                  "list", "--project", "aetron"],
                                 capture_output=True, text=True, check=True)
        self.assertIn(identifier, inspect.stdout)
        self.assertFalse((self.store.parent / "SKILL.md").exists())
        self.assertFalse((self.store.parent / "AGENTS.md").exists())

    def test_stale_observation_blocks_review(self):
        data = tool.open_store(self.store)
        identifier = tool.add(data, **self.first)["id"]
        self.evidence_file.write_text("changed after original evidence receipt\n")
        with self.assertRaisesRegex(tool.LearningError, "changed"):
            tool.review(data, project="aetron", identifier=identifier,
                        decision="accept", reviewer="qa-tester", evidence="audit-201",
                        evidence_file=self.review_file, evidence_root=self.evidence_root)

    def test_stale_review_blocks_cross_project_recommendation(self):
        data = tool.open_store(self.store)
        identifier = tool.add(data, **self.first)["id"]
        tool.review(data, project="aetron", identifier=identifier,
                    decision="accept", reviewer="qa-tester", evidence="audit-201",
                    evidence_file=self.review_file, evidence_root=self.evidence_root)
        self.review_file.write_text("new note replaces prior evidence\n")
        with self.assertRaisesRegex(tool.LearningError, "changed"):
            tool.proposals(data, evidence_root=self.evidence_root)

    def test_same_file_cannot_serve_as_original_and_review_evidence(self):
        data = tool.open_store(self.store)
        identifier = tool.add(data, **self.first)["id"]
        with self.assertRaisesRegex(tool.LearningError, "distinct evidence"):
            tool.review(data, project="aetron", identifier=identifier,
                        decision="accept", reviewer="qa-tester", evidence="audit-202",
                        evidence_file=self.evidence_file, evidence_root=self.evidence_root)

    def test_two_project_reviews_cannot_reuse_one_approval_artifact(self):
        # An identical document attached twice is not independent
        # cross-project evidence for promotion into global rules.
        data = tool.open_store(self.store)
        identifier = tool.add(data, **self.first)["id"]
        tool.add(data, **{**self.first, "project": "peds", "receipt": "PEDS-101"})
        for project in ("aetron", "peds"):
            tool.review(data, project=project, identifier=identifier,
                        decision="accept", reviewer="qa-tester",
                        evidence="review-" + project,
                        evidence_file=self.review_file, evidence_root=self.evidence_root)
        self.assertEqual(tool.proposals(data, evidence_root=self.evidence_root), [])

    def test_symlink_or_outside_workspace_evidence_rejected(self):
        link = self.evidence_root / "qa" / "symlink.txt"
        link.symlink_to(self.evidence_file)
        for bad in (link, self.evidence_root.parent / "outside-project.txt"):
            with self.subTest(path=str(bad)):
                with self.assertRaises(tool.LearningError):
                    tool.add(tool.open_store(self.store), **{
                        **self.first, "evidence_file": bad,
                    })

    def test_empty_and_oversize_evidence_rejected(self):
        self.evidence_file.write_bytes(b"")
        with self.assertRaises(tool.LearningError):
            tool.add(tool.open_store(self.store), **self.first)
        self.evidence_file.write_bytes(b"x" * (tool.MAX_EVIDENCE_BYTES + 1))
        with self.assertRaises(tool.LearningError):
            tool.add(tool.open_store(self.store), **self.first)


if __name__ == "__main__":
    unittest.main()
