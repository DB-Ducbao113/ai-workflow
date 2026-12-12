"""Pinned specialist packs: real Git objects, integrity and safe registration."""
import importlib.util
import copy
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import wave


SOURCE = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("pack_manager", SOURCE / "scripts/packs.py")
packs = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(packs)


class PackInstallTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="aco-pack-install-")
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        for path in (
            "skills", "skills-it/.github/skills", ".claude-plugin",
            "skills-index", "packs",
        ):
            shutil.copytree(SOURCE / path, self.root / path)
        for path in (
            "workflow/MASTER-WORKFLOW.md", "workflow/UNIFIED-SKILLS.md",
            "scripts/validate-skill-registry.py",
        ):
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(SOURCE / path, target)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        # Git 2.56+ can start asynchronous auto-maintenance during fixture
        # fetches; it can race TemporaryDirectory cleanup on fast CI workers.
        # Disable it for this disposable repository before any fetch begins.
        subprocess.run(["git", "config", "gc.auto", "0"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "maintenance.auto", "false"], cwd=self.root, check=True)
        subprocess.run([
            "git", "fetch", "-q", "--no-tags", str(SOURCE),
            "refs/heads/packs/3d:refs/heads/packs/3d",
        ], cwd=self.root, check=True)
        subprocess.run([
            "git", "fetch", "-q", "--no-tags", str(SOURCE),
            "refs/heads/packs/dev:refs/heads/packs/dev",
        ], cwd=self.root, check=True)
        subprocess.run([
            "git", "fetch", "-q", "--no-tags", str(SOURCE),
            "refs/heads/packs/design-media:refs/heads/packs/design-media",
        ], cwd=self.root, check=True)
        subprocess.run([
            "git", "fetch", "-q", "--no-tags", str(SOURCE),
            "refs/heads/packs/web:refs/heads/packs/web",
        ], cwd=self.root, check=True)
        original = {
            key: getattr(packs, key)
            for key in ("ROOT", "CATALOG", "REGISTRY", "MARKETPLACE")
        }
        self.addCleanup(lambda: [setattr(packs, key, value) for key, value in original.items()])
        packs.ROOT = self.root
        packs.CATALOG = self.root / "packs/CATALOG.json"
        packs.REGISTRY = self.root / "skills-index/SKILL-REGISTRY.json"
        packs.MARKETPLACE = self.root / ".claude-plugin/marketplace.json"

    def test_pack_3d_install_is_verified_and_registered(self):
        self.assertEqual(packs.install("3d", offline=True), 0)
        current = json.loads(packs.REGISTRY.read_text())
        self.assertEqual(len(current["skills"]), 27)
        self.assertTrue((self.root / "skills-it/skills/3d-character-artist/SKILL.md").exists())
        gis = next(x for x in current["skills"] if x["id"] == "blendergis-geospatial")
        self.assertEqual((gis["owner"], gis["gate"]), ("developer", "5"))
        info = (self.root / "skills-it/skills/blendergis-geospatial/references/SOURCE.md").read_text()
        self.assertIn("GNU GPL v3", info)
        self.assertFalse((self.root / "skills-it/skills/blendergis-geospatial/operators").exists())
        self.assertEqual(packs.install("3d", offline=True), 0)
        self.assertEqual(len(json.loads(packs.REGISTRY.read_text())["skills"]), 27)
        previs = self.root / "skills-it/skills/blender-previs-storyboard"
        self.assertTrue((previs / "scripts/bx_previs.py").is_file())
        self.assertTrue((previs / "scripts/smoke_previs.py").is_file())
        self.assertEqual(next(s for s in current["skills"] if s["id"] == "blender-previs-storyboard")["owner"], "developer")
        self.assertFalse((previs / "scripts/__pycache__").exists())

    def test_scrolltide_web_pack_install_and_restricted_source_excluded(self):
        self.assertEqual(packs.install("web", offline=True), 0)
        current = json.loads(packs.REGISTRY.read_text())
        self.assertEqual(len(current["skills"]), 29)
        skill = next(x for x in current["skills"] if x["id"] == "scrolltide-ai-studio")
        self.assertEqual((skill["owner"], skill["gate"]), ("ui-ux-design", "3"))
        base = self.root / "skills-it/skills/scrolltide-ai-studio"
        self.assertTrue((base / "scripts/scrollshot.mjs").is_file())
        self.assertTrue((base / "references/patterns/drawn.md").is_file())
        self.assertTrue((base / "references/library-index.md").is_file())
        self.assertFalse((base / "references/library/naiade.md").exists())
        self.assertFalse((base / "library/naiade.md").exists())
        terms = (base / "references/upstream-LICENSE.txt").read_text()
        self.assertIn("may not resell, redistribute", terms)
        self.assertEqual(packs.install("web", offline=True), 0)
        self.assertEqual(len(json.loads(packs.REGISTRY.read_text())["skills"]), 29)

    def test_web_and_3d_install_with_unique_ids(self):
        self.assertEqual(packs.install("web", offline=True), 0)
        self.assertEqual(packs.install("3d", offline=True), 0)
        current = json.loads(packs.REGISTRY.read_text())
        ids = [item["id"] for item in current["skills"]]
        self.assertEqual(len(ids), 37)
        self.assertEqual(len(ids), len(set(ids)))

    def test_dev_pack_installs_archify_under_architect_gate(self):
        self.assertEqual(packs.install("dev", offline=True), 0)
        registry = json.loads(packs.REGISTRY.read_text())
        skills = {item["id"]: item for item in registry["skills"]}
        self.assertEqual(len(skills), 23)
        self.assertEqual(skills["archify"]["owner"], "solution-architect")
        self.assertEqual(skills["archify"]["gate"], "2")
        self.assertTrue((self.root / "skills-it/skills/archify/SKILL.md").is_file())
        self.assertTrue((self.root / "skills-it/skills/archify/scripts/bootstrap_archify.py").is_file())
        self.assertEqual(skills["karpathy-guidelines"]["owner"], "developer")
        self.assertEqual(skills["karpathy-guidelines"]["gate"], "5")
        self.assertTrue((self.root / "skills-it/skills/karpathy-guidelines/references/upstream-SKILL.md").is_file())
        self.assertEqual(packs.install("dev", offline=True), 0)
        self.assertEqual(len(json.loads(packs.REGISTRY.read_text())["skills"]), 23)

    def test_design_media_pack_imports_fframes_with_source_attribution(self):
        self.assertEqual(packs.install("design-media", offline=True), 0)
        registry = json.loads(packs.REGISTRY.read_text())
        skills = {item["id"]: item for item in registry["skills"]}
        self.assertEqual(len(skills), 26)
        self.assertEqual(skills["fframes-video"]["owner"], "ui-ux-design")
        self.assertEqual(skills["fframes-video"]["gate"], "3")
        refs = self.root / "skills-it/skills/fframes-video/references"
        self.assertTrue((refs / "api.md").is_file())
        self.assertTrue((refs / "audio.md").is_file())
        self.assertIn("MIT License", (refs / "upstream-LICENSE.txt").read_text())
        self.assertIn("dmtrKovalenko/fframes", (refs / "SOURCE.md").read_text())
        for name in ("shot-director", "storyboard-animatic", "director-performance", "film-postproduction"):
            self.assertEqual((skills[name]["owner"], skills[name]["gate"]), ("ui-ux-design", "3"))
            base = self.root / "skills-it/skills" / name
            self.assertTrue((base / "SKILL.md").is_file())
            self.assertIn("MIT", (base / "references/SOURCE.md").read_text())
        self.assertTrue((self.root / "skills-it/skills/shot-director/references/moves.md").is_file())
        self.assertIn("Planned skills", (self.root / "skills-it/skills/film-postproduction/references/editing-roadmap.md").read_text())
        self.assertIn("never represented as a final film", (self.root / "skills-it/skills/storyboard-animatic/SKILL.md").read_text())
        self.assertEqual(packs.install("design-media", offline=True), 0)
        self.assertEqual(len(json.loads(packs.REGISTRY.read_text())["skills"]), 26)

    def test_both_domain_packs_install_without_duplicate_skills(self):
        self.assertEqual(packs.install("dev", offline=True), 0)
        self.assertEqual(packs.install("design-media", offline=True), 0)
        registry = json.loads(packs.REGISTRY.read_text())
        ids = [item["id"] for item in registry["skills"]]
        self.assertEqual(len(ids), 30)
        self.assertEqual(len(ids), len(set(ids)))

    def test_full_video_pipeline_contract_and_source_install(self):
        self.assertEqual(packs.install("design-media", offline=True), 0)
        registry = json.loads(packs.REGISTRY.read_text())
        new = next(s for s in registry["skills"] if s["id"] == "video-production-pipeline")
        self.assertEqual((new["owner"], new["gate"]), ("ui-ux-design", "3"))
        path = self.root / "skills-it/skills/video-production-pipeline"
        self.assertIn("picture lock", (path / "SKILL.md").read_text().lower())
        self.assertTrue((path / "references/research-sources.md").is_file())
        module_path = path / "scripts/video_pipeline.py"
        spec = importlib.util.spec_from_file_location("video_reference", module_path)
        pipeline = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(pipeline)
        plan = pipeline.sample_project()
        self.assertEqual(pipeline.validate(plan), 144)
        self.assertEqual(len(plan["shots"]), 3)
        self.assertEqual(pipeline.captions(plan).count("-->"), 3)
        cases = []
        for key, value in (
            ("frames", 0),
            ("start_frame", 4),
            ("style", "unknown"),
            ("camera", ""),
            ("id", "SH010"),
        ):
            changed = copy.deepcopy(plan)
            changed["shots"][1][key] = value
            cases.append(changed)
        changed = copy.deepcopy(plan)
        changed["assets"][0]["rights"] = "unknown"
        cases.append(changed)
        changed = copy.deepcopy(plan)
        changed["delivery"]["fps"] = 60
        cases.append(changed)
        changed = copy.deepcopy(plan)
        changed["brief"]["approval"] = ""
        cases.append(changed)
        changed = copy.deepcopy(plan)
        changed["shots"].pop()
        cases.append(changed)
        for broken in cases:
            with self.subTest(broken=broken):
                with self.assertRaises(ValueError):
                    pipeline.validate(broken)
        project_dir = self.root / "video-demo-test"
        pipeline.create_demo(project_dir)
        self.assertTrue((project_dir / "project.json").is_file())
        with self.assertRaisesRegex(ValueError, "overwrite"):
            pipeline.create_demo(project_dir)
        audio = self.root / "demo-score.wav"
        pipeline.make_score(audio, 144, 24, 48000)
        with wave.open(str(audio)) as f:
            self.assertEqual(f.getnframes(), 6 * 48000)
            self.assertEqual((f.getnchannels(), f.getframerate()), (2, 48000))

    def test_fframes_source_guidance_preserves_qa_requirements(self):
        self.assertEqual(packs.install("design-media", offline=True), 0)
        source = (self.root / "skills-it/skills/fframes-video/SKILL.md").read_text()
        self.assertIn("do not replace", source.lower())
        self.assertIn("never replace required real device", source.lower())
        self.assertIn("core QA gate", source)
        self.assertIn("NOT_RUN", source)
        self.assertIn("Rust/Cargo", source)

    def test_karpathy_guidance_limits_scope_and_requires_verification(self):
        self.assertEqual(packs.install("dev", offline=True), 0)
        source = (self.root / "skills-it/skills/karpathy-guidelines/SKILL.md").read_text()
        for required in (
            "Understand before writing",
            "Solve the required problem",
            "Change only authorized scope",
            "Measure completion",
            "independent verification",
            "cannot self-approve",
        ):
            self.assertIn(required, source)
        self.assertIn("do not treat a refactoring opportunity as permission", source.lower())

    def test_pack_never_overwrites_different_existing_file(self):
        target = self.root / "skills-it/skills/3d-scene-qa/SKILL.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("local work in progress\n")
        before = packs.REGISTRY.read_bytes()
        with self.assertRaisesRegex(packs.PackError, "refusing overwrite"):
            packs.install("3d", offline=True)
        self.assertEqual(before, packs.REGISTRY.read_bytes())
        self.assertEqual(target.read_text(), "local work in progress\n")

    def test_wrong_catalog_revision_is_rejected(self):
        catalog = json.loads(packs.CATALOG.read_text())
        next(item for item in catalog["packs"] if item["name"] == "3d")["commit"] = "0" * 40
        packs.CATALOG.write_text(json.dumps(catalog))
        with self.assertRaisesRegex(packs.PackError, "does not match its catalog pin"):
            packs.install("3d", offline=True)


if __name__ == "__main__":
    unittest.main()
