"""Real-file negative controls for the OS release readiness verifier."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/verify-os-release.py"
spec = importlib.util.spec_from_file_location("aco_release", SCRIPT)
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)


class ReleaseReadinessTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        (self.root / "docs").mkdir()
        (self.root / "docs/EVALS.md").write_text(
            "| 3.6.4 | 2026-12-11 | " + " | ".join(["PASS"] * 15) + " | reviewed run |\n"
        )
        task = self.root / "tasks" / "release"
        task.mkdir(parents=True)
        (task / "loop-plan.json").write_text(json.dumps({"nodes": [
            {"id": name} for name in sorted(release.REQUIRED_RELEASE_GATES | {"closure"})]
        }))
        (task / "loop-state.json").write_text(json.dumps({"nodes": {
            name: {"state": "PASS", "gate_verification": {"gate": name}}
            if name in {"gate-0", "gate-7"} else {"state": "PENDING"}
            for name in release.REQUIRED_RELEASE_GATES | {"closure"}
        }}))
        self.manifest = {
            "schema_version": 1, "os_version": "3.6.4", "host": "test host",
            "source_revision": "a" * 40, "release_task": "tasks/release",
            "artifact": self.file("dist/plugin.zip", "packaged fixture"),
            "prepublication_check": self.file("evidence/readiness.md", "scoped release inspection"),
            "publication_authorization": self.file("evidence/authority.md", "owner-approved publication scope"),
            "cases": [{
                "id": f"WT-{number:02d}", "result": "PASS", "session_id": f"session-{number}",
                "executor": f"agent-{number}", "checker": "separate-reviewer",
                "evidence": self.file(f"evals/WT-{number:02d}.json", f"verified case {number}"),
            } for number in range(1, 16)],
        }

    def file(self, path, body):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(body, encoding="utf-8")
        return {"path": path, "sha256": release.hash_file(target)}

    def verify(self, data=None):
        def complete(command, **kwargs):
            if command[:2] == ["git", "rev-parse"]:
                return subprocess.CompletedProcess(command, 0, stdout="a" * 40 + "\n")
            return subprocess.CompletedProcess(command, 0, stdout=json.dumps({
                "decision": "CONTINUE", "actions": [{"node": "gate-8", "action": "RUN_CHECK", "worker": None}]
            }))
        with patch.object(release.subprocess, "run", side_effect=complete):
            return release.verify(self.root, data or self.manifest, "3.6.4")

    def test_complete_structural_release_receipt_is_eligible(self):
        self.assertEqual(self.verify(), [])

    def test_missing_or_blocked_behavioral_case_blocks_release(self):
        self.manifest["cases"][0]["result"] = "BLOCKED"
        self.manifest["cases"].pop()
        errors = self.verify()
        self.assertTrue(any("WT-01: result is not PASS" in e for e in errors))
        self.assertTrue(any("WT-01 through WT-15" in e for e in errors))

    def test_reused_session_or_evidence_does_not_count_as_fresh(self):
        self.manifest["cases"][1]["session_id"] = "session-1"
        self.manifest["cases"][1]["evidence"] = self.manifest["cases"][0]["evidence"]
        errors = self.verify()
        self.assertTrue(any("fresh unique session" in e for e in errors))
        self.assertTrue(any("case-specific evidence" in e for e in errors))

    def test_tampered_evidence_and_missing_gate_blocks_release(self):
        (self.root / "evals/WT-03.json").write_text("changed")
        task = self.root / "tasks/release/loop-state.json"
        ledger = json.loads(task.read_text())
        ledger["nodes"]["gate-7"]["state"] = "BLOCKED"
        task.write_text(json.dumps(ledger))
        errors = self.verify()
        self.assertTrue(any("SHA-256 mismatch" in e for e in errors))
        self.assertTrue(any("gate-7: canonical verifier-backed PASS" in e for e in errors))

    def test_prepublication_scope_requires_actual_authorization_and_upstream_pass(self):
        self.manifest.pop("publication_authorization")
        task = self.root / "tasks/release/loop-state.json"
        ledger = json.loads(task.read_text())
        ledger["nodes"]["gate-0"]["state"] = "BLOCKED"
        task.write_text(json.dumps(ledger))
        errors = self.verify()
        self.assertTrue(any("specific publication authority" in e for e in errors))
        self.assertTrue(any("gate-0: upstream release prerequisite" in e for e in errors))

    def test_premature_gate_8_pass_blocks_without_postpublication_closure(self):
        task = self.root / "tasks/release/loop-state.json"
        ledger = json.loads(task.read_text())
        ledger["nodes"]["gate-8"] = {"state": "PASS", "gate_verification": {"gate": "release-devops"}}
        task.write_text(json.dumps(ledger))
        self.assertTrue(any("Gate 8 and closure" in e for e in self.verify()))

    def test_wrong_version_or_unreviewed_grader_blocks_release(self):
        self.manifest["os_version"] = "3.6.3"
        self.manifest["cases"][0]["checker"] = "agent-1"
        errors = self.verify()
        self.assertTrue(any("tag version" in e for e in errors))
        self.assertTrue(any("independent checker" in e for e in errors))

    def test_evaluated_commit_can_precede_manifest_only_commit(self):
        # A manifest cannot contain the SHA of its own containing commit.
        # A separately committed manifest is eligible only if source is unchanged.
        self.manifest["source_revision"] = "b" * 40

        def git(command, **kwargs):
            if command[:3] == ["git", "rev-parse", "HEAD"]:
                return subprocess.CompletedProcess(command, 0, stdout="a" * 40 + "\n")
            if command[:3] == ["git", "merge-base", "--is-ancestor"]:
                return subprocess.CompletedProcess(command, 0, stdout="")
            if command[:3] == ["git", "diff", "--name-only"]:
                return subprocess.CompletedProcess(command, 0,
                                                   stdout="docs/evals/release-manifest.json\n")
            return subprocess.CompletedProcess(command, 0, stdout=json.dumps({
                "decision": "CONTINUE", "actions": [{"node": "gate-8", "action": "RUN_CHECK", "worker": None}]
            }))

        with patch.object(release.subprocess, "run", side_effect=git):
            self.assertEqual(release.verify(self.root, self.manifest, "3.6.4"), [])

            def changed_source(command, **kwargs):
                if command[:3] == ["git", "diff", "--name-only"]:
                    return subprocess.CompletedProcess(command, 0,
                                                       stdout="scripts/execution-loop.py\n")
                return git(command, **kwargs)

            with patch.object(release.subprocess, "run", side_effect=changed_source):
                self.assertTrue(any("source changed" in e for e in
                                    release.verify(self.root, self.manifest, "3.6.4")))

    def test_real_git_manifest_only_commit_preserves_evaluated_revision(self):
        def git(*args):
            return subprocess.run(["git", *args], cwd=self.root, check=True,
                                  capture_output=True, text=True).stdout.strip()

        git("init", "-q")
        git("config", "user.name", "Test Runner")
        git("config", "user.email", "test@example.invalid")
        program = self.root / "scripts/runtime.py"
        program.parent.mkdir()
        program.write_text("version = 1\n")
        git("add", "scripts/runtime.py")
        git("-c", "commit.gpgsign=false", "commit", "-qm", "evaluated source")
        evaluated_commit = git("rev-parse", "HEAD")

        manifest = self.root / "docs/evals/release-manifest.json"
        manifest.parent.mkdir()
        manifest.write_text('{"schema_version":1}\n')
        git("add", "docs/evals/release-manifest.json")
        git("-c", "commit.gpgsign=false", "commit", "-qm", "add release manifest")
        problems = []
        release.verify_source_revision(self.root, evaluated_commit, problems)
        self.assertEqual(problems, [])

        program.write_text("version = 2\n")
        git("add", "scripts/runtime.py")
        git("-c", "commit.gpgsign=false", "commit", "-qm", "unreviewed source change")
        problems = []
        release.verify_source_revision(self.root, evaluated_commit, problems)
        self.assertTrue(any("source changed" in issue for issue in problems))

    def test_unrecorded_or_incomplete_formal_evals_block_release(self):
        (self.root / "docs/EVALS.md").write_text(
            "| 3.6.4 | 2026-12-11 | " + " | ".join(["PASS"] * 14 + [""]) + " | smoke only |\n"
        )
        self.assertTrue(any("unrun/failed WT" in e for e in self.verify()))

    def test_missing_manifest_cli_fails_closed(self):
        run = subprocess.run([sys.executable, str(SCRIPT), str(self.root / "absent.json")],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 2)
        self.assertEqual(json.loads(run.stdout)["decision"], "BLOCKED")

    def test_malformed_case_ids_and_evidence_paths_fail_closed(self):
        self.manifest["cases"][0]["id"] = ["WT-01"]
        self.manifest["cases"][1]["evidence"]["path"] = ["invalid-path"]
        problems = self.verify()
        self.assertTrue(any("malformed" in issue for issue in problems))
        self.assertTrue(any("evidence path is missing" in issue for issue in problems))


if __name__ == "__main__":
    unittest.main()
