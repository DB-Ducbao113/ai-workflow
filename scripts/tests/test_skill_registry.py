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
        installed = {str(p.relative_to(ROOT)) for p in
                     (ROOT / "skills-it/skills").glob("*/SKILL.md")}
        self.assertEqual({s["path"] for s in self.registry["skills"]
                          if s["kind"] == "specialist"}, installed)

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


class RepositoryBoundaryTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="skill-boundary-")
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.config = self.root / "skills-index/REPOSITORY-BOUNDARIES.json"
        self.config.parent.mkdir()

    def declare(self, *paths):
        self.config.write_text(json.dumps({
            "schema_version": 1,
            "external_workspaces": [
                {"path": path, "reason": "Independent integration checkout"}
                for path in paths
            ],
        }))

    def file(self, relative, text="fixture"):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def test_only_explicit_workspace_is_pruned_and_ignored_skills_remain(self):
        self.declare("integrations/example/workspace")
        self.file("integrations/example/workspace/plugin/SKILL.md")
        self.file("integrations/example/workspace-backup/SKILL.md")
        self.file("skills-it/skills/local/SKILL.md")
        self.file("unknown/SKILL.md")
        self.file(".gitignore", "skills-it/skills/\n")
        self.assertEqual(validator.discover(self.root), {
            "integrations/example/workspace-backup/SKILL.md",
            "skills-it/skills/local/SKILL.md",
            "unknown/SKILL.md",
        })

    def test_missing_declaration_does_not_implicitly_skip_nested_repositories(self):
        self.file("integrations/example/workspace/.git/HEAD")
        self.file("integrations/example/workspace/plugin/SKILL.md")
        self.assertIn("integrations/example/workspace/plugin/SKILL.md",
                      validator.discover(self.root))

    def test_invalid_or_broad_boundaries_fail_closed(self):
        for path in (".", "skills", "integrations", "integrations/example",
                     "/tmp/workspace", "../workspace",
                     "integrations/../workspace", "integrations/*/workspace",
                     "integrations//example/workspace"):
            with self.subTest(path=path):
                self.declare(path)
                with self.assertRaises(ValueError):
                    validator.discover(self.root)

    def test_duplicate_or_malformed_declarations_fail_closed(self):
        self.declare("integrations/example/workspace",
                     "integrations/example/workspace")
        with self.assertRaises(ValueError):
            validator.discover(self.root)
        for data in ({"schema_version": True, "external_workspaces": []},
                     {"schema_version": 1, "external_workspaces": "all"},
                     {"schema_version": 1, "external_workspaces": [{
                         "path": "integrations/example/workspace", "reason": ""}]},
                     {"schema_version": 2, "external_workspaces": []}):
            with self.subTest(data=data):
                self.config.write_text(json.dumps(data))
                with self.assertRaises(ValueError):
                    validator.discover(self.root)

    def test_symlinked_workspace_boundary_is_rejected(self):
        self.declare("integrations/example/workspace")
        with tempfile.TemporaryDirectory() as elsewhere:
            link = self.root / "integrations/example/workspace"
            link.parent.mkdir(parents=True)
            link.symlink_to(elsewhere, target_is_directory=True)
            with self.assertRaises(ValueError):
                validator.discover(self.root)

    def test_symlinked_declaration_is_rejected(self):
        with tempfile.TemporaryDirectory() as elsewhere:
            target = Path(elsewhere) / "boundaries.json"
            target.write_text(json.dumps({"schema_version": 1, "external_workspaces": []}))
            self.config.symlink_to(target)
            with self.assertRaises(ValueError):
                validator.discover(self.root)

    def test_dangling_unregistered_retired_reference_is_not_hidden(self):
        target = self.root / "unknown/ROLE-REFERENCE.md"
        target.parent.mkdir()
        target.symlink_to("missing.md")
        registry = json.loads((ROOT / "skills-index/SKILL-REGISTRY.json").read_text())
        marketplace = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertIn("retired role inventory differs from registry",
                      validator.validate(self.root, registry, marketplace))

    def test_registered_paths_cannot_be_hidden_lexically_or_by_alias(self):
        self.declare("integrations/example/workspace")
        hidden = self.file("integrations/example/workspace/developer/SKILL.md")
        registry = json.loads((ROOT / "skills-index/SKILL-REGISTRY.json").read_text())
        marketplace = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        developer = next(s for s in registry["skills"] if s["id"] == "developer")
        for alias in (False, True):
            with self.subTest(alias=alias):
                if alias:
                    target = self.root / "skills/developer/SKILL.md"
                    target.parent.mkdir(parents=True)
                    target.symlink_to(hidden)
                    developer["path"] = "skills/developer/SKILL.md"
                else:
                    developer["path"] = hidden.relative_to(self.root).as_posix()
                issues = validator.validate(self.root, registry, marketplace)
                self.assertTrue(any("overlaps external workspace" in issue
                                    for issue in issues), issues)

    def test_case_variant_registered_paths_and_symlinks_cannot_enter_workspace(self):
        self.declare("integrations/example/workspace")
        hidden = self.file("integrations/example/workspace/developer/SKILL.md")
        variant = self.root / "INTEGRATIONS/EXAMPLE/WORKSPACE/developer/SKILL.md"
        if not variant.exists() or not variant.samefile(hidden):
            self.skipTest("Requires a case-insensitive filesystem")
        alias = self.root / "skills/developer/SKILL.md"
        alias.parent.mkdir(parents=True)
        alias.symlink_to(variant)
        for path in (variant, alias):
            with self.subTest(path=path.relative_to(self.root).as_posix()):
                with self.assertRaisesRegex(ValueError, "overlaps external workspace"):
                    validator.external_workspace_roots(
                        self.root, [path.relative_to(self.root).as_posix()],
                    )

    def test_case_distinct_directories_remain_outside_on_case_sensitive_filesystem(self):
        self.declare("integrations/example/workspace")
        self.file("integrations/example/workspace/developer/SKILL.md")
        if (self.root / "INTEGRATIONS").exists():
            self.skipTest("Requires a case-sensitive filesystem")
        distinct = self.file("INTEGRATIONS/EXAMPLE/WORKSPACE/developer/SKILL.md")
        alias = self.root / "skills/developer/SKILL.md"
        alias.parent.mkdir(parents=True)
        alias.symlink_to(distinct)
        self.assertEqual(validator.external_workspace_roots(
            self.root, [alias.relative_to(self.root).as_posix()],
        ), (Path("integrations/example/workspace"),))


if __name__ == "__main__":
    unittest.main()
