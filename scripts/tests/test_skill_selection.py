"""Selection catalog, load policy, and size budgets for the core skills."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "workflow/SKILL-SELECTION.md"
BASELINE = ROOT / "workflow/SKILL-BASELINE.md"
REGISTRY = ROOT / "skills-index/SKILL-REGISTRY.json"

BUDGETS = {
    "orchestrator-intake": 12_000,
    "business-analyst": 26_000,
    "solution-architect": 31_000,
    "ui-ux-design": 36_000,
    "security-engineer": 31_000,
    "developer": 32_000,
    "code-review": 26_000,
    "integration-engineer": 29_000,
    "qa-tester": 30_000,
    "release-devops": 32_000,
}

HOST_TOOLS = {
    "orca-cli",
    "orca-computer-use",
    "browser-automation",
    "game-development",
    "img2threejs",
}


class SkillSelectionTests(unittest.TestCase):
    def setUp(self):
        self.registry = json.loads(REGISTRY.read_text())
        self.catalog = CATALOG.read_text()
        self.orchestrator = (ROOT / "skills/orchestrator-intake/SKILL.md").read_text()

    def test_catalog_covers_every_registered_skill(self):
        self.assertIn("../packs/CATALOG.json", self.catalog)
        packs = json.loads((ROOT / "packs/CATALOG.json").read_text())["packs"]
        candidates = [name for pack in packs
                      for name in pack["skills"] + pack.get("local_only", [])]
        self.assertEqual(len(candidates), len(set(candidates)))
        for skill in self.registry["skills"]:
            if skill["kind"] == "specialist":
                self.assertIn(skill["id"], candidates)
            else:
                self.assertIn(f"`{skill['id']}`", self.catalog, msg=skill["id"])

    def test_catalog_covers_host_tool_skills(self):
        for name in HOST_TOOLS:
            self.assertIn(f"`{name}`", self.catalog, msg=name)

    def test_load_policy_is_explicit(self):
        self.assertIn("Load a specialist only when its gate is SELECTED", self.catalog)
        self.assertIn("Default cap for a standard task", self.catalog)
        self.assertIn("An unselected skill is not read", self.catalog)
        self.assertIn("Load policy — read this before opening any skill", self.orchestrator)
        self.assertIn("workflow/SKILL-SELECTION.md", self.orchestrator)
        self.assertIn("never load unselected skills", self.orchestrator)

    def test_orchestrator_still_has_core_gate0_sections(self):
        for heading in (
            "## 1. Role & Principles",
            "## 4. What To Do — Step-by-Step Workflow",
            "## 9. Gate Checklist",
            "## 12. References",
        ):
            self.assertIn(heading, self.orchestrator, msg=heading)

    def test_step9_is_a_summary_not_the_full_execution_loop(self):
        self.assertIn("summary; authoritative detail in `workflow/EXECUTION-LOOP.md`", self.orchestrator)
        self.assertIn("assert-complete", self.orchestrator)

    def test_standard_intake_remains_reachable_without_loading_it_for_questions(self):
        directory = ROOT / "skills/orchestrator-intake"
        procedure = directory / "standard-intake.md"
        self.assertTrue(procedure.is_file())
        self.assertIn("standard-intake.md", self.orchestrator)
        self.assertIn("Standard", self.orchestrator)
        self.assertIn("Informational", self.orchestrator)
        original_header = procedure.read_bytes().split(b"\n---\n", 1)[0]
        entry_header = (directory / "SKILL.md").read_bytes().split(b"\n---\n", 1)[0]
        self.assertEqual(entry_header, original_header)
        self.assertIn("## 9. Gate Checklist", procedure.read_text())

    def test_baseline_is_shared_and_linked(self):
        self.assertTrue(BASELINE.is_file())
        for skill_id in BUDGETS:
            text = (ROOT / "skills" / skill_id / "SKILL.md").read_text()
            self.assertIn("SKILL-BASELINE.md", text, msg=skill_id)

    def test_core_skills_are_within_budget(self):
        for skill_id, budget in BUDGETS.items():
            path = ROOT / "skills" / skill_id / "SKILL.md"
            size = path.stat().st_size
            self.assertLessEqual(
                size, budget,
                msg=f"{skill_id} is {size} bytes, over the {budget}-byte budget",
            )

    def test_no_duplicate_or_orphan_orchestration_skill(self):
        ids = [skill["id"] for skill in self.registry["skills"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertNotIn("orchestration", ids)
        self.assertNotIn("| `orchestration` |", self.catalog)
        self.assertFalse((ROOT / "skills/orchestration/SKILL.md").exists())


if __name__ == "__main__":
    unittest.main()
