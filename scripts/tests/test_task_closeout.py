"""Regressions against misleading or incomplete end-of-task reports."""
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "closeout", ROOT / "scripts/verify-task-final-report.py"
)
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)

GOOD = """# Task Completion Report
## 1. Plan completion
Plan complete: YES
Planned items: 2
Completed items: 2
## 2. Itemized results
| ID | Deliverable | Status | Evidence |
| --- | --- | --- | --- |
| T-01 | Capture shot images | PASS | artifacts/shot.png actually inspected by QA |
| T-02 | Verify exported film | PASS | CI job 123 and actual decoded MP4 stream |
## 3. Reason for stopping
Stop reason: VERIFIED_COMPLETE
Stop details: All two scoped plan items have actual verification evidence.
## 4. User support / next action
User action required: NONE
Next action: No further action is required because every planned item passed.
"""


class CloseoutReportTests(unittest.TestCase):
    def test_completed_plan_accepted(self):
        self.assertEqual(checker.check(GOOD), [])

    def test_partial_plan_accepted_if_explicit(self):
        report = (
            GOOD.replace("Plan complete: YES", "Plan complete: NO")
            .replace("Completed items: 2", "Completed items: 1")
            .replace("| T-02 | Verify exported film | PASS |",
                     "| T-02 | Verify exported film | BLOCKED |")
            .replace("Stop reason: VERIFIED_COMPLETE", "Stop reason: ENVIRONMENT_LIMIT")
        )
        self.assertEqual(checker.check(report), [])

    def test_false_yes_rejected(self):
        report = GOOD.replace("| T-02 | Verify exported film | PASS |",
                              "| T-02 | Verify exported film | NOT_RUN |")
        self.assertIn("requires every planned item PASS", str(checker.check(report)))

    def test_false_no_rejected(self):
        self.assertIn("NO contradicts", str(checker.check(
            GOOD.replace("Plan complete: YES", "Plan complete: NO"))))

    def test_wrong_counts_rejected(self):
        self.assertIn("PASS rows", str(checker.check(
            GOOD.replace("Completed items: 2", "Completed items: 1"))))

    def test_missing_item_rejected(self):
        report = GOOD.replace(
            "| T-02 | Verify exported film | PASS | CI job 123 and actual decoded MP4 stream |\n", ""
        )
        self.assertIn("found 1", str(checker.check(report)))

    def test_missing_user_action_rejected(self):
        self.assertIn("User action required", str(checker.check(
            GOOD.replace("User action required: NONE", ""))))

    def test_vague_stop_rejected(self):
        self.assertIn("concrete explanation", str(checker.check(
            GOOD.replace("Stop details: All two scoped plan items have actual verification evidence.",
                         "Stop details: done"))))

    def test_invalid_stop_code_rejected(self):
        self.assertIn("invalid stop reason", str(checker.check(
            GOOD.replace("Stop reason: VERIFIED_COMPLETE", "Stop reason: STOPPED"))))

    def test_invalid_status_rejected(self):
        self.assertIn("invalid status", str(checker.check(
            GOOD.replace("| T-01 | Capture shot images | PASS |",
                         "| T-01 | Capture shot images | SKIPPED |"))))


if __name__ == "__main__":
    unittest.main()
