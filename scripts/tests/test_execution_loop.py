"""Exercise actual queue transitions and reload persisted checkpoints."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("execution_loop", ROOT / "scripts/execution-loop.py")
loop = importlib.util.module_from_spec(spec)
spec.loader.exec_module(loop)


def assignment(skill, deps=()):
    return {"skill": skill, "slot": "worker-" + skill, "reason": "fixture",
            "scope": "fixture only", "exclusions": "real product",
            "input": "fixture input", "output": "fixture output",
            "acceptance": "fixture check", "depends_on": list(deps)}


class ExecutionLoopTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.task = Path(self.temp.name)
        self.write("dispatch-plan.json", {"selected": ["developer", "qa-tester"],
                   "assignments": [assignment("developer"), assignment("qa-tester", ["developer"])],
                   "substitutions": {}})
        self.write("loop-plan.json", {"nodes": [
            {"id": "preflight", "kind": "check", "depends_on": []},
            {"id": "developer", "kind": "worker", "depends_on": ["preflight"]},
            {"id": "qa-tester", "kind": "worker", "depends_on": ["developer"]},
            {"id": "independent-check", "kind": "check", "depends_on": ["preflight"]},
            {"id": "closure", "kind": "check", "depends_on": ["qa-tester", "independent-check"]}]})
        self.serial = 0
        loop.initialize(self.task)

    def write(self, name, data):
        (self.task / name).write_text(json.dumps(data), encoding="utf-8")

    def transition(self, node, event, attempt=None, worker=None, next_action=None, proof=None):
        self.serial += 1
        if not proof:
            proof = f"evidence-{self.serial}.txt"
            (self.task / proof).write_text(f"synthetic test fixture {self.serial}: {event}", encoding="utf-8")
        loop.record(self.task, node, event, attempt, worker, proof, "fixture", next_action)

    def actions(self):
        return {(x["node"], x["action"]) for x in loop.next_actions(self.task)["actions"]}

    def check(self, name):
        self.transition(name, "SUBMIT")
        self.transition(name, "ACCEPT")

    def worker(self, name, attempt, worker):
        self.transition(name, "RESERVE", attempt)
        self.transition(name, "START", attempt, worker)
        self.transition(name, "SUBMIT", attempt, worker)
        self.transition(name, "ACCEPT", attempt)

    def test_full_loop_rework_and_closure(self):
        self.assertEqual(self.actions(), {("preflight", "RUN_CHECK")})
        self.check("preflight")
        self.transition("developer", "RESERVE", "dev-1")
        self.assertIn(("developer", "RECONCILE"), self.actions())
        self.assertNotIn(("qa-tester", "DISPATCH"), self.actions())
        self.transition("developer", "START", "dev-1", "worker-1")
        self.check("independent-check")
        self.transition("developer", "SUBMIT", "dev-1", "worker-1")
        self.assertIn(("developer", "VERIFY"), self.actions())
        self.transition("developer", "REWORK", "dev-1")
        self.assertIn(("developer", "REUSE_OR_DISPATCH"), self.actions())
        self.worker("developer", "dev-2", "worker-1")
        self.worker("qa-tester", "qa-1", "worker-2")
        self.assertEqual(loop.next_actions(self.task)["decision"], "CONTINUE")
        self.assertEqual(self.actions(), {("closure", "RUN_CHECK")})
        self.check("closure")
        self.assertEqual(loop.next_actions(self.task)["decision"], "COMPLETE")

    def test_resume_unknown_reservation_no_double_dispatch(self):
        self.check("preflight")
        self.transition("developer", "RESERVE", "dev-1")
        with self.assertRaisesRegex(ValueError, "already exists"):
            loop.initialize(self.task)
        self.assertIn(("developer", "RECONCILE"), self.actions())
        with self.assertRaisesRegex(ValueError, "not ready"):
            self.transition("developer", "RESERVE", "dev-2")

    def test_blocked_branch_does_not_stop_independent_work(self):
        self.check("preflight")
        self.transition("developer", "RESERVE", "dev-1")
        self.transition("developer", "BLOCK", next_action="Inspect uncertain host receipt")
        self.assertEqual(self.actions(), {("independent-check", "RUN_CHECK")})
        self.check("independent-check")
        self.assertEqual(loop.next_actions(self.task)["decision"], "CHECKPOINT")
        self.transition("developer", "RESUME")
        self.assertEqual(self.actions(), {("developer", "RECONCILE")})

    def test_wait_user_is_not_completion(self):
        self.transition("preflight", "WAIT_USER", next_action="Resume after required decision")
        self.assertEqual(loop.next_actions(self.task)["decision"], "CHECKPOINT")
        self.transition("preflight", "RESUME")
        self.assertEqual(self.actions(), {("preflight", "RUN_CHECK")})

    def test_reject_out_of_order_and_stale_attempt(self):
        with self.assertRaisesRegex(ValueError, "not ready"):
            self.transition("qa-tester", "RESERVE", "qa-1")
        self.check("preflight")
        self.transition("developer", "RESERVE", "dev-1")
        self.transition("developer", "START", "dev-1", "worker-1")
        with self.assertRaisesRegex(ValueError, "stale dispatch"):
            self.transition("developer", "SUBMIT", "old", "worker-1")
        with self.assertRaisesRegex(ValueError, "matching active worker"):
            self.transition("developer", "SUBMIT", "dev-1", "other-worker")
        with self.assertRaisesRegex(ValueError, "acceptance prerequisites"):
            self.transition("developer", "ACCEPT", "dev-1")

    def test_reject_same_verification_evidence(self):
        self.transition("preflight", "SUBMIT")
        path = loop.load(self.task / "loop-state.json")["nodes"]["preflight"]["submitted"]["path"]
        with self.assertRaisesRegex(ValueError, "separate verification"):
            self.transition("preflight", "ACCEPT", proof=path)

    def test_changed_evidence_invalidates_dependents(self):
        self.check("preflight")
        self.worker("developer", "dev-1", "worker-1")
        self.worker("qa-tester", "qa-1", "worker-2")
        self.check("independent-check")
        self.check("closure")
        state = loop.load(self.task / "loop-state.json")
        (self.task / state["nodes"]["developer"]["submitted"]["path"]).write_text("changed")
        self.assertEqual(self.actions(), {("developer", "INVALIDATE")})
        self.transition("developer", "INVALIDATE")
        state = loop.load(self.task / "loop-state.json")
        self.assertEqual(state["nodes"]["qa-tester"]["state"], "STALE")
        self.assertEqual(state["nodes"]["closure"]["state"], "STALE")
        self.assertEqual(state["nodes"]["independent-check"]["state"], "PASS")
        self.assertIn(("developer", "REUSE_OR_DISPATCH"), self.actions())

    def test_invalidate_active_worker_requires_quarantine(self):
        self.check("preflight")
        self.worker("developer", "dev-1", "worker-1")
        self.transition("qa-tester", "RESERVE", "qa-1")
        self.transition("qa-tester", "START", "qa-1", "worker-2")
        self.transition("developer", "INVALIDATE")
        with self.assertRaisesRegex(ValueError, "quarantine"):
            self.transition("qa-tester", "RESUME")
        self.transition("qa-tester", "QUARANTINE", "qa-1", "worker-2")
        self.transition("qa-tester", "RESUME")
        self.assertNotIn(("qa-tester", "DISPATCH"), self.actions())
        self.worker("developer", "dev-2", "worker-1")
        self.assertIn(("qa-tester", "DISPATCH"), self.actions())

    def test_plan_drift_fails_closed(self):
        path = self.task / "loop-plan.json"
        path.write_text(path.read_text() + "\n")
        with self.assertRaisesRegex(ValueError, "plan changed"):
            loop.next_actions(self.task)

    def test_graph_missing_node_or_dependency_rejected(self):
        plan = loop.load(self.task / "loop-plan.json")
        plan["nodes"][-1]["depends_on"] = ["qa-tester"]
        self.write("loop-plan.json", plan)
        with self.assertRaisesRegex(ValueError, "every node"):
            loop.graph(self.task)
        plan["nodes"][2]["depends_on"] = []
        self.write("loop-plan.json", plan)
        with self.assertRaisesRegex(ValueError, "missing routed dependency"):
            loop.graph(self.task)

    def test_worker_cannot_own_two_skills(self):
        self.check("preflight")
        self.worker("developer", "dev-1", "worker-1")
        self.transition("qa-tester", "RESERVE", "qa-1")
        with self.assertRaisesRegex(ValueError, "different skill"):
            self.transition("qa-tester", "START", "qa-1", "worker-1")

    def test_invalidated_unknown_reservation_cannot_be_replayed(self):
        self.check("preflight")
        self.worker("developer", "dev-1", "worker-1")
        self.transition("qa-tester", "RESERVE", "qa-1")
        self.transition("developer", "INVALIDATE")
        with self.assertRaisesRegex(ValueError, "quarantine"):
            self.transition("qa-tester", "RESUME")
        self.transition("qa-tester", "QUARANTINE", "qa-1")
        self.transition("qa-tester", "RESUME")
        self.worker("developer", "dev-2", "worker-1")
        self.assertIn(("qa-tester", "DISPATCH"), self.actions())

    def test_cli_reload_across_processes(self):
        self.check("preflight")
        proof = self.task / "preflight.txt"
        proof.write_text("synthetic preflight fixture")
        command = [sys.executable, str(ROOT / "scripts/execution-loop.py"), str(self.task)]
        reserve = subprocess.run(command + ["record", "developer", "RESERVE", "--attempt", "cli-1",
                                 "--evidence", proof.name, "--reason", "fixture"],
                                 capture_output=True, text=True, check=True)
        reload_result = subprocess.run(command + ["next"], capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(reserve.stdout), json.loads(reload_result.stdout))
        self.assertIn({"node": "developer", "action": "RECONCILE", "attempt": "cli-1"},
                      json.loads(reload_result.stdout)["actions"])
        repeated = subprocess.run(command + ["init"], capture_output=True, text=True)
        self.assertEqual(repeated.returncode, 1)
        self.assertEqual(json.loads(repeated.stdout)["decision"], "ERROR")

    def test_failed_wake_replaces_worker_without_stopping_loop(self):
        self.check("preflight")
        self.transition("developer", "RESERVE", "dev-1")
        self.transition("developer", "START", "dev-1", "worker-1")
        self.transition("developer", "SUBMIT", "dev-1", "worker-1")
        self.transition("developer", "REWORK", "dev-1")
        self.transition("developer", "RESERVE", "dev-2")
        self.transition("developer", "WORKER_FAILED", "dev-2", "worker-1")
        self.assertIn(("developer", "CANCEL_OR_ISOLATE"), self.actions())
        self.assertIn(("independent-check", "RUN_CHECK"), self.actions())
        self.assertNotIn(("qa-tester", "DISPATCH"), self.actions())
        with self.assertRaisesRegex(ValueError, "not ready"):
            self.transition("developer", "RESERVE", "dev-3")
        failure = loop.load(self.task / "loop-state.json")["nodes"]["developer"]["failure_evidence"]["path"]
        with self.assertRaisesRegex(ValueError, "separate recovery evidence"):
            self.transition("developer", "QUARANTINE", "dev-2", "worker-1", proof=failure)
        self.transition("developer", "QUARANTINE", "dev-2", "worker-1")
        self.assertIn(("developer", "SPAWN_REPLACEMENT"), self.actions())
        self.assertEqual(loop.next_actions(self.task)["decision"], "CONTINUE")
        self.transition("developer", "RESERVE", "dev-3")
        with self.assertRaisesRegex(ValueError, "retired worker"):
            self.transition("developer", "START", "dev-3", "worker-1")
        self.transition("developer", "START", "dev-3", "worker-3")
        with self.assertRaisesRegex(ValueError, "stale dispatch"):
            self.transition("developer", "SUBMIT", "dev-2", "worker-1")
        self.transition("developer", "SUBMIT", "dev-3", "worker-3")
        self.transition("developer", "ACCEPT", "dev-3")
        self.worker("qa-tester", "qa-1", "worker-2")
        self.check("independent-check")
        self.check("closure")
        self.assertEqual(loop.next_actions(self.task)["decision"], "COMPLETE")

    def test_unisolated_worker_keeps_branch_blocked(self):
        self.check("preflight")
        self.transition("developer", "RESERVE", "dev-1")
        self.transition("developer", "START", "dev-1", "worker-1")
        self.transition("developer", "WORKER_FAILED", "dev-1", "worker-1")
        self.transition("developer", "BLOCK", next_action="Confirm old write access revoked")
        self.check("independent-check")
        self.assertEqual(loop.next_actions(self.task)["decision"], "CHECKPOINT")
        with self.assertRaisesRegex(ValueError, "not ready"):
            self.transition("developer", "RESERVE", "dev-2")
        self.transition("developer", "QUARANTINE", "dev-1", "worker-1")
        self.assertIn(("developer", "SPAWN_REPLACEMENT"), self.actions())

    def test_replacement_can_itself_fail_and_be_replaced(self):
        self.check("preflight")
        for attempt, worker in (("dev-1", "worker-1"), ("dev-2", "worker-3")):
            self.transition("developer", "RESERVE", attempt)
            self.transition("developer", "START", attempt, worker)
            self.transition("developer", "WORKER_FAILED", attempt, worker)
            self.transition("developer", "QUARANTINE", attempt, worker)
            self.assertIn(("developer", "SPAWN_REPLACEMENT"), self.actions())
        self.worker("developer", "dev-3", "worker-4")
        row = loop.load(self.task / "loop-state.json")["nodes"]["developer"]
        self.assertEqual(row["retired_workers"], ["worker-1", "worker-3"])
        self.assertIn(("qa-tester", "DISPATCH"), self.actions())

    def test_host_invitation_fails_before_start(self):
        self.check("preflight")
        self.transition("developer", "RESERVE", "dev-1")
        self.transition("developer", "WORKER_FAILED", "dev-1", "invited-worker")
        self.assertIn(("developer", "CANCEL_OR_ISOLATE"), self.actions())
        self.transition("developer", "QUARANTINE", "dev-1", "invited-worker")
        self.assertIn(("developer", "SPAWN_REPLACEMENT"), self.actions())
        self.transition("developer", "RESERVE", "dev-2")
        with self.assertRaisesRegex(ValueError, "retired worker"):
            self.transition("developer", "START", "dev-2", "invited-worker")

    def test_assert_complete_exit_codes_and_fresh_evidence(self):
        command = [sys.executable, str(ROOT / "scripts/execution-loop.py"), str(self.task), "assert-complete"]
        def run():
            return subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(run().returncode, 2)
        self.check("preflight")
        self.worker("developer", "dev-1", "worker-1")
        self.worker("qa-tester", "qa-1", "worker-2")
        self.check("independent-check")
        self.assertEqual(run().returncode, 2)
        self.check("closure")
        self.assertEqual(run().returncode, 0)
        state = loop.load(self.task / "loop-state.json")
        (self.task / state["nodes"]["closure"]["accepted"]["path"]).write_text("stale")
        self.assertEqual(run().returncode, 2)
        (self.task / "loop-plan.json").write_text("{}")
        self.assertEqual(run().returncode, 1)

    def test_concurrent_reservations_preserve_single_owner(self):
        self.check("preflight")
        proof = self.task / "concurrent.txt"
        proof.write_text("synthetic concurrent preflight")
        base = [sys.executable, str(ROOT / "scripts/execution-loop.py"), str(self.task),
                "record", "developer", "RESERVE"]
        processes = [subprocess.Popen(base + ["--attempt", attempt, "--evidence", proof.name,
                                              "--reason", "fixture"], stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE, text=True) for attempt in ("a", "b")]
        for process in processes:
            process.communicate(timeout=20)
        self.assertEqual(sorted(p.returncode for p in processes), [0, 1])
        state = loop.load(self.task / "loop-state.json")
        self.assertEqual(len([e for e in state["journal"] if e["event"] == "RESERVE"]), 1)

    def test_concurrent_independent_transitions_are_not_lost(self):
        self.check("preflight")
        proof = self.task / "parallel.txt"
        proof.write_text("synthetic concurrent receipt")
        base = [sys.executable, str(ROOT / "scripts/execution-loop.py"), str(self.task), "record"]
        suffix = ["--evidence", proof.name, "--reason", "fixture"]
        commands = [base + ["developer", "RESERVE", "--attempt", "dev-1"] + suffix,
                    base + ["independent-check", "SUBMIT"] + suffix]
        processes = [subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                     text=True) for command in commands]
        for process in processes:
            process.communicate(timeout=20)
            self.assertEqual(process.returncode, 0)
        state = loop.load(self.task / "loop-state.json")
        self.assertEqual(state["nodes"]["developer"]["state"], "RESERVED")
        self.assertEqual(state["nodes"]["independent-check"]["state"], "SUBMITTED")

    def test_process_death_releases_controller_lock(self):
        self.check("preflight")
        code = ("import sqlite3, sys, time; "
                "c = sqlite3.connect(sys.argv[1]); c.execute('BEGIN IMMEDIATE'); "
                "print('locked', flush=True); time.sleep(30)")
        process = subprocess.Popen([sys.executable, "-c", code, str(self.task / ".loop-lock.sqlite3")],
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            self.assertEqual(process.stdout.readline().strip(), "locked")
        finally:
            process.kill()
            process.communicate(timeout=5)
        self.transition("developer", "RESERVE", "after-crash")
        state = loop.load(self.task / "loop-state.json")
        self.assertEqual(state["nodes"]["developer"]["attempt"], "after-crash")

    def test_stop_hook_scopes_and_blocks_premature_stop(self):
        event = {"session_id": "prime", "hook_event_name": "Stop", "last_assistant_message": "Done"}
        self.assertEqual(loop.stop_hook(self.task, "other", event), {})
        self.assertEqual(loop.stop_hook(self.task, "prime", {**event, "hook_event_name": "SubagentStop"}), {})
        command = [sys.executable, str(ROOT / "scripts/execution-loop.py"), str(self.task),
                   "stop-hook", "--session-id", "prime"]
        def hook():
            result = subprocess.run(command, input=json.dumps(event), capture_output=True, text=True, check=True)
            return json.loads(result.stdout)
        self.assertEqual(hook()["decision"], "block")
        self.assertIn("preflight: RUN_CHECK", hook()["reason"])
        self.check("preflight")
        self.worker("developer", "dev-1", "worker-1")
        self.worker("qa-tester", "qa-1", "worker-2")
        self.check("independent-check")
        self.assertIn("closure: RUN_CHECK", hook()["reason"])
        self.check("closure")
        self.assertEqual(hook(), {})
        state = loop.load(self.task / "loop-state.json")
        (self.task / state["nodes"]["closure"]["accepted"]["path"]).write_text("changed")
        self.assertIn("closure: INVALIDATE", hook()["reason"])
        (self.task / "loop-state.json").unlink()
        self.assertEqual(hook()["decision"], "block")

    def test_stop_hook_checkpoint_is_incomplete(self):
        self.transition("preflight", "WAIT_USER", next_action="Await required approval")
        result = loop.stop_hook(self.task, "prime", {"session_id": "prime", "hook_event_name": "Stop"})
        self.assertIn("INCOMPLETE", result["systemMessage"])
        self.assertNotIn("decision", result)

    def prepare_canonical_qa_gate(self):
        """Use a real QA gate report while retaining synthetic queue dependencies."""
        plan = loop.load(self.task / "loop-plan.json")
        for node in plan["nodes"]:
            if node["id"] == "preflight":
                node["id"] = "gate-7"
            node["depends_on"] = ["gate-7" if dep == "preflight" else dep
                                  for dep in node["depends_on"]]
        self.write("loop-plan.json", plan)
        state = loop.load(self.task / "loop-state.json")
        state["plans"] = loop.plan_hash(self.task)
        state["nodes"]["gate-7"] = state["nodes"].pop("preflight")
        loop.save(self.task / "loop-state.json", state)
        (self.task / "00-spec-and-routing.md").write_text("Fixture spec for source digest.")

    def write_canonical_qa_fixture(self):
        """Adapt legacy fictional evidence to current non-UI structural gate controls.

        This tests the ledger's evidence identity and invalidation; it is not
        independent browser screenshot QA or a real production gate approval.
        """
        fixture = ROOT / "examples/gate-verification"
        shutil.copytree(fixture / "evidence", self.task / "evidence")
        text = (fixture / "good-report.md").read_text()
        text = text.replace("Guest login screen (fictional example)",
                            "Synthetic non-UI gate metadata (fictional fixture)")
        text = text.replace(
            "Verify the guest login screen against its acceptance criteria, including all five interface states and responsive behavior at the two spec viewports.",
            "Mechanically verify synthetic QA evidence rows and provenance; no actual web/mobile UI or independent screenshot review is claimed.")
        text = text.replace(
            "| Responsive: no horizontal overflow at 390×844 and 1280×800 |",
            "| Responsive checked at spec viewports |")
        marker = "| Fixed bugs re-verified with reproducing cases | TC-07-10 | evidence/reverification.log | PASS |"
        self.assertIn(marker, text)
        text = text.replace(marker, marker + "\n"
            "| Independent UI screenshot and simulator/browser review (or explicit non-UI classification) | "
            "TC-07-07 | evidence/traceability.log | PASS |")
        text = text.replace("## 9. Status\nCOMPLETE",
            "UI review target: none\n"
            "UI scope rationale: Unit-test metadata for a non-UI backend workflow; "
            "this synthetic fixture modifies no browser or mobile interface.\n\n"
            "## Assignment and evidence identity\n"
            "- Author: synthetic-qa-author\n"
            "- Independent checker: synthetic-independent-checker\n\n"
            "## 9. Status\nCOMPLETE")
        (self.task / "07-test-report.md").write_text(text)

    def test_canonical_gate_refuses_fabricated_verification(self):
        self.prepare_canonical_qa_gate()
        (self.task / "fake-report.md").write_text("Gate PASS, according to the author.")
        self.transition("gate-7", "SUBMIT", proof="fake-report.md")
        with self.assertRaisesRegex(ValueError, "canonical gate verification failed"):
            self.transition("gate-7", "ACCEPT")
        self.assertEqual(loop.load(self.task / "loop-state.json")["nodes"]["gate-7"]["state"],
                         "SUBMITTED")
        self.assertNotIn(("developer", "DISPATCH"), self.actions())

    def test_canonical_gate_accepts_verified_report_and_tracks_dependencies(self):
        self.prepare_canonical_qa_gate()
        self.write_canonical_qa_fixture()
        self.transition("gate-7", "SUBMIT", proof="07-test-report.md")
        self.transition("gate-7", "ACCEPT")
        row = loop.load(self.task / "loop-state.json")["nodes"]["gate-7"]
        self.assertEqual(row["gate_verification"]["gate"], "qa-tester")
        self.assertIn(("developer", "DISPATCH"), self.actions())

        # A referenced log changing invalidates the accepted gate even when
        # the report's own bytes and its independent review receipt are intact.
        (self.task / "evidence/normal-state.log").write_text("")
        self.assertEqual(self.actions(), {("gate-7", "INVALIDATE")})
        self.transition("gate-7", "INVALIDATE")
        self.assertEqual(loop.load(self.task / "loop-state.json")["nodes"]["gate-7"]["state"],
                         "STALE")

    def test_canonical_gate_invalidates_on_spec_change(self):
        self.prepare_canonical_qa_gate()
        self.write_canonical_qa_fixture()
        self.transition("gate-7", "SUBMIT", proof="07-test-report.md")
        self.transition("gate-7", "ACCEPT")
        (self.task / "00-spec-and-routing.md").write_text("Updated fixture spec.")
        self.assertEqual(self.actions(), {("gate-7", "INVALIDATE")})

    def test_canonical_gate_invalidates_on_nonempty_evidence_tampering(self):
        self.prepare_canonical_qa_gate()
        self.write_canonical_qa_fixture()
        self.transition("gate-7", "SUBMIT", proof="07-test-report.md")
        self.transition("gate-7", "ACCEPT")
        (self.task / "evidence/normal-state.log").write_text(
            "A changed, forged log still contains nonempty data.\n")
        self.assertEqual(self.actions(), {("gate-7", "INVALIDATE")})


if __name__ == "__main__":
    unittest.main()
