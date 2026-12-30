"""Pinned Everything Claude Code docs remain immutable reference-only data."""
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
VENDOR = ROOT / "vendor/approved-skill-sources/ecc"
MANIFEST = VENDOR / "SOURCE-INDEX.json"
WORKFLOW = ROOT / "workflow/ECC-ADAPTATION.md"
IMPORTER = ROOT / "scripts/import-ecc-reference.py"
spec = importlib.util.spec_from_file_location("aco_ecc_reference_import", IMPORTER)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class PinnedEccReferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = json.loads(MANIFEST.read_text())

    def test_source_identity_license_and_pinned_revision(self):
        self.assertEqual(self.index["source"], "https://github.com/affaan-m/ECC")
        self.assertEqual(self.index["commit"], "4adeee6732a12d1540f49a4d50a38ce8c97f9a53")
        self.assertEqual(len(self.index["files"]), 12)
        license = (VENDOR / "LICENSE").read_text()
        self.assertIn("MIT License", license)
        self.assertIn("Affaan Mustafa", license)

    def test_all_guides_exact_hash_verified_and_read_only(self):
        self.assertEqual(len(list(VENDOR.rglob("SKILL.md"))), 0)
        self.assertEqual(len([row for row in self.index["files"]
                              if row["source"].endswith("/SKILL.md")]), 9)
        for item in self.index["files"]:
            with self.subTest(path=item["source"]):
                path = VENDOR / item["stored"]
                self.assertTrue(path.is_file())
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),
                                 item["stored_sha256"])
                self.assertEqual(item["source_sha256"], item["stored_sha256"])
                if item["source"].endswith("/SKILL.md"):
                    self.assertTrue(item["stored"].endswith("/UPSTREAM.md"))
        self.assertEqual(set(module.inventory(VENDOR)),
                         {"SOURCE-INDEX.json"} | {x["stored"] for x in self.index["files"]})

    def test_no_upstream_executables_or_auto_hooks(self):
        files = [file for file in VENDOR.rglob("*") if file.is_file()]
        allowed = {".md", ".json", ""}
        self.assertTrue(all(path.suffix in allowed for path in files))
        self.assertFalse(any(path.name in ("install.sh", "install.ps1", "settings.json", "hooks.json")
                             for path in files))
        hooks = (ROOT / "hooks/codex-hooks.json").read_text()
        self.assertNotIn("ecc-homunculus", hooks)
        self.assertNotIn("observe.sh", hooks)
        self.assertNotIn("ecc-universal", hooks)

    def test_selective_adaptation_preserves_canonical_orchestrator(self):
        text = WORKFLOW.read_text()
        for label in ("continuous-learning-v2", "iterative-retrieval",
                      "strategic-compact", "context-budget", "unified-memory",
                      "agent-harness-construction", "verification-loop",
                      "agent-eval", "security-scan", "learned-patterns.py",
                      "independently useful checkpoint", "reference"):
            self.assertIn(label, text)
        self.assertIn("Orchestrator", text)
        self.assertIn("No upstream `install.sh`", text)
        for skill in ("orchestrator-intake",):
            self.assertIn("ECC-ADAPTATION.md", (ROOT/f"skills/{skill}/SKILL.md").read_text())
        self.assertIn("ECC-ADAPTATION.md",(ROOT/"workflow/UNIFIED-SKILLS.md").read_text())
        registry=json.loads((ROOT/"skills-index/SKILL-REGISTRY.json").read_text())
        # Only canonical core roles and Spec Kit tools live on the main
        # branch. Optional specialists remain in independently pinned packs.
        self.assertEqual(sum(s["kind"] in {"core", "tool"} for s in registry["skills"]), 19)
        self.assertFalse(any(item["id"].lower() == "ecc" for item in registry["skills"]))

    def test_importer_help_and_tool_packaging_contract(self):
        result = subprocess.run([sys.executable, str(IMPORTER), "--help"],
                                capture_output=True, text=True, check=True)
        self.assertIn("--checkout", result.stdout)
        self.assertTrue((ROOT / "scripts/learned-patterns.py").is_file())
        self.assertTrue((ROOT / "scripts/import-ecc-reference.py").is_file())
        # A source-only reference must not be silently installed as a skill.
        catalog = json.loads((ROOT / "packs/CATALOG.json").read_text())
        self.assertFalse(any("ecc" in skill for pack in catalog["packs"]
                             for skill in pack["skills"]))

    def test_tampered_reference_snapshot_is_distinguishable_from_pinned_bytes(self):
        with tempfile.TemporaryDirectory(prefix="ecc-tamper-fixture-") as scratch:
            copy = Path(scratch) / "ecc"
            shutil.copytree(VENDOR, copy)
            changed = copy / "skills/continuous-learning-v2/UPSTREAM.md"
            changed.write_text(changed.read_text() + "\nmalicious new instructions\n")
            self.assertNotEqual(module.inventory(copy), module.inventory(VENDOR))
            expected = {x["stored"]: x["stored_sha256"] for x in self.index["files"]}
            self.assertNotEqual(hashlib.sha256(changed.read_bytes()).hexdigest(),
                                expected["skills/continuous-learning-v2/UPSTREAM.md"])

    def test_owner_acceptance_is_policy_conformance_not_competitive_ranking(self):
        text = WORKFLOW.read_text()
        self.assertIn("## Acceptance and testing boundary", text)
        self.assertIn("conformance to the existing Agent Company OS", text)
        self.assertIn("Aggregate unit tests", text)
        self.assertIn("Gate verification", text)
        self.assertIn("not a comparison", text)


if __name__ == "__main__":
    unittest.main()
