"""Core-only registry invariants; specialist packs are installed on demand."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("registry", ROOT / "scripts/validate-skill-registry.py")
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


class CoreRegistryTests(unittest.TestCase):
    def setUp(self):
        self.registry = json.loads((ROOT / "skills-index/SKILL-REGISTRY.json").read_text())
        self.marketplace = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.by_id = {item["id"]: item for item in self.registry["skills"]}

    def issues(self):
        return validator.validate(ROOT, self.registry, self.marketplace)

    def test_initial_core_registry_is_valid(self):
        self.assertEqual(self.issues(), [])
        self.assertEqual(sum(s["kind"] == "core" for s in self.registry["skills"]), 10)
        self.assertEqual(sum(s["kind"] == "tool" for s in self.registry["skills"]), 9)
        self.assertFalse(any(s["kind"] == "specialist" for s in self.registry["skills"]))

    def test_plain_description_with_yaml_mapping_separator_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "developer" / "SKILL.md"
            path.parent.mkdir()
            path.write_text('---\nname: developer\ndescription: Demo: verify the result\n---\n')
            with self.assertRaisesRegex(ValueError, "YAML mapping separator"):
                validator.metadata(path)

    def test_quoted_description_preserves_exact_trigger(self):
        description = 'QA: report "PASS" only when the tester\'s evidence supports it.'
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "SKILL.md"
            for scalar in (json.dumps(description), "'" + description.replace("'", "''") + "'"):
                with self.subTest(scalar=scalar):
                    path.write_text(f'---\nname: example\ndescription: {scalar}\n---\n')
                    self.assertEqual(validator.metadata(path)["description"], description)

    def test_plain_mapping_separator_is_rejected_for_specialists_too(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "game-design-director" / "SKILL.md"
            path.parent.mkdir()
            path.write_text('---\nname: game-design-director\ndescription: Design gameplay: rules and feedback\n---\n')
            with self.assertRaisesRegex(ValueError, "YAML mapping separator"):
                validator.metadata(path)

    def test_single_quoted_description_preserves_yaml_escaped_quote(self):
        description = "QA: tester's evidence is exact"
        path = Path("unused/SKILL.md")
        for scalar in ("'QA: tester''s evidence is exact'",):
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "example" / "SKILL.md"
                path.parent.mkdir()
                path.write_text(f'---\nname: example\ndescription: {scalar}\n---\n')
                self.assertEqual(validator.metadata(path)["description"], description)

    def test_duplicate_skill_is_rejected(self):
        self.registry["skills"].append(copy.deepcopy(self.by_id["developer"]))
        self.assertTrue(any("duplicate skill ID" in s for s in self.issues()))

    def test_required_speckit_dependency_is_enforced(self):
        self.by_id["speckit-converge"]["requires"] = []
        self.assertTrue(any("missing mandatory dependency" in s for s in self.issues()))

    def test_missing_tool_is_rejected(self):
        self.registry["skills"].remove(self.by_id["speckit-implement"])
        self.assertTrue(any("unregistered skill" in s or "missing mandatory capability" in s
                            for s in self.issues()))

    def test_core_role_cannot_be_replaced(self):
        self.by_id["developer"]["owner"] = "qa-tester"
        self.assertTrue(any("invalid canonical core assignment" in s for s in self.issues()))

    def test_plugin_registration_must_match(self):
        self.marketplace["plugins"][0]["skills"].pop()
        self.assertTrue(any("marketplace registration differs" in s for s in self.issues()))

    def test_route_still_uses_single_orchestrator(self):
        names = [x["id"] for x in validator.resolve(self.registry, ["developer", "qa-tester"])]
        self.assertEqual(names[0], "orchestrator-intake")
        self.assertEqual(names.count("orchestrator-intake"), 1)


if __name__ == "__main__":
    unittest.main()
