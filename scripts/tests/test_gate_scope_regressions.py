"""Behavioral Gate 0 and Gate 7 regressions found while importing Codex skills."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SPEC_VERIFIER = ROOT / "scripts/verify-spec.py"
GATE_VERIFIER = ROOT / "scripts/verify-gate.py"
GOOD_SPEC = ROOT / "examples/spec-verification/good-spec.md"
GOOD_GATE = ROOT / "examples/gate-verification/good-report.md"


class GateScopeRegressionTests(unittest.TestCase):
    def run_spec(self, path: Path, *, gate_ready: bool = True):
        command = [sys.executable, str(SPEC_VERIFIER)]
        if gate_ready:
            command.append("--gate-ready")
        command.append(str(path))
        return subprocess.run(command, capture_output=True, text=True, cwd=ROOT)

    def test_shipped_approved_spec_is_gate_ready(self):
        result = self.run_spec(GOOD_SPEC)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_section_and_requirement_ids_are_not_measures(self):
        with tempfile.TemporaryDirectory() as tmp:
            spec = Path(tmp) / "id-only.md"
            text = GOOD_SPEC.read_text()
            text = text.replace(
                "- 100% of the 24 discount regression cases pass, including the 3 reported failing baskets.\n"
                "- Checkout total equals cart total in 100% of property-based runs (1,000 generated baskets).",
                "- SC-01: The checkout feels more trustworthy and elegant.",
            )
            spec.write_text(text)
            result = self.run_spec(spec)
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertIn("SC-01", result.stdout)

    def test_every_success_criterion_needs_its_own_observable_measure(self):
        with tempfile.TemporaryDirectory() as tmp:
            spec = Path(tmp) / "mixed.md"
            text = GOOD_SPEC.read_text().replace(
                "- Checkout total equals cart total in 100% of property-based runs (1,000 generated baskets).",
                "- SC-02: The checkout feels more trustworthy and elegant.",
            )
            spec.write_text(text)
            result = self.run_spec(spec)
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertIn("SC-02", result.stdout)

    def test_coverage_rows_require_target_and_existing_requirement(self):
        mutations = {
            "missing target": "| S-01 | Total at checkout sometimes higher than cart | requirement |  | mapped |",
            "dangling REQ": "| S-01 | Total at checkout sometimes higher than cart | requirement | REQ-999 | mapped |",
        }
        original = GOOD_SPEC.read_text()
        old = "| S-01 | Total at checkout sometimes higher than cart | requirement | REQ-01, REQ-02 | mapped |"
        for label, replacement in mutations.items():
            with self.subTest(label=label), tempfile.TemporaryDirectory() as tmp:
                spec = Path(tmp) / "bad-coverage.md"
                self.assertIn(old, original)
                spec.write_text(original.replace(old, replacement, 1))
                result = self.run_spec(spec)
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertRegex(result.stdout, r"coverage|inventory|REQ")

    def test_gate_ready_spec_has_explicit_authority_routing_and_scope(self):
        text = GOOD_SPEC.read_text()
        for field in ("Scope authority", "Authority evidence", "Authority rationale",
                      "Pending material decisions", "Q01:", "Q12:",
                      "| orchestrator-intake |", "| developer |"):
            with self.subTest(field=field):
                self.assertIn(field, text)

    def test_gate_report_sample_has_explicit_author_and_checker(self):
        text = GOOD_GATE.read_text()
        self.assertIn("- Author:", text)
        self.assertIn("- Independent checker:", text)

    def test_non_ui_qa_example_uses_approved_scope_assessments(self):
        result = subprocess.run(
            [sys.executable, str(GATE_VERIFIER), str(GOOD_GATE), "--gate", "qa-tester"],
            capture_output=True, text=True, cwd=ROOT,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_frontend_coverage_cannot_be_silently_omitted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(GOOD_GATE.parent / "evidence", root / "evidence")
            shutil.copy2(GOOD_GATE.parent / "00-spec-and-routing.md", root / "00-spec-and-routing.md")
            report = root / "report.md"
            report.write_text("\n".join(line for line in GOOD_GATE.read_text().splitlines()
                                        if not line.startswith("| Frontend coverage:")) + "\n")
            result = subprocess.run(
                [sys.executable, str(GATE_VERIFIER), str(report), "--gate", "qa-tester"],
                capture_output=True, text=True, cwd=ROOT,
            )
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertIn("Frontend coverage", result.stdout)

    def test_real_ui_still_requires_real_evidence_even_with_non_ui_scope_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            report_root = Path(tmp)
            scripts = report_root / "scripts"
            workflow = report_root / "workflow"
            scripts.mkdir()
            workflow.mkdir()
            for name in ("verify-gate.py", "verify-spec.py", "verify-ui-evidence.py"):
                shutil.copy2(ROOT / "scripts" / name, scripts / name)
            shutil.copy2(ROOT / "workflow/gate-checklists.json",
                         workflow / "gate-checklists.json")
            spec = GOOD_GATE.parent / "00-spec-and-routing.md"
            shutil.copy2(spec, report_root / spec.name)
            report = report_root / "report.md"
            report.write_text(GOOD_GATE.read_text().replace(
                "UI review target: none", "UI review target: web"
            ))
            result = subprocess.run(
                [sys.executable, str(scripts / "verify-gate.py"), str(report),
                 "--gate", "qa-tester"],
                capture_output=True, text=True, cwd=report_root,
            )
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertIn("UI evidence manifest", result.stdout)

    def test_non_ui_scope_cannot_bypass_missing_approved_applicability(self):
        with tempfile.TemporaryDirectory() as tmp:
            report_root = Path(tmp)
            scripts = report_root / "scripts"
            workflow = report_root / "workflow"
            scripts.mkdir()
            workflow.mkdir()
            for name in ("verify-gate.py", "verify-spec.py", "verify-ui-evidence.py"):
                shutil.copy2(ROOT / "scripts" / name, scripts / name)
            shutil.copy2(ROOT / "workflow/gate-checklists.json",
                         workflow / "gate-checklists.json")
            spec = GOOD_GATE.parent / "00-spec-and-routing.md"
            text = spec.read_text().replace(
                "- Applicability ui_surface: OUT_OF_SCOPE",
                "- Applicability ui_surface: IN_SCOPE",
            )
            (report_root / spec.name).write_text(text)
            report = report_root / "report.md"
            report.write_text(GOOD_GATE.read_text())
            evidence = GOOD_GATE.parent / "evidence"
            shutil.copytree(evidence, report_root / "evidence")
            result = subprocess.run(
                [sys.executable, str(scripts / "verify-gate.py"), str(report),
                 "--gate", "qa-tester"],
                capture_output=True, text=True, cwd=report_root,
            )
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertIn("ui_surface", result.stdout)


if __name__ == "__main__":
    unittest.main()
