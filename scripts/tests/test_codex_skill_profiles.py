"""Native skill profiles change discovery without moving sources or other settings."""
import importlib.util
import json
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/configure-codex-skills.py"


class CodexSkillProfileTests(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name)
        self.skills = self.root / "installed"
        self.skills.mkdir()
        for name in ("developer", "game-kit", "speckit-plan", "orchestration", "user-extra"):
            path = self.skills / name / "SKILL.md"
            path.parent.mkdir()
            path.write_text(f"---\nname: {name}\ndescription: Local test source\n---\n")
        self.registry = self.root / "registry.json"
        self.registry.write_text(json.dumps({"skills": [
            {"id": "developer", "kind": "core"},
            {"id": "game-kit", "kind": "specialist"},
            {"id": "speckit-plan", "kind": "tool"},
        ]}))
        self.config = self.root / "codex" / "config.toml"
        self.config.parent.mkdir()
        self.original = b'# private user settings\r\nmodel = "keep-model"\r\nsecret = "DO-NOT-PRINT"\r\n'
        self.config.write_bytes(self.original)
        self.config.chmod(0o640)
        self.backups = self.root / "private-backups"

    def helper(self):
        spec = importlib.util.spec_from_file_location("codex_skill_profiles", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        return module

    def plan(self, helper):
        return helper.build_plan(self.config, [self.skills], self.registry)

    def test_cli_plan_is_read_only_and_does_not_print_values(self):
        result = subprocess.run([sys.executable, str(SCRIPT), "plan", "--config", str(self.config),
                                 "--skills-root", str(self.skills), "--registry", str(self.registry)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        receipt = json.loads(result.stdout)
        self.assertEqual(receipt["disabled_count"], 3)
        self.assertNotIn("DO-NOT-PRINT", result.stdout + result.stderr)
        self.assertEqual(self.config.read_bytes(), self.original)
        self.assertFalse(self.backups.exists())

    def test_apply_preserves_core_unknown_sources_and_nonmanaged_bytes(self):
        helper = self.helper()
        source_bytes = {str(p): p.read_bytes() for p in self.skills.glob("*/SKILL.md")}
        plan = self.plan(helper)
        self.assertEqual(plan.summary["unknown_preserved"], ["user-extra"])
        result = helper.apply_profile(plan, self.backups)
        self.assertTrue(result["changed"])
        self.assertTrue(self.config.read_bytes().startswith(self.original))
        data = tomllib.loads(self.config.read_text())
        paths = {Path(row["path"]).parent.name for row in data["skills"]["config"]}
        self.assertEqual(paths, {"game-kit", "speckit-plan", "orchestration"})
        self.assertTrue(all(row["enabled"] is False for row in data["skills"]["config"]))
        self.assertEqual(data["model"], "keep-model")
        self.assertEqual(data["secret"], "DO-NOT-PRINT")
        self.assertEqual({str(p): p.read_bytes() for p in self.skills.glob("*/SKILL.md")}, source_bytes)
        self.assertNotIn("DO-NOT-PRINT", json.dumps(result))

    def test_apply_is_idempotent_without_another_backup(self):
        helper = self.helper()
        helper.apply_profile(self.plan(helper), self.backups)
        once = self.config.read_bytes()
        snapshots = set(self.backups.iterdir())
        result = helper.apply_profile(self.plan(helper), self.backups)
        self.assertFalse(result["changed"])
        self.assertEqual(self.config.read_bytes(), once)
        self.assertEqual(set(self.backups.iterdir()), snapshots)

    def test_round_trip_restores_exact_bytes_and_mode_from_private_backup(self):
        helper = self.helper()
        result = helper.apply_profile(self.plan(helper), self.backups)
        receipt = Path(result["receipt"])
        data = json.loads(receipt.read_text())
        self.assertEqual(stat.S_IMODE(receipt.parent.stat().st_mode), 0o700)
        self.assertEqual(stat.S_IMODE(receipt.stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE((receipt.parent / "original.toml").stat().st_mode), 0o600)
        self.assertNotIn("DO-NOT-PRINT", receipt.read_text())
        self.assertTrue(data["original_exists"])
        restored = helper.restore_profile(receipt, self.config)
        self.assertTrue(restored["changed"])
        self.assertEqual(self.config.read_bytes(), self.original)
        self.assertEqual(stat.S_IMODE(self.config.stat().st_mode), 0o640)

    def test_apply_rejects_changed_preflight_without_writing(self):
        helper = self.helper()
        plan = self.plan(helper)
        changed = self.original + b'# later user edit\n'
        self.config.write_bytes(changed)
        with self.assertRaisesRegex(helper.ProfileError, "CONFLICT"):
            helper.apply_profile(plan, self.backups)
        self.assertEqual(self.config.read_bytes(), changed)
        self.assertFalse(self.backups.exists())

    def test_restore_refuses_later_user_edit(self):
        helper = self.helper()
        result = helper.apply_profile(self.plan(helper), self.backups)
        changed = self.config.read_bytes() + b'# keep this new setting\n'
        self.config.write_bytes(changed)
        with self.assertRaisesRegex(helper.ProfileError, "CONFLICT"):
            helper.restore_profile(Path(result["receipt"]), self.config)
        self.assertEqual(self.config.read_bytes(), changed)

    def test_restore_refuses_corrupt_backup(self):
        helper = self.helper()
        result = helper.apply_profile(self.plan(helper), self.backups)
        current = self.config.read_bytes()
        receipt = Path(result["receipt"])
        (receipt.parent / "original.toml").write_bytes(b'corrupted = true\n')
        with self.assertRaisesRegex(helper.ProfileError, "INTEGRITY"):
            helper.restore_profile(receipt, self.config)
        self.assertEqual(self.config.read_bytes(), current)

    def test_manual_optional_and_core_choices_are_preserved(self):
        helper = self.helper()
        manual = self.original + (f'\n[[skills.config]]\npath = {json.dumps(str(self.skills / "game-kit/SKILL.md"))}\nenabled = true\n'
                                  f'\n[[skills.config]]\npath = {json.dumps(str(self.skills / "developer/SKILL.md"))}\nenabled = false\n').encode()
        self.config.write_bytes(manual)
        plan = self.plan(helper)
        self.assertIn("game-kit", plan.summary["manual_preserved"])
        helper.apply_profile(plan, self.backups)
        self.assertTrue(self.config.read_bytes().startswith(manual))
        rows = tomllib.loads(self.config.read_text())["skills"]["config"]
        values = {Path(row["path"]).parent.name: row["enabled"] for row in rows}
        self.assertTrue(values["game-kit"])
        self.assertFalse(values["developer"])
        self.assertEqual(len(rows), 4)

    def test_manual_source_alias_is_not_overridden(self):
        helper = self.helper()
        alias = self.root / "game-alias"
        alias.symlink_to(self.skills / "game-kit", target_is_directory=True)
        self.config.write_bytes(self.original + (f'\n[[skills.config]]\npath = {json.dumps(str(alias / "SKILL.md"))}\nenabled = true\n').encode())
        plan = self.plan(helper)
        self.assertIn("game-kit", plan.summary["manual_preserved"])
        self.assertEqual(plan.summary["disabled_count"], 2)

    def test_symlinked_config_is_rejected(self):
        helper = self.helper()
        actual = self.root / "actual.toml"
        self.config.rename(actual)
        self.config.symlink_to(actual)
        with self.assertRaisesRegex(helper.ProfileError, "SCOPE"):
            self.plan(helper)
        self.assertEqual(actual.read_bytes(), self.original)

    def test_invalid_toml_error_contains_no_config_value(self):
        helper = self.helper()
        self.config.write_text('secret = "DO-NOT-PRINT\n')
        with self.assertRaises(helper.ProfileError) as raised:
            self.plan(helper)
        self.assertNotIn("DO-NOT-PRINT", str(raised.exception))
        self.assertIn("TOML", str(raised.exception))

    def test_duplicate_owned_markers_are_rejected(self):
        helper = self.helper()
        self.config.write_bytes(self.original + (helper.BEGIN + '\n' + helper.BEGIN + '\n' + helper.END + '\n').encode())
        before = self.config.read_bytes()
        with self.assertRaisesRegex(helper.ProfileError, "MARKER"):
            self.plan(helper)
        self.assertEqual(self.config.read_bytes(), before)

    def test_marker_lines_inside_multiline_string_do_not_change_semantics(self):
        helper = self.helper()
        sample = ('description = """\n' + helper.BEGIN + '\n[[skills.config]]\npath = ' +
                  json.dumps(str(self.skills / "game-kit/SKILL.md")) + '\nenabled = false\n' +
                  helper.END + '\n"""\n').encode()
        self.config.write_bytes(sample)
        with self.assertRaisesRegex(helper.ProfileError, "SEMANTIC|MARKER"):
            self.plan(helper)
        self.assertEqual(self.config.read_bytes(), sample)

    def test_backup_root_cannot_be_inside_repository(self):
        helper = self.helper()
        with patch.object(helper, "ROOT", self.root):
            with self.assertRaisesRegex(helper.ProfileError, "SCOPE"):
                helper.apply_profile(self.plan(helper), self.root / "project-backups")
        self.assertEqual(self.config.read_bytes(), self.original)

    def test_restore_target_mismatch_is_rejected(self):
        helper = self.helper()
        result = helper.apply_profile(self.plan(helper), self.backups)
        elsewhere = self.root / "another.toml"
        elsewhere.write_bytes(self.original)
        with self.assertRaisesRegex(helper.ProfileError, "TARGET"):
            helper.restore_profile(Path(result["receipt"]), elsewhere)
        self.assertEqual(elsewhere.read_bytes(), self.original)

    def test_backup_root_cannot_enter_another_repo_through_parent_alias(self):
        helper = self.helper()
        project = self.root / "other-project"
        (project / ".git").mkdir(parents=True)
        (project / "nested").mkdir()
        alias = self.root / "alias"
        alias.symlink_to(project / "nested", target_is_directory=True)
        with self.assertRaisesRegex(helper.ProfileError, "SCOPE"):
            helper.apply_profile(self.plan(helper), alias / "backups")
        self.assertEqual(self.config.read_bytes(), self.original)

    def test_absent_config_is_removed_only_by_verified_restore(self):
        helper = self.helper()
        self.config.unlink()
        result = helper.apply_profile(self.plan(helper), self.backups)
        self.assertTrue(self.config.is_file())
        helper.restore_profile(Path(result["receipt"]), self.config)
        self.assertFalse(self.config.exists())

    def test_system_skill_root_is_out_of_scope(self):
        helper = self.helper()
        system = self.root / ".system"
        system.mkdir()
        with self.assertRaisesRegex(helper.ProfileError, "SCOPE"):
            helper.build_plan(self.config, [system], self.registry)

    def test_known_folder_with_different_skill_identity_stays_unknown(self):
        helper = self.helper()
        (self.skills / "game-kit/SKILL.md").write_text('---\nname: personal-skill\ndescription: Private local skill\n---\n')
        plan = self.plan(helper)
        self.assertEqual(plan.summary["disabled_count"], 2)
        self.assertIn("game-kit", plan.summary["unknown_preserved"])

    def test_quoted_registered_names_are_identified(self):
        helper = self.helper()
        for name in ('"speckit-plan"', "'speckit-plan'"):
            with self.subTest(name=name):
                (self.skills / "speckit-plan/SKILL.md").write_text(f'---\nname: {name}\ndescription: Fixture tool\n---\n')
                self.assertEqual(self.plan(helper).summary["disabled_count"], 3)

    def test_cli_expected_fingerprint_refuses_stale_plan(self):
        helper = self.helper()
        fingerprint = self.plan(helper).summary["input_fingerprint"]
        changed = self.original + b'# new owner change\n'
        self.config.write_bytes(changed)
        result = subprocess.run([sys.executable, str(SCRIPT), "apply", "--config", str(self.config),
                                 "--skills-root", str(self.skills), "--registry", str(self.registry),
                                 "--backup-root", str(self.backups), "--expected-fingerprint", fingerprint],
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("CONFLICT", result.stderr)
        self.assertNotIn("DO-NOT-PRINT", result.stdout + result.stderr)
        self.assertEqual(self.config.read_bytes(), changed)


if __name__ == "__main__":
    unittest.main()
