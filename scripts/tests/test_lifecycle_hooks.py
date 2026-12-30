"""Exercise installed lifecycle hooks on real file-backed loop fixtures."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
HOOK = ROOT / "skills/orchestrator-intake/scripts/lifecycle_hook.py"
LOOP = ROOT / "scripts/execution-loop.py"


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


hook = module(HOOK, "aco_lifecycle_hook")
loop = module(LOOP, "aco_loop_for_hooks")


class LifecycleHookTests(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name)
        self.task = self.root / "tasks" / "sample"
        self.task.mkdir(parents=True)
        self.workspace = self.root / "project"
        self.workspace.mkdir()
        self.hook_home = self.root / "binding-cache"
        self.environ = patch.dict(os.environ, {"ACO_HOOK_STATE_DIR": str(self.hook_home)})
        self.environ.start()
        self.addCleanup(self.environ.stop)
        self.session = "test-prime-session"
        self.task.joinpath("dispatch-plan.json").write_text(json.dumps(
            {"selected": [], "assignments": []}))
        self.task.joinpath("loop-plan.json").write_text(json.dumps({"nodes": [
            {"id": "preflight", "kind": "check", "depends_on": []},
            {"id": "closure", "kind": "check", "depends_on": ["preflight"]}]}))
        loop.save(self.task / "loop-state.json", {
            "schema": 1, "plans": loop.plan_hash(self.task),
            "nodes": {"preflight": {"state": "PENDING", "attempt": None, "worker": None},
                      "closure": {"state": "PENDING", "attempt": None, "worker": None}},
            "journal": []})

    def event(self, name, session=None, cwd=None):
        return {"hook_event_name": name, "session_id": session or self.session,
                "cwd": str(cwd or self.workspace)}

    def bind(self):
        hook.bind(self.session, self.task, self.workspace)

    def check(self, name):
        for event in ("SUBMIT", "ACCEPT"):
            fn = f"{name}-{event}.txt"
            (self.task / fn).write_text(f"Test evidence: {name} {event}", encoding="utf-8")
            loop.record(self.task, name, event, None, None, fn, "fixture", None)

    def test_unbound_and_unrelated_sessions_are_inert(self):
        self.assertEqual(hook.hook(self.event("Stop")), {})
        self.bind()
        self.assertEqual(hook.hook(self.event("Stop", session="other-session")), {})
        other = self.root / "outside"
        other.mkdir()
        self.assertEqual(hook.hook(self.event("Stop", cwd=other))["decision"], "block")
        self.assertEqual(hook.hook(self.event("Stop"))["decision"], "block")

    def test_incomplete_checks_stop_but_gate_pass_does_not_complete(self):
        self.bind()
        self.assertIn("preflight:RUN_CHECK", hook.hook(self.event("Stop"))["reason"])
        self.check("preflight")
        result = hook.hook(self.event("Stop"))
        self.assertEqual(result["decision"], "block")
        self.assertIn("closure:RUN_CHECK", result["reason"])
        self.check("closure")
        self.assertEqual(loop.next_actions(self.task)["decision"], "COMPLETE")
        self.assertEqual(hook.hook(self.event("Stop")), {})

    def test_same_action_repeated_blocks_twice_then_checkpoints(self):
        self.bind()
        self.assertEqual(hook.hook(self.event("Stop"))["decision"], "block")
        self.assertEqual(hook.hook(self.event("Stop"))["decision"], "block")
        final = hook.hook(self.event("Stop"))
        self.assertNotIn("decision", final)
        self.assertIn("INCOMPLETE", final["systemMessage"])
        self.assertEqual(loop.next_actions(self.task)["decision"], "CONTINUE")
        self.check("preflight")
        self.assertEqual(hook.hook(self.event("Stop"))["decision"], "block")

    def test_checkpoint_wait_user_never_becomes_complete(self):
        self.bind()
        (self.task / "block.log").write_text("waiting for genuine decision")
        loop.record(self.task, "preflight", "WAIT_USER", None, None,
                    "block.log", "requires owner", "Ask authorized decision")
        outcome = hook.hook(self.event("Stop"))
        self.assertIn("INCOMPLETE", outcome["systemMessage"])
        self.assertNotIn("decision", outcome)
        self.assertEqual(loop.next_actions(self.task)["decision"], "CHECKPOINT")

    def test_evidence_change_refuses_stale_completion(self):
        self.bind()
        self.check("preflight")
        self.check("closure")
        self.assertEqual(hook.hook(self.event("Stop")), {})
        (self.task / "preflight-SUBMIT.txt").write_text("tampered evidence")
        outcome = hook.hook(self.event("Stop"))
        self.assertEqual(outcome["decision"], "block")
        self.assertIn("INVALIDATE", outcome["reason"])

    def test_context_compaction_worker_and_end_are_checkpointed(self):
        self.bind()
        start = hook.hook(self.event("SessionStart"))
        self.assertIn("preflight:RUN_CHECK", start["hookSpecificOutput"]["additionalContext"])
        compact = hook.hook(self.event("PreCompact"))
        self.assertIn("loop-state.json", compact)
        agent = hook.hook(self.event("SubagentStop"))
        self.assertIn("Match its actual identity", agent["hookSpecificOutput"]["additionalContext"])
        self.assertEqual(hook.hook(self.event("SessionEnd")), {})
        snapshots = list((self.task / ".hook-runtime").glob("*.json"))
        self.assertEqual(len(snapshots), 1)
        data = json.loads(snapshots[0].read_text())
        self.assertEqual(data["event"], "SessionEnd")
        self.assertEqual(data["decision"], "CONTINUE")
        self.assertEqual(data["ledger_sha256"], loop.digest(self.task / "loop-state.json"))

    def test_postcompact_requires_selected_skill_reload_without_loading_all(self):
        self.bind()
        result = hook.hook(self.event("PostCompact"))
        self.assertEqual(result["hookSpecificOutput"]["hookEventName"], "PostCompact")
        message = result["hookSpecificOutput"]["additionalContext"]
        for required in ("POST-COMPACTION SKILL RELOAD REQUIRED", "orchestrator-intake/SKILL.md",
                         "workflow/SKILL-SELECTION.md", "dispatch-plan.json",
                         "SKILL-REGISTRY.json", "ONLY those selected", "loop-state.json",
                         "worker status", "BLOCKED"):
            self.assertIn(required, message)
        self.assertIn("Do not load all skills", message)
        before = hook.hook(self.event("PreCompact"))
        self.assertIsInstance(before, str)
        self.assertNotIn("POST-COMPACTION SKILL RELOAD REQUIRED", before)

    def test_unbound_postcompact_does_not_claim_another_tasks_skills(self):
        self.assertEqual(hook.hook(self.event("PostCompact")), {})

    def test_invalid_ledger_does_not_become_pass(self):
        self.bind()
        (self.task / "loop-plan.json").write_text('{"nodes":[]}')
        first = hook.hook(self.event("Stop"))
        self.assertEqual(first["decision"], "block")
        self.assertIn("ERROR", first["reason"])

    def test_arm_claim_is_one_shot_and_session_scoped(self):
        hook.arm(self.task, self.workspace)
        self.assertEqual(hook.hook(self.event("SessionStart"))["hookSpecificOutput"]["hookEventName"],
                         "SessionStart")
        self.assertEqual(hook.hook(self.event("Stop", session="unrelated")), {})
        with self.assertRaisesRegex(ValueError, "already bound"):
            other = self.root / "different-task"
            other.mkdir()
            hook.bind(self.session, other, self.workspace)
        with hook.database() as conn:
            self.assertEqual(conn.execute("SELECT count(*) FROM armed").fetchone()[0], 0)

    def test_cli_stdin_contract(self):
        self.bind()
        env = {**os.environ, "ACO_HOOK_STATE_DIR": str(self.hook_home)}
        p = subprocess.run([sys.executable, str(HOOK), "event", "Stop"],
                           input=json.dumps(self.event("Stop")), text=True,
                           capture_output=True, env=env, check=True)
        self.assertEqual(json.loads(p.stdout)["decision"], "block")
        self.assertFalse(p.stderr)
        p = subprocess.run([sys.executable, str(HOOK), "event", "Stop"],
                           input=json.dumps(self.event("SessionStart")), text=True,
                           capture_output=True, env=env, check=True)
        self.assertEqual(json.loads(p.stdout), {})

    def test_codex_manifest_config_and_claude_frontmatter(self):
        config = json.loads((ROOT / "hooks/codex-hooks.json").read_text())
        self.assertEqual(set(config["hooks"]), {"Stop", "SessionStart", "PreCompact",
                         "PostCompact", "SubagentStop", "SessionEnd"})
        for groups in config["hooks"].values():
            command = groups[0]["hooks"][0]["command"]
            self.assertIn("${CLAUDE_PLUGIN_ROOT}", command)
            self.assertIn("lifecycle_hook.py", command)
            self.assertNotIn("exec(", command)
        text = (ROOT / "skills/orchestrator-intake/SKILL.md").read_text()
        self.assertIn("  StopFailure:", text)
        self.assertIn("  Stop:", text)
        self.assertIn("lifecycle_hook.py", text)


if __name__ == "__main__":
    unittest.main()
