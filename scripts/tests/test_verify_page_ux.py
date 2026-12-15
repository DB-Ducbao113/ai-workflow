"""Negative-control tests for the mandatory all-pages UX review gate."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/verify-page-ux.py"
spec = importlib.util.spec_from_file_location("verify_page_ux", SCRIPT)
verifier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verifier)


class PageUxGateTests(unittest.TestCase):
    def fixture(self, screenshot):
        source = "skills/ui-ux-design/color-studio/index.html"
        entry = {"result": "PASS", "evidence": screenshot, "note": ""}
        return {
            "schema_version":1,
            "page":"Color Studio design workbench",
            "artifact_path":source,
            "purpose":"Tune and export a usable semantic color palette",
            "first_action":"Choose a saved starter palette",
            "design_source":"docs/UI-UX-EVERY-PAGE-GATE.md",
            "statuses": {x:entry.copy() for x in verifier.STATUSES},
            "interaction":entry.copy(),
            "keyboard":entry.copy(),
            "accessibility":entry.copy(),
            "visual_hierarchy":entry.copy(),
            "ip_protection":{"result":"PASS",
                             "classification":"private-preview",
                             "watermark":"© 2026 CHROMA · PRIVATE PREVIEW · NO UNAUTHORIZED COPYING",
                             "source_handling":"local-only",
                             "distribution":"not-authorized",
                             "evidence":screenshot},
            "responsive":[{"width":width,"result":"PASS","screenshot":screenshot,"note":""}
                          for width in (320,390,1440)],
            "critical_open_defects":[],
            "independent_review":{"result":"PASS","reviewer":"Independent QA reviewer",
                                  "evidence":screenshot},
            "not_tested":[]
        }

    def test_valid_complete_coverage_record_can_pass_schema(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            file=Path(directory)/"evidence.png"
            file.write_bytes(b"synthetic-test-evidence")
            report=self.fixture(str(file.relative_to(ROOT)))
            self.assertEqual(verifier.verify(report),([],[]))

    def test_missing_state_is_invalid_not_silent_pass(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            file=Path(directory)/"evidence.png"
            file.write_bytes(b"test")
            report=self.fixture(str(file.relative_to(ROOT)))
            del report["statuses"]["error"]
            errors,_=verifier.verify(report)
            self.assertTrue(any("state.error" in e for e in errors))

    def test_open_visual_bug_or_unreviewed_design_is_blocked(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            file=Path(directory)/"evidence.png"
            file.write_bytes(b"test")
            report=self.fixture(str(file.relative_to(ROOT)))
            report["critical_open_defects"]=["CS-UI-002"]
            report["independent_review"]["result"]="PENDING"
            _,blockers=verifier.verify(report)
            self.assertTrue(any("critical open defects" in b for b in blockers))
            self.assertTrue(any("independent" in b for b in blockers))

    def test_not_applicable_without_reason_and_escaping_path_fail(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            file=Path(directory)/"evidence.png"
            file.write_bytes(b"test")
            report=self.fixture(str(file.relative_to(ROOT)))
            report["statuses"]["loading"]={"result":"NOT_APPLICABLE","note":"no"}
            report["keyboard"]["evidence"]="../../etc/passwd"
            errors,_=verifier.verify(report)
            self.assertTrue(any("substantive reason" in e for e in errors))
            self.assertTrue(any("escapes repository" in e for e in errors))

    def test_missing_ip_review_cannot_pass(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            file=Path(directory)/"evidence.png"
            file.write_bytes(b"sample")
            report=self.fixture(str(file.relative_to(ROOT)))
            del report["ip_protection"]
            errors,_=verifier.verify(report)
            self.assertTrue(any("ip_protection" in e for e in errors))

    def test_public_preview_must_exclude_source_and_have_watermark(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            file=Path(directory)/"evidence.png"
            file.write_bytes(b"sample")
            report=self.fixture(str(file.relative_to(ROOT)))
            record=report["ip_protection"]
            record["classification"]="public-preview"
            record["source_handling"]="local-only"
            record["watermark"]=""
            errors,blockers=verifier.verify(report)
            self.assertTrue(any("watermark" in e for e in errors))
            self.assertTrue(any("excluded" in b for b in blockers))

    def test_private_preview_may_not_be_approved_for_distribution(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            file=Path(directory)/"evidence.png"
            file.write_bytes(b"sample")
            report=self.fixture(str(file.relative_to(ROOT)))
            report["ip_protection"]["distribution"]="approved"
            errors,_=verifier.verify(report)
            self.assertTrue(any("cannot be approved" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
