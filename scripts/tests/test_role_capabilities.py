"""The live registry, not hardcoded role lists, owns the skill roster."""

import importlib.util
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[2]
REGISTRY = json.loads((ROOT / "skills-index/SKILL-REGISTRY.json").read_text())
PACK_CATALOG = json.loads((ROOT / "packs/CATALOG.json").read_text())
spec = importlib.util.spec_from_file_location("role_capabilities", ROOT / "scripts/role-capabilities.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class RoleCapabilityTests(unittest.TestCase):
    def source_record(self, name):
        for record in REGISTRY["skills"]:
            if record["id"] == name:
                self.assertTrue((ROOT / record["path"]).is_file())
                return record
        for pack in PACK_CATALOG["packs"]:
            if name not in pack["skills"]:
                continue
            manifest = json.loads(subprocess.check_output([
                "git", "show", pack["commit"] + ":pack.json"
            ], cwd=ROOT))
            record = next(x for x in manifest["skills"] if x["id"] == name)
            path = record["path"]
            content = subprocess.check_output([
                "git", "show", pack["commit"] + ":" + path
            ], cwd=ROOT)
            self.assertEqual(hashlib.sha256(content).hexdigest(),
                             manifest["files_sha256"][path])
            return record
        self.fail(f"Missing published core/pack skill: {name}")

    def test_every_registered_skill_is_owned_by_exactly_one_core_role(self):
        roles = module.describe_roles(REGISTRY)
        self.assertEqual(len(roles), 10)
        counted = set()
        for role, info in roles.items():
            with self.subTest(role=role):
                base = next(x for x in REGISTRY["skills"] if x["id"] == role)
                self.assertEqual(info["core_skill"], base["path"])
                self.assertEqual(info["gate"], base["gate"])
                counted.add(role)
                for skill in info["specialists_and_tools"]:
                    original = next(x for x in REGISTRY["skills"] if x["id"] == skill["id"])
                    self.assertEqual(original["owner"], role)
                    self.assertEqual(original["path"], skill["path"])
                    self.assertNotIn(skill["id"], counted)
                    counted.add(skill["id"])
        self.assertEqual(counted, {x["id"] for x in REGISTRY["skills"]})

    def test_specialist_gaps_have_actual_package_files(self):
        specialties = {
            "developer": ("frontend-developer", "backend-developer", "database-engineer",
                          "3d-reconstruction-specialist", "3d-environment-artist",
                          "3d-cinematic-production", "3d-character-artist",
                          "3d-character-rigger"),
            "security-engineer": ("source-code-protection-specialist", "enterprise-skill-security"),
            "qa-tester": ("3d-scene-qa", "web-test-automation-engineer"),
            "release-devops": ("site-reliability-engineer",),
            "ui-ux-design": ("direct-video",),
        }
        for owner, ids in specialties.items():
            names = {x["id"] for x in module.describe_roles(REGISTRY, owner)[owner]["specialists_and_tools"]}
            for name in ids:
                with self.subTest(owner=owner, name=name):
                    record = self.source_record(name)
                    self.assertEqual(record["owner"], owner)
                    self.assertTrue(name in names or any(
                        name in pack["skills"] for pack in PACK_CATALOG["packs"]))

    def test_role_cli_filters_and_refuses_fictional_role(self):
        command = [sys.executable, str(ROOT / "scripts/role-capabilities.py")]
        ok = subprocess.run(command + ["--role", "developer", "--json"],
                            capture_output=True, text=True)
        self.assertEqual(ok.returncode, 0, ok.stderr)
        result = json.loads(ok.stdout)
        self.assertEqual(result["host_availability"], "NOT_VERIFIED")
        self.assertFalse(result["dispatch_authorized"])
        self.assertEqual(set(result["roles"]), {"developer"})
        bad = subprocess.run(command + ["--role", "imaginary-dev-team"],
                             capture_output=True, text=True)
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("Unknown canonical role", bad.stderr)

    def test_cinematic_specialist_does_not_replace_story_direction(self):
        self.assertEqual(self.source_record("direct-video")["owner"], "ui-ux-design")
        self.assertEqual(self.source_record("3d-cinematic-production")["owner"], "developer")
        self.assertEqual(self.source_record("3d-scene-qa")["owner"], "qa-tester")
        self.assertEqual(self.source_record("3d-reconstruction-specialist")["owner"], "developer")


if __name__ == "__main__":
    unittest.main()
