"""Pinned specialist packs: real Git objects, integrity and safe registration."""
import importlib.util
import copy
import hashlib
import json
import math
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import wave


SOURCE = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("pack_manager", SOURCE / "scripts/packs.py")
packs = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(packs)


class PackInstallTests(unittest.TestCase):
    def expected_skill_count(self, *names):
        catalog = json.loads(packs.CATALOG.read_text())
        base = 19  # Ten core roles plus nine Spec Kit tools in the isolated fixture.
        return base + sum(len(next(p["skills"] for p in catalog["packs"] if p["name"] == name)) for name in names)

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
        # This fixture copies only core roles and tools, even on expanded checkouts.
        registry = self.root / "skills-index/SKILL-REGISTRY.json"
        data = json.loads(registry.read_text())
        data["skills"] = [s for s in data["skills"] if s["kind"] != "specialist"]
        self.assertEqual(len(data["skills"]), 19)
        registry.write_text(json.dumps(data))
        marketplace = self.root / ".claude-plugin/marketplace.json"
        plugins = json.loads(marketplace.read_text())
        paths = plugins["plugins"][0]["skills"]
        paths[:] = [p for p in paths if not p.startswith("./skills-it/skills/")]
        self.assertEqual(len(paths), 19)
        marketplace.write_text(json.dumps(plugins))
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        # Git 2.56+ can start asynchronous auto-maintenance during fixture
        # fetches; it can race TemporaryDirectory cleanup on fast CI workers.
        # Disable it for this disposable repository before any fetch begins.
        subprocess.run(["git", "config", "gc.auto", "0"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "maintenance.auto", "false"], cwd=self.root, check=True)
        # A different worktree may advance a pack branch concurrently.
        # Exercise *reviewed catalog commits*, not mutable local branch tips.
        catalog = json.loads((self.root / "packs/CATALOG.json").read_text())
        for name in ("3d", "dev", "design-media", "game", "web", "ai-research", "security"):
            pinned = next(p["commit"] for p in catalog["packs"] if p["name"] == name)
            subprocess.run([
                "git", "fetch", "-q", "--no-tags", str(SOURCE),
                f"{pinned}:refs/heads/packs/{name}",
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

    def test_security_pack_installs_game_specialists_and_is_idempotent(self):
        original_core = json.loads(packs.REGISTRY.read_text())["skills"]
        self.assertEqual(packs.install("security", offline=True), 0)
        current = json.loads(packs.REGISTRY.read_text())["skills"]
        self.assertEqual(current[:19], original_core)
        self.assertEqual(len(current), 30)
        indexed = {skill["id"]: skill for skill in current[19:]}
        self.assertEqual(len(indexed), 11)
        for name in (
            "web-asset-protection", "server-authoritative-security",
            "anti-scraping-abuse", "secure-release-gate",
        ):
            skill = indexed[name]
            self.assertEqual(
                (skill["kind"], skill["owner"], skill["gate"]),
                ("specialist", "security-engineer", "4"),
            )
            base = (self.root / skill["path"]).parent
            self.assertTrue(
                (base / "../../../skills/security-engineer/references/game-web-protection.md").is_file()
            )
        pack = next(item for item in packs.catalog()["packs"] if item["name"] == "security")
        _, files = packs.pinned_manifest(pack, offline=True)
        for path, expected in files.items():
            self.assertEqual((self.root / path).read_bytes(), expected)
        paths = [self.root / path for path in files] + [packs.REGISTRY, packs.MARKETPLACE]
        before = {path: path.read_bytes() for path in paths}
        self.assertEqual(packs.install("security", offline=True), 0)
        self.assertEqual({path: path.read_bytes() for path in paths}, before)
        plugin_paths = json.loads(packs.MARKETPLACE.read_text())["plugins"][0]["skills"]
        self.assertEqual(len(plugin_paths), 30)
        self.assertEqual(len(set(plugin_paths)), 30)

    def test_security_pack_reinstall_preserves_modified_specialist(self):
        self.assertEqual(packs.install("security", offline=True), 0)
        target = self.root / "skills-it/skills/web-asset-protection/SKILL.md"
        self.assertTrue(target.is_file())
        target.write_text(target.read_text() + "\nLocal work in progress.\n")
        pack = next(item for item in packs.catalog()["packs"] if item["name"] == "security")
        _, files = packs.pinned_manifest(pack, offline=True)
        paths = [self.root / path for path in files] + [packs.REGISTRY, packs.MARKETPLACE]
        before = {path: path.read_bytes() for path in paths}
        with self.assertRaisesRegex(packs.PackError, "refusing overwrite"):
            packs.install("security", offline=True)
        self.assertEqual({path: path.read_bytes() for path in paths}, before)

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
        self.assertEqual(len(current["skills"]), self.expected_skill_count("web"))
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
        self.assertEqual(len(json.loads(packs.REGISTRY.read_text())["skills"]), self.expected_skill_count("web"))

    def test_web_adapter_rejects_changed_output(self):
        pack = next(p for p in packs.catalog()["packs"] if p["name"] == "web")
        manifest, files = packs.pinned_manifest(pack, offline=True)
        entry = next(s for s in manifest["skills"] if s["id"] == "frontend-design-system")
        files[entry["path"]] += b"unexpected change"
        with self.assertRaisesRegex(packs.PackError, "installation digest"):
            packs.installation_files(pack, manifest, files)

    def test_web_installs_verified_frontend_metadata_and_preserves_edits(self):
        self.assertEqual(packs.install("web", offline=True), 0)
        entry = next(s for s in json.loads(packs.REGISTRY.read_text())["skills"]
                     if s["id"] == "frontend-design-system")
        path = self.root / entry["path"]
        self.assertIn("owned by `ui-ux-design` (Gate 3)", path.read_text())
        path.write_text("local edit")
        with self.assertRaisesRegex(packs.PackError, "refusing overwrite"):
            packs.install("web", offline=True)
        self.assertEqual(path.read_text(), "local edit")

    def test_getdesign_reference_adapter_is_installed_and_lists_pinned_designs(self):
        self.assertEqual(packs.install("web", offline=True), 0)
        root = self.root / "skills-it/skills/getdesign-reference-workflow"
        cli = root / "scripts/getdesign_reference.py"
        self.assertTrue((root / "references/catalog.json").is_file())
        result = subprocess.run(
            [sys.executable, str(cli), "list"],
            capture_output=True, text=True, check=True,
        )
        self.assertEqual(len(result.stdout.splitlines()), 134)
        self.assertFalse((self.root / "design-references").exists())

    def test_voltagent_pack_verifies_and_selectively_installs_profiles(self):
        self.assertEqual(packs.install("ai-research", offline=True), 0)
        root = self.root / "skills-it/skills/voltagent-subagent-profiles"
        cli = root / "scripts/voltagent_agents.py"
        verify = subprocess.run(
            [sys.executable, str(cli), "verify"],
            capture_output=True, text=True, check=True,
        )
        self.assertIn("8", verify.stdout)
        target = self.root / "example-project"
        target.mkdir()
        command = [
            sys.executable, str(cli), "install", "--target", str(target),
            "--agents", "context-manager", "security-auditor",
        ]
        preview = subprocess.run(
            command + ["--dry-run"], capture_output=True, text=True, check=True,
        )
        self.assertIn("DRY-RUN", preview.stdout)
        self.assertFalse((target / ".claude").exists())
        subprocess.run(command, capture_output=True, text=True, check=True)
        names = {p.name for p in (target / ".claude/agents").iterdir()}
        self.assertEqual(
            names,
            {"aiwf-volt-context-manager.md", "aiwf-volt-security-auditor.md"},
        )

    def test_web_and_3d_install_with_unique_ids(self):
        self.assertEqual(packs.install("web", offline=True), 0)
        self.assertEqual(packs.install("3d", offline=True), 0)
        current = json.loads(packs.REGISTRY.read_text())
        ids = [item["id"] for item in current["skills"]]
        self.assertEqual(len(ids), self.expected_skill_count("web", "3d"))
        self.assertEqual(len(ids), len(set(ids)))

    def test_dev_pack_installs_archify_under_architect_gate(self):
        self.assertEqual(packs.install("dev", offline=True), 0)
        registry = json.loads(packs.REGISTRY.read_text())
        skills = {item["id"]: item for item in registry["skills"]}
        self.assertEqual(len(skills), self.expected_skill_count("dev"))
        self.assertEqual(skills["archify"]["owner"], "solution-architect")
        self.assertEqual(skills["archify"]["gate"], "2")
        self.assertTrue((self.root / "skills-it/skills/archify/SKILL.md").is_file())
        self.assertTrue((self.root / "skills-it/skills/archify/scripts/bootstrap_archify.py").is_file())
        self.assertEqual(skills["karpathy-guidelines"]["owner"], "developer")
        self.assertEqual(skills["karpathy-guidelines"]["gate"], "5")
        self.assertTrue((self.root / "skills-it/skills/karpathy-guidelines/references/upstream-SKILL.md").is_file())
        self.assertEqual(packs.install("dev", offline=True), 0)
        self.assertEqual(
            len(json.loads(packs.REGISTRY.read_text())["skills"]),
            self.expected_skill_count("dev"),
        )

    def test_design_media_pack_imports_fframes_with_source_attribution(self):
        self.assertEqual(packs.install("design-media", offline=True), 0)
        registry = json.loads(packs.REGISTRY.read_text())
        skills = {item["id"]: item for item in registry["skills"]}
        self.assertEqual(len(skills), self.expected_skill_count("design-media"))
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
        self.assertEqual(len(json.loads(packs.REGISTRY.read_text())["skills"]), self.expected_skill_count("design-media"))

    def test_game_pack_installs_source_pinned_game_design_and_real_3d_skills(self):
        self.assertEqual(packs.install("game", offline=True), 0)
        data = json.loads(packs.REGISTRY.read_text())
        skills = {s["id"]: s for s in data["skills"]}
        self.assertEqual(len(skills), self.expected_skill_count("game"))
        self.assertEqual((skills["game-design-director"]["owner"],
                          skills["game-design-director"]["gate"]), ("business-analyst", "1"))
        self.assertEqual((skills["game-3d-card-system"]["owner"],
                          skills["game-3d-card-system"]["gate"]), ("developer", "5"))
        self.assertEqual((skills["game-manual-playtest"]["owner"],
                          skills["game-manual-playtest"]["gate"]), ("qa-tester", "7"))
        self.assertEqual(skills["game-3d-card-system"]["requires"],
                         ["game-3d-asset-production", "game-state-rules-engine"])
        game = self.root / "skills-it/skills"
        self.assertIn("real card depth", (game / "game-3d-card-system/SKILL.md").read_text().lower())
        self.assertIn("immediately", (game / "game-camera-input/SKILL.md").read_text().lower())
        self.assertIn("complete", (game / "game-manual-playtest/SKILL.md").read_text().lower())
        catalog = json.loads((game / "game-design-director/references/SOURCE-CATALOG.json").read_text())
        self.assertEqual(len(catalog["references"]), 30)
        for entry in catalog["references"]:
            original = (self.root / entry["stored"]).read_bytes()
            self.assertEqual(hashlib.sha256(original).hexdigest(), entry["source_sha256"])
            self.assertNotIn("/SKILL.md", entry["stored"])
        self.assertTrue((game / "game-threejs-runtime/references/LICENSE-ags.txt").is_file())
        self.assertTrue((game / "game-threejs-runtime/references/NOTICE-ags.txt").is_file())
        self.assertEqual(packs.install("game", offline=True), 0)
        self.assertEqual(len(json.loads(packs.REGISTRY.read_text())["skills"]),
                         self.expected_skill_count("game"))

    def test_game_pack_does_not_overwrite_a_modified_card_skill(self):
        self.assertEqual(packs.install("game", offline=True), 0)
        card = self.root / "skills-it/skills/game-3d-card-system/SKILL.md"
        card.write_text(card.read_text() + "\nLocal modifications must be retained.\n")
        with self.assertRaisesRegex(packs.PackError, "Existing file differs"):
            packs.install("game", offline=True)
        self.assertIn("Local modifications must be retained.", card.read_text())

    def test_both_domain_packs_install_without_duplicate_skills(self):
        self.assertEqual(packs.install("dev", offline=True), 0)
        self.assertEqual(packs.install("design-media", offline=True), 0)
        registry = json.loads(packs.REGISTRY.read_text())
        ids = [item["id"] for item in registry["skills"]]
        self.assertEqual(len(ids), self.expected_skill_count("dev", "design-media"))
        self.assertEqual(len(ids), len(set(ids)))

    def test_voice_casting_requires_audio_review_rights_and_approval(self):
        self.assertEqual(packs.install("design-media", offline=True), 0)
        base = self.root / "skills-it/skills/voice-casting-direction"
        self.assertTrue((base / "references/voice-catalog.json").is_file())
        self.assertIn("do not assume", (base / "references/VOICE-AUDITION.md").read_text().lower())
        path = base / "scripts/voice_cast.py"
        spec = importlib.util.spec_from_file_location("voice_cast_tested", path)
        voice = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(voice)
        self.assertGreaterEqual(len(voice.catalog()), 15)
        plan = voice.original_project()
        voice.lint(plan)
        initial = voice.review(plan, self.root)
        self.assertFalse(initial["casting_pass"])
        self.assertEqual(initial["auditions"]["VO1"]["status"], "NOT_RUN")
        self.assertEqual(initial["selections"]["narrator"]["status"], "BLOCKED")
        dest = self.root / "casting"
        self.assertEqual(voice.main(["init", "--out", str(dest)]), 0)
        self.assertEqual(voice.main(["init", "--out", str(dest)]), 1)
        self.assertTrue((dest / "voice-casting.json").is_file())
        self.assertEqual(voice.main([
            "lint", "--project", str(dest / "voice-casting.json")
        ]), 0)
        self.assertEqual(voice.main([
            "verify", "--project", str(dest / "voice-casting.json")
        ]), 1)

        # Synthetic tone proves structural WAV handling only; these metadata
        # fixtures DO NOT establish a naturally spoken or legally licensed voice.
        audio = self.root / "synthetic-unit-tone.wav"
        with wave.open(str(audio), "wb") as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(16000)
            f.writeframes(b"".join(
                struct.pack("<h", int(5200 * math.sin(2 * math.pi * 330 * i / 16000)))
                for i in range(32000)
            ))
        stats = voice.wav_stats(audio)
        self.assertEqual(stats["rate"], 16000)
        self.assertAlmostEqual(stats["duration_seconds"], 2.0)
        digest = hashlib.sha256(audio.read_bytes()).hexdigest()
        for cid, rid in (("VO1", "narrator"), ("VO3", "character")):
            matching_role = next(x for x in plan["roles"] if x["id"] == rid)
            plan["auditions"].append({
                "candidate_id": cid, "audio_file": audio.name, "sha256": digest,
                "listened": True, "reviewer": "fixture reviewer",
                "notes": "This is a synthetic sine tone for checking software gates; not a human voice review.",
                "scores": {k: 5 for k in voice.WEIGHTS},
                "script_text": matching_role["script"],
            })
            candidate = next(x for x in plan["candidates"] if x["id"] == cid)
            candidate["rights"] = {
                "status": "VERIFIED", "scope": "internal-preview",
                "evidence_file": "rights.txt",
            }
            plan["selections"].append({
                "role_id": rid, "candidate_id": cid, "user_approved": True,
                "approval_evidence_file": "approval.txt",
            })
        plan["release_use"] = "internal-preview"
        (self.root / "rights.txt").write_text(
            "Unit test fictional rights fixture only, not a genuine provider license or commercial permission."
        )
        (self.root / "approval.txt").write_text(
            "Unit test fictional approval fixture only, not actual client creative acceptance."
        )
        self.assertTrue(voice.review(plan, self.root)["casting_pass"])
        invalid = copy.deepcopy(plan)
        invalid["candidates"][0]["rights"]["status"] = "UNVERIFIED"
        self.assertFalse(voice.review(invalid, self.root)["casting_pass"])
        invalid = copy.deepcopy(plan)
        invalid["auditions"][0]["sha256"] = "f" * 64
        self.assertEqual(voice.review(invalid, self.root)["auditions"]["VO1"]["status"], "FAIL")
        invalid = copy.deepcopy(plan)
        invalid["auditions"][0]["scores"]["tone_accuracy"] = 2
        self.assertEqual(voice.review(invalid, self.root)["auditions"]["VO1"]["status"], "FAIL")
        invalid = copy.deepcopy(plan)
        invalid["auditions"][0]["listened"] = False
        self.assertFalse(voice.review(invalid, self.root)["casting_pass"])
        invalid = copy.deepcopy(plan)
        invalid["auditions"][0]["audio_file"] = "../outside.wav"
        self.assertEqual(voice.review(invalid, self.root)["auditions"]["VO1"]["status"], "FAIL")
        invalid = copy.deepcopy(plan)
        invalid["candidates"][0]["voice_id"] = "nonexistent-voice"
        with self.assertRaisesRegex(ValueError, "not in documented catalog"):
            voice.lint(invalid)
        invalid = copy.deepcopy(plan)
        invalid["candidates"][0]["voice_origin"] = "custom-consented"
        with self.assertRaisesRegex(ValueError, "provider-authorized consent"):
            voice.lint(invalid)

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
