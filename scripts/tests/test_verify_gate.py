"""Negative controls for the gate report checker. Run with unittest discovery."""
import json
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/verify-gate.py"


class VerifyGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "scripts").mkdir()
        (self.root / "workflow").mkdir()
        self.script = self.root / "scripts/verify-gate.py"
        shutil.copyfile(SCRIPT, self.script)
        shutil.copyfile(ROOT / "scripts/verify-ui-evidence.py", self.root / "scripts/verify-ui-evidence.py")
        self.checklist = self.root / "workflow/gate-checklists.json"
        self.checklist.write_text(json.dumps({"gates": {"example-gate": {"required": [
            {"label": "Mandatory control", "match": ["mandatory control"]}
        ]}}}), encoding="utf-8")
        self.evidence = self.root / "evidence.txt"
        self.evidence.write_text("Executed check output.\n", encoding="utf-8")
        self.report = self.root / "report.md"

    def content(self):
        return """# Gate report

## 3. Verification results
Gate test cases: Total: 2 · PASS: 2 · FAIL: 0 · BLOCKED: 0

| ID | Result (PASS / FAIL / BLOCKED) | Evidence |
|---|---|---|
| TC-EX-01 | PASS | evidence.txt |
| TC-EX-02 | PASS | evidence.txt |

## 4. Coverage matrix

| Mandatory item | Test case(s) | Evidence | Result |
|---|---|---|---|
| Mandatory control | TC-EX-01, TC-EX-02 | evidence.txt | PASS |

## 5. Not tested / not covered
None.
""" + self.closing_sections()

    @staticmethod
    def closing_sections():
        # Fictional structural fixture; not an actual product QA approval.
        return """
## 7. Conditions to pass this gate
- [x] Synthetic test evidence and coverage structurally verified

## 9. Status
COMPLETE

## Assignment and evidence identity
- Author: test-author
- Independent checker: independent-test-checker
"""

    def run_report(self, content=None, gate="example-gate"):
        self.report.write_text(content if content is not None else self.content(), encoding="utf-8")
        args = [sys.executable, str(self.script), str(self.report)]
        if gate is not None:
            args += ["--gate", gate]
        return subprocess.run(args, cwd=self.root, capture_output=True, text=True,
                              encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))

    def assert_rejected(self, content=None, message=None, gate="example-gate"):
        result = self.run_report(content, gate)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        if message:
            self.assertIn(message, result.stdout)

    def test_positive_report(self):
        result = self.run_report()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_gate_option_is_mandatory(self):
        self.assert_rejected(gate=None, message="--gate is mandatory")

    def test_unknown_gate_rejected(self):
        self.assert_rejected(gate="invented", message="unknown gate key")

    def test_missing_tally_rejected(self):
        content = self.content().replace("Gate test cases: Total: 2 · PASS: 2 · FAIL: 0 · BLOCKED: 0", "")
        self.assert_rejected(content, "exactly one numeric test-case tally")

    def test_duplicate_tally_rejected(self):
        tally = "Gate test cases: Total: 2 · PASS: 2 · FAIL: 0 · BLOCKED: 0"
        self.assert_rejected(self.content().replace(tally, tally + "\n" + tally),
                             "exactly one numeric test-case tally")

    def test_zero_test_tally_rejected(self):
        self.assert_rejected(self.content().replace("Total: 2 · PASS: 2", "Total: 0 · PASS: 0"),
                             "at least one test case")

    def test_false_total_rejected(self):
        self.assert_rejected(self.content().replace("Total: 2 · PASS: 2", "Total: 3 · PASS: 3"),
                             "does not match executed rows")

    def test_empty_verification_table_rejected(self):
        content = self.content().replace("| TC-EX-01 | PASS | evidence.txt |\n", "")
        content = content.replace("| TC-EX-02 | PASS | evidence.txt |\n", "")
        self.assert_rejected(content, "no executed test-case rows")

    def test_duplicate_case_rejected(self):
        content = self.content().replace("| TC-EX-02 | PASS", "| TC-EX-01 | PASS")
        self.assert_rejected(content, "duplicate test-case ID")

    def test_invalid_case_id_rejected(self):
        self.assert_rejected(self.content().replace("| TC-EX-02 | PASS", "| made up | PASS"),
                             "invalid test-case ID")

    def test_undefined_coverage_case_rejected(self):
        content = self.content().replace("TC-EX-01, TC-EX-02", "TC-EX-01, TC-EX-99")
        self.assert_rejected(content, "undefined test-case reference")

    def test_invalid_coverage_reference_rejected(self):
        content = self.content().replace("TC-EX-01, TC-EX-02", "all tests")
        self.assert_rejected(content, "invalid test-case reference")

    def test_fail_row_overrides_fake_pass_tally(self):
        content = self.content().replace("| TC-EX-02 | PASS", "| TC-EX-02 | FAIL")
        self.assert_rejected(content, "result is FAIL")

    def test_blocked_row_overrides_fake_pass_tally(self):
        content = self.content().replace("| TC-EX-02 | PASS", "| TC-EX-02 | BLOCKED")
        self.assert_rejected(content, "result is BLOCKED")

    def test_invalid_test_result_rejected(self):
        self.assert_rejected(self.content().replace("| TC-EX-02 | PASS", "| TC-EX-02 | SKIPPED"),
                             "invalid result")

    def test_empty_test_evidence_rejected(self):
        self.assert_rejected(self.content().replace("| TC-EX-02 | PASS | evidence.txt |",
                                                    "| TC-EX-02 | PASS | |"),
                             "evidence cell is empty")

    def test_missing_evidence_file_rejected(self):
        self.evidence.unlink()
        self.assert_rejected(message="evidence file does not exist")

    def test_empty_evidence_file_rejected(self):
        self.evidence.write_text("", encoding="utf-8")
        self.assert_rejected(message="evidence file is empty")

    def test_missing_checklist_cannot_fall_back_to_cwd(self):
        forged_root = self.root / "forged"
        (forged_root / "workflow").mkdir(parents=True)
        shutil.copyfile(self.checklist, forged_root / "workflow/gate-checklists.json")
        self.checklist.unlink()
        self.report.write_text(self.content(), encoding="utf-8")
        result = subprocess.run([sys.executable, str(self.script), str(self.report),
                                 "--gate", "example-gate"], cwd=forged_root,
                                capture_output=True, text=True, encoding="utf-8",
                                env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("checklist file not found", result.stdout)

    def test_second_test_table_cannot_hide_failure(self):
        extra = """
Additional checks:

| ID | Result | Evidence |
|---|---|---|
| TC-EX-03 | FAIL | evidence.txt |

"""
        content = self.content().replace("## 4. Coverage matrix", extra + "## 4. Coverage matrix")
        self.assert_rejected(content, "result is FAIL")

    def test_empty_checklist_rejected(self):
        self.checklist.write_text('{"gates":{"example-gate":{"required":[]}}}', encoding="utf-8")
        self.assert_rejected(message="no mandatory items")

    def test_missing_mandatory_item_rejected(self):
        self.assert_rejected(self.content().replace("| Mandatory control |", "| Unrelated control |"),
                             "mandatory item MISSING")

    def test_bare_accepted_gap_cannot_authorize_pass(self):
        content = self.content().replace("None.", "- [ACCEPTED GAP] A required test was not run.")
        self.assert_rejected(content, "[ACCEPTED GAP] cannot authorize technical PASS")

    def test_scope_label_cannot_mask_accepted_gap(self):
        content = self.content().replace("None.", "- [OUT OF SCOPE] [ACCEPTED GAP] Missing test.")
        self.assert_rejected(content, "[ACCEPTED GAP] cannot authorize technical PASS")

    def test_accepted_gap_outside_bullet_list_rejected(self):
        content = self.content().replace("None.", "None.\n[ACCEPTED GAP] Missing test.")
        self.assert_rejected(content, "[ACCEPTED GAP] cannot authorize technical PASS")

    def test_real_security_gate_checklist_with_self_contained_evidence(self):
        gate = json.loads((ROOT / "workflow/gate-checklists.json").read_text())["gates"]["security-engineer"]
        self.checklist.write_text(json.dumps({"gates": {"security-engineer": gate}}), encoding="utf-8")
        items = gate["required"]
        cases = [f"TC-SEC-{n:02d}" for n in range(1, len(items) + 1)]
        content = (
            "# Security gate example\n\n## 3. Verification results\n"
            f"Gate test cases: Total: {len(cases)} · PASS: {len(cases)} · FAIL: 0 · BLOCKED: 0\n\n"
            "| ID | Result | Evidence |\n|---|---|---|\n"
            + "".join(f"| {case} | PASS | evidence.txt |\n" for case in cases)
            + "\n## 4. Coverage matrix\n\n"
            "| Mandatory item | Test case(s) | Evidence | Result |\n|---|---|---|---|\n"
            + "".join(f"| {item['label']} | {case} | evidence.txt | PASS |\n"
                      for item, case in zip(items, cases))
            + "\n## 5. Not tested / not covered\nNone.\n"
            + self.closing_sections()
        )
        result = self.run_report(content, gate="security-engineer")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_web_ui_gate_rejects_missing_live_evidence(self):
        self.checklist.write_text(json.dumps({"gates": {
            "ui-ux-design": {"required": [{"label": "Mandatory control", "match": ["mandatory control"]}]}
        }}))
        self.assert_rejected(self.content() + "\nUI review target: web\n",
                             "UI evidence manifest:", gate="ui-ux-design")

    def test_ui_gate_requires_explicit_surface(self):
        self.checklist.write_text(json.dumps({"gates": {
            "ui-ux-design": {"required": [{"label": "Mandatory control", "match": ["mandatory control"]}]}
        }}))
        self.assert_rejected(self.content(), "UI review target:", gate="ui-ux-design")

    def test_backend_gate_can_mark_none_with_reason(self):
        self.checklist.write_text(json.dumps({"gates": {
            "developer": {"required": [{"label": "Mandatory control", "match": ["mandatory control"]}]}
        }}))
        content = self.content() + (
            "\nUI review target: none\n"
            "UI scope rationale: Only a headless API schema was modified; there are no UI changes.\n"
        )
        self.assertEqual(self.run_report(content, gate="developer").returncode, 0)

    def test_none_without_reason_rejected(self):
        self.checklist.write_text(json.dumps({"gates": {
            "qa-tester": {"required": [{"label": "Mandatory control", "match": ["mandatory control"]}]}
        }}))
        self.assert_rejected(self.content() + "\nUI review target: none\n",
                             "UI scope rationale", gate="qa-tester")

    def test_web_design_gate_accepts_complete_runtime_screenshot_bundle(self):
        self.checklist.write_text(json.dumps({"gates": {
            "ui-ux-design": {"required": [{"label": "Mandatory control", "match": ["mandatory control"]}]}
        }}))
        spec = importlib.util.spec_from_file_location(
            "test_image_helper", ROOT / "scripts/tests/test_verify_ui_evidence.py"
        )
        helper = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(helper)
        photos = [
            ("desktop.png", "desktop", 1440, 900),
            ("mobile.png", "mobile", 390, 844),
        ]
        for name, _, w, h in photos:
            (self.root / name).write_bytes(helper.png(w, h, 30))
        (self.root / "run.log").write_text("Real website launched; screenshot capture run ended successfully.")
        (self.root / "review.md").write_text(
            "Inspected desktop and mobile captures separately. No layout clipping or overflow "
            "on this synthetic integration fixture. This is not a product quality review.\n"
        )
        manifest = {
            "schema_version": 1, "surface": "web", "source_commit": "deadbee",
            "scroll_effects": False,
            "runtime": {"command": "npm run dev", "exit_code": 0, "log": "run.log"},
            "review": {"reviewer": "fixture QA", "status": "PASS", "notes": "review.md"},
            "captures": [
                {"file": name, "viewport": viewport, "checkpoint": 0, "pixels": [w, h]}
                for name, viewport, w, h in photos
            ],
        }
        (self.root / "ui.json").write_text(json.dumps(manifest))
        report = self.content() + "\nUI review target: web\nUI evidence manifest: ui.json\n"
        result = self.run_report(report, gate="ui-ux-design")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

        (self.root / "mobile.png").write_bytes(b"fake screenshot")
        self.assert_rejected(report, "invalid PNG screenshot", gate="ui-ux-design")


if __name__ == "__main__":
    unittest.main()
