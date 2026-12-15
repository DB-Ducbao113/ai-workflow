"""VoltAgent integration: pinned inputs, bounded tool policy and safe deployment."""

import importlib.util
from pathlib import Path
import shutil
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("voltagent_agents", ROOT / "scripts/voltagent_agents.py")
agents = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(agents)


class VoltAgentAdapterTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="aiwf-voltagent-")
        self.addCleanup(temp.cleanup)
        self.target = Path(temp.name)

    def test_all_eight_profiles_are_pinned_and_namespaced(self):
        manifest = agents.verify()
        self.assertEqual(len(manifest["agents"]), 8)
        self.assertEqual(len({x["id"] for x in manifest["agents"]}), 8)
        self.assertTrue(all(x["profile_path"].startswith(".claude/agents/aiwf-volt-") for x in manifest["agents"]))
        self.assertEqual({x["mode"] for x in manifest["agents"]}, {"read", "write"})

    def test_install_dry_run_does_not_write(self):
        actions = agents.install(self.target, ["context-manager"], dry_run=True)
        self.assertIn("DRY-RUN", actions[0])
        self.assertFalse((self.target / ".claude").exists())

    def test_install_selected_and_reinstall_without_changes(self):
        expected = ROOT / ".claude/agents/aiwf-volt-flutter-expert.md"
        result = agents.install(self.target, ["flutter-expert"])
        self.assertIn("INSTALLED", result[0])
        self.assertEqual((self.target / ".claude/agents/aiwf-volt-flutter-expert.md").read_bytes(),
                         expected.read_bytes())
        self.assertIn("UNCHANGED", agents.install(self.target, ["flutter-expert"])[0])
        self.assertFalse((self.target / ".claude/agents/aiwf-volt-network-engineer.md").exists())

    def test_conflict_is_rejected_before_any_other_write(self):
        existing = self.target / ".claude/agents/aiwf-volt-context-manager.md"
        existing.parent.mkdir(parents=True)
        existing.write_text("custom override", encoding="utf-8")
        with self.assertRaisesRegex(agents.ValidationError, "overwrite"):
            agents.install(self.target, ["network-engineer", "context-manager"])
        self.assertEqual(existing.read_text(encoding="utf-8"), "custom override")
        self.assertFalse((existing.parent / "aiwf-volt-network-engineer.md").exists())

    def test_symlinked_agent_directory_is_rejected(self):
        (self.target / ".claude").mkdir()
        (self.target / ".claude/agents").symlink_to(self.target, target_is_directory=True)
        with self.assertRaisesRegex(agents.ValidationError, "Unsafe destination"):
            agents.install(self.target, ["context-manager"])

    def test_modified_vendor_source_fails_integrity(self):
        fake = self.target / "fixture"
        fake.mkdir()
        source_manifest = agents.verify()
        for item in source_manifest["agents"]:
            for path in (item["vendored_path"], item["profile_path"]):
                dest = fake / path
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / path, dest)
        for path in ("vendor/voltagent-subagents/LICENSE", agents.MANIFEST):
            dest = fake / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / path, dest)
        self.assertEqual(len(agents.verify(fake)["agents"]), 8)
        source = fake / source_manifest["agents"][0]["vendored_path"]
        source.write_text("modified upstream prompt", encoding="utf-8")
        with self.assertRaisesRegex(agents.ValidationError, "Source hash mismatch"):
            agents.verify(fake)


if __name__ == "__main__":
    unittest.main()
