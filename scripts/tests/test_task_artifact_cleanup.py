"""Safety and lifecycle tests for scoped disposable QA artifact cleanup."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("qa_cleanup", ROOT / "scripts/task-artifact-cleanup.py")
cleanup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cleanup)


class TaskArtifactCleanupTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.workspace = Path(self.temporary.name).resolve()
        self.repo = self.workspace / "agent-company-os"
        (self.repo / "tasks").mkdir(parents=True)
        self.old = self.repo / "tasks/2026-12-10-widget-work"
        self.next = self.repo / "tasks/2026-12-11-new-work"
        for p in (self.old, self.next):
            p.mkdir()
            (p / "STATUS.md").write_text("Task is IN_PROGRESS\n", encoding="utf-8")
        (self.next / "00-idea.md").write_text("Next task intake\n", encoding="utf-8")
        self.manager = cleanup.ArtifactManager(self.repo)
        self.manager.initial(self.old)
        self.qa = self.old / "_qa"
        (self.qa / "test-run.log").write_text("test evidence\n", encoding="utf-8")

    def approve(self):
        (self.old / "STATUS.md").write_text("Technical closure: COMPLETE\nWorker state: QUIESCENT\nFinal: source retained\n", encoding="utf-8")
        (self.old / "APPROVAL.md").write_text(
            "Decision: USER_APPROVED\n"
            "Task ID: 2026-12-10-widget-work\n"
            "Next task: 2026-12-11-new-work\n"
            "Approval source: user accepted this exact task in a chat turn\n"
            "Approval quote: User approved this task and requested the next task\n"
            "Approved at: 2026-12-10\n", encoding="utf-8"
        )

    def test_plan_is_dry_run_and_does_not_grant_permission(self):
        report = self.manager.plan(self.old, self.next)
        self.assertFalse(report["ready"])
        self.assertTrue((self.qa / "test-run.log").exists())
        self.assertTrue(report["blockers"])

    def test_requires_explicit_confirm_even_with_text_approval(self):
        self.approve()
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "confirm-user-approval"):
            self.manager.transition(self.old, self.next, True)
        self.assertTrue(self.qa.exists())

    def test_refuses_without_user_approval_even_when_complete(self):
        (self.old / "STATUS.md").write_text("Technical closure: COMPLETE\n")
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "Task ID|Approval"):
            self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertTrue((self.qa / "test-run.log").exists())

    def test_refuses_new_task_with_no_idea(self):
        self.approve()
        (self.next / "00-idea.md").unlink()
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "00-idea"):
            self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertTrue(self.qa.exists())

    def test_refuses_same_task(self):
        self.approve()
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "differ"):
            self.manager.transition(self.old, self.old, True, confirmed=True)
        self.assertTrue(self.qa.exists())

    def test_refuses_open_task_even_after_user_acceptance(self):
        self.approve()
        (self.old / "STATUS.md").write_text("Technical closure: REWORK\n")
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "not technically COMPLETE"):
            self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertTrue(self.qa.exists())

    def test_refuses_fake_approval_missing_verbatim_quote(self):
        self.approve()
        (self.old / "APPROVAL.md").write_text("Decision: USER_APPROVED\nApproved at: 2026-12-10\n")
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "Approval"):
            self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertTrue(self.qa.exists())

    def test_registered_local_cleanup_keeps_final_documents_and_source(self):
        self.approve()
        (self.old / "05-dev-notes.md").write_text("permanent handoff\n")
        (self.old / "deliverables").mkdir()
        (self.old / "deliverables/final.png").write_bytes(b"final screenshot")
        (self.repo / "app.py").write_text("final product source\n")
        dry = self.manager.transition(self.old, self.next, False)
        self.assertTrue(dry["ready"])
        self.assertEqual(dry["action"], "DRY_RUN_ONLY")
        self.assertTrue(self.qa.exists())
        report = self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertEqual(report["action"], "CLEANED")
        self.assertFalse(self.qa.exists())
        self.assertTrue((self.old / "CLEANUP-RECEIPT.md").is_file())
        self.assertIn("Cleanup state: CLEANED_AFTER_USER_APPROVAL", (self.old / "STATUS.md").read_text())
        self.assertTrue((self.old / "APPROVAL.md").is_file())
        self.assertTrue((self.old / "05-dev-notes.md").is_file())
        self.assertEqual((self.repo / "app.py").read_text(), "final product source\n")
        self.assertEqual((self.old / "deliverables/final.png").read_bytes(), b"final screenshot")
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "Already cleaned"):
            self.manager.transition(self.old, self.next, True, confirmed=True)

    def test_external_registered_scope_cleaned_but_sibling_preserved(self):
        self.approve()
        parent = self.workspace / "aetron"
        parent.mkdir()
        external = parent / "widget-qa"
        self.manager.register(self.old, external, self.workspace)
        (external / "capture.png").write_bytes(b"fake shot")
        (external / "result.json").write_text('{"pass":true}')
        other = parent / "important-analysis"
        other.mkdir()
        (other / "keep.json").write_text('{"final":true}')
        self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertFalse(external.exists())
        self.assertEqual((other / "keep.json").read_text(), '{"final":true}')

    def test_cross_task_external_ownership_is_disjoint_and_survives_cleanup(self):
        self.approve()
        foreign_task = self.repo / "tasks/2026-12-10-other-task"
        foreign_task.mkdir()
        (foreign_task / "STATUS.md").write_text("Technical closure: IN_PROGRESS\n")
        self.manager.initial(foreign_task)
        shared_root = self.workspace / "test-artifacts"
        self.manager.register(foreign_task, shared_root, self.workspace)
        (shared_root / "important-foreign-result.json").write_text('{"owner":"other"}')
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "overlaps evidence owned by another task"):
            self.manager.register(self.old, shared_root / "nested-qa", self.workspace)
        # A second task cannot adopt a pre-existing directory or its ancestors.
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "already exists"):
            self.manager.register(self.old, shared_root, self.workspace)
        self.assertEqual(self.manager.transition(self.old, self.next, True, confirmed=True)["action"], "CLEANED")
        self.assertEqual((shared_root / "important-foreign-result.json").read_text(), '{"owner":"other"}')

    def test_rejects_foreign_marker_in_nested_scope(self):
        self.approve()
        external = self.workspace / "owned-validation"
        self.manager.register(self.old, external, self.workspace)
        nested = external / "other-qa"
        nested.mkdir()
        (nested / ".qa-owner.json").write_text('{"task":"another-task"}')
        (nested / "important.png").write_bytes(b"foreign proof")
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "Foreign task owns nested QA"):
            self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertTrue((nested / "important.png").exists())

    def test_cli_end_to_end_dry_run_then_explicit_apply(self):
        import subprocess
        import sys
        self.approve()
        cli = str(ROOT / "scripts/task-artifact-cleanup.py")
        cmd = [sys.executable, cli, "--repo", str(self.repo), "transition",
               str(self.old), "--next-task", str(self.next)]
        preview = subprocess.run(cmd, capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(preview.stdout)["action"], "DRY_RUN_ONLY")
        self.assertTrue((self.qa / "test-run.log").exists())
        done = subprocess.run(cmd + ["--apply", "--confirm-user-approval"], capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(done.stdout)["action"], "CLEANED")
        self.assertFalse(self.qa.exists())
        self.assertTrue((self.old / "CLEANUP-RECEIPT.md").exists())

    def test_existing_directory_cannot_be_adopted(self):
        p = self.workspace / "widget-validation"
        p.mkdir()
        (p / "important-test.png").write_bytes(b"legacy")
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "already exists"):
            self.manager.register(self.old, p, self.workspace)
        self.assertTrue((p / "important-test.png").exists())

    def test_marker_tampering_prevents_cleanup(self):
        self.approve()
        p = self.workspace / "widget-validation"
        self.manager.register(self.old, p, self.workspace)
        (p / ".qa-owner.json").write_text(json.dumps({"schema": 1, "task": "foreign", "nonce": "bad"}))
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "marker"):
            self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertTrue((self.qa / "test-run.log").exists())

    def test_symlink_inside_scope_refused(self):
        self.approve()
        outside = self.workspace / "outside"
        outside.mkdir()
        (outside / "important.json").write_text("permanent\n")
        (self.qa / "unsafe-link").symlink_to(outside, target_is_directory=True)
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "Symlink"):
            self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertTrue((outside / "important.json").exists())
        self.assertTrue((self.qa / "test-run.log").exists())

    def test_symlink_replaced_registered_root_refused(self):
        self.approve()
        p = self.workspace / "widget-validation"
        self.manager.register(self.old, p, self.workspace)
        (p / ".qa-owner.json").unlink()
        p.rmdir()
        final = self.workspace / "final-product"
        final.mkdir()
        (final / "product.txt").write_text("keep")
        p.symlink_to(final, target_is_directory=True)
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "Symlink"):
            self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertEqual((final / "product.txt").read_text(), "keep")

    def test_unregistered_qa_files_in_task_block_cleanup(self):
        self.approve()
        (self.old / "screenshot-12.png").write_bytes(b"unmanaged evidence")
        result = self.manager.plan(self.old, self.next)
        self.assertEqual(result["unregistered"], ["screenshot-12.png"])
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "Unregistered"):
            self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertTrue((self.old / "screenshot-12.png").exists())
        self.assertTrue(self.qa.exists())

    def test_orphan_routed_plan_without_loop_blocks_cleanup(self):
        self.approve()
        (self.old / "dispatch-plan.json").write_text('{"selected":[]}')
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "no canonical loop-state"):
            self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertTrue(self.qa.exists())

    def test_final_output_inside_qa_must_be_classified(self):
        self.approve()
        (self.qa / "approved-final-report.pdf").write_bytes(b"protected by preflight")
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "Possible final deliverable"):
            self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertTrue((self.qa / "approved-final-report.pdf").exists())

    def test_ledger_present_without_valid_completion_blocks(self):
        self.approve()
        (self.old / "loop-state.json").write_text('{"schema":1,"nodes":{}}')
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "loop"):
            self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertTrue(self.qa.exists())

    def test_refuses_source_directory_and_other_task_registration(self):
        p = self.repo / "lib"
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "QA-named|protected|top-level|source/build"):
            self.manager.register(self.old, p, self.workspace)
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "other task"):
            self.manager.register(self.old, self.next / "feature-qa", self.workspace)

    def test_task_bound_approval_mismatch_refused(self):
        self.approve()
        approval = self.old / "APPROVAL.md"
        approval.write_text(approval.read_text().replace("Task ID: 2026-12-10-widget-work", "Task ID: 2026-12-09-other-task"))
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "Approval Task ID"):
            self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertTrue(self.qa.exists())

    def test_status_and_approval_symlinks_cannot_authorize_deletion(self):
        self.approve()
        destination = self.old / "external-control.md"
        destination.write_text((self.old / "APPROVAL.md").read_text())
        (self.old / "APPROVAL.md").unlink()
        (self.old / "APPROVAL.md").symlink_to(destination)
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "Approval"):
            self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertTrue(self.qa.exists())
        (self.old / "APPROVAL.md").unlink()
        (self.old / "APPROVAL.md").write_text(destination.read_text())
        status_contents = (self.old / "STATUS.md").read_text()
        (self.old / "STATUS.md").unlink()
        (self.old / "STATUS.md").symlink_to(destination)
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "Symlink"):
            self.manager.task(self.old)
        self.assertTrue(self.qa.exists())

    def test_missing_worker_quiescence_refused(self):
        self.approve()
        (self.old / "STATUS.md").write_text("Technical closure: COMPLETE\nWorker state: ACTIVE\n")
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "QUIESCENT"):
            self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertTrue((self.qa / "test-run.log").exists())

    def test_external_inode_swapped_after_registration_refused(self):
        self.approve()
        p = self.workspace / "swap-validation"
        self.manager.register(self.old, p, self.workspace)
        p.rename(self.workspace / "swap-preserved-validation")
        p.mkdir()
        (p / ".qa-owner.json").write_text('{"schema":2}')
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "inode changed"):
            self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertTrue((self.qa / "test-run.log").exists())

    def test_cannot_cleanup_unregistered_json_without_qa_prefix(self):
        self.approve()
        (self.old / "matrix.json").write_text('{"ephemeral":true}')
        with self.assertRaisesRegex(cleanup.UnsafeCleanup, "Unregistered"):
            self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertTrue((self.old / "matrix.json").is_file())

    def test_cleanup_recovers_after_interruption_mid_directory_deletion(self):
        from unittest import mock
        self.approve()
        p = self.workspace / "partial-validation"
        self.manager.register(self.old, p, self.workspace)
        (p / "trace.log").write_text("fake evidence")
        original = cleanup.shutil.rmtree
        attempts = {"count": 0}
        def fail_once(directory):
            attempts["count"] += 1
            if attempts["count"] == 2:
                raise OSError("Simulated process interruption after first directory removal")
            return original(directory)
        with mock.patch.object(cleanup.shutil, "rmtree", side_effect=fail_once):
            with self.assertRaisesRegex(cleanup.PartialCleanup, "resume needed"):
                self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertTrue((self.old / ".qa-cleanup-transaction.json").is_file())
        self.assertFalse(p.exists())
        self.assertFalse((self.old / "CLEANUP-RECEIPT.md").exists())
        result = self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertEqual(result["action"], "CLEANED")
        self.assertFalse(self.qa.exists())
        self.assertFalse((self.old / ".qa-cleanup-transaction.json").exists())
        self.assertTrue((self.old / "CLEANUP-RECEIPT.md").exists())

    def test_recovery_blocks_reopened_worker_then_resumes_when_quiescent(self):
        from unittest import mock
        self.approve()
        ext = self.workspace / "safe-qa"
        self.manager.register(self.old, ext, self.workspace)
        original = cleanup.shutil.rmtree
        calls = {"n": 0}
        def interrupt(path):
            calls["n"] += 1
            if calls["n"] == 2:
                raise OSError("Simulated crash after external scope deleted")
            return original(path)
        with mock.patch.object(cleanup.shutil, "rmtree", side_effect=interrupt):
            with self.assertRaises(cleanup.PartialCleanup):
                self.manager.transition(self.old, self.next, True, confirmed=True)
        (self.old / "STATUS.md").write_text("Technical closure: COMPLETE\nWorker state: ACTIVE\n")
        with self.assertRaisesRegex(cleanup.PartialCleanup, "Task/worker state changed"):
            self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertTrue((self.old / ".qa-cleanup-transaction.json").exists())
        (self.old / "STATUS.md").write_text("Technical closure: COMPLETE\nWorker state: QUIESCENT\n")
        self.assertEqual(self.manager.transition(self.old, self.next, True, confirmed=True)["action"], "CLEANED")

    def test_tampered_transaction_cannot_target_new_or_source_directory(self):
        from unittest import mock
        self.approve()
        ext = self.workspace / "safe-qa"
        self.manager.register(self.old, ext, self.workspace)
        with mock.patch.object(cleanup.shutil, "rmtree", side_effect=OSError("Inject failure")):
            with self.assertRaises(cleanup.PartialCleanup):
                self.manager.transition(self.old, self.next, True, confirmed=True)
        j = self.old / ".qa-cleanup-transaction.json"
        data = json.loads(j.read_text())
        data["records"][0]["original"] = str(self.repo / "lib")
        data["records"][0]["staged"] = str(self.repo / ("lib.qa-trash-" + data["nonce"][:12]))
        j.write_text(json.dumps(data))
        with self.assertRaisesRegex(cleanup.PartialCleanup, "protected source/build|external scope"):
            self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertTrue(Path(data["records"][-1]["staged"]).exists())
        self.assertTrue((Path(data["records"][-1]["staged"]) / "test-run.log").exists())

    def test_concurrent_execution_loop_record_lock_blocks_deletion(self):
        import sqlite3
        self.approve()
        db = self.old / ".loop-lock.sqlite3"
        conn = sqlite3.connect(db, timeout=1)
        try:
            conn.execute("BEGIN IMMEDIATE")
            with self.assertRaisesRegex(cleanup.UnsafeCleanup, "Concurrent worker ledger"):
                self.manager.transition(self.old, self.next, True, confirmed=True)
            self.assertTrue((self.qa / "test-run.log").exists())
        finally:
            conn.rollback()
            conn.close()

    def test_crash_after_finalizing_checkpoint_can_resume(self):
        from unittest import mock
        self.approve()
        original = cleanup.atomic_text
        interruption = {"fired": False}
        def fail_receipt(path, contents):
            if path.name == "CLEANUP-RECEIPT.md" and not interruption["fired"]:
                interruption["fired"] = True
                raise OSError("Simulate crash after all scopes and runtime files were purged")
            return original(path, contents)
        with mock.patch.object(cleanup, "atomic_text", side_effect=fail_receipt):
            with self.assertRaisesRegex(cleanup.PartialCleanup, "resume needed"):
                self.manager.transition(self.old, self.next, True, confirmed=True)
        transaction = json.loads((self.old / ".qa-cleanup-transaction.json").read_text())
        self.assertEqual(transaction["phase"], "FINALIZING")
        self.assertFalse(self.qa.exists())
        self.assertFalse((self.old / "CLEANUP-RECEIPT.md").exists())
        outcome = self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertEqual(outcome["action"], "CLEANED")
        self.assertTrue((self.old / "CLEANUP-RECEIPT.md").is_file())
        self.assertFalse((self.old / ".qa-cleanup-transaction.json").exists())

    def test_crash_mid_tree_deleting_owner_marker_recovers(self):
        from unittest import mock
        self.approve()
        ext = self.workspace / "deep-qa"
        self.manager.register(self.old, ext, self.workspace)
        (ext / "result.json").write_text('{"ok":true}')
        original = cleanup.shutil.rmtree
        interruption = {"fired": False}
        def fail_mid_tree(directory):
            if not interruption["fired"]:
                interruption["fired"] = True
                marker = Path(directory) / ".qa-owner.json"
                self.assertTrue(marker.is_file())
                marker.unlink()
                raise OSError("Simulate unexpected interruption inside rmtree")
            return original(directory)
        with mock.patch.object(cleanup.shutil, "rmtree", side_effect=fail_mid_tree):
            with self.assertRaises(cleanup.PartialCleanup):
                self.manager.transition(self.old, self.next, True, confirmed=True)
        self.assertTrue((self.old / ".qa-cleanup-transaction.json").exists())
        self.assertEqual(self.manager.transition(self.old, self.next, True, confirmed=True)["action"], "CLEANED")
        self.assertFalse(ext.exists())
        self.assertFalse(self.qa.exists())

    def test_frozen_complete_ledger_not_rechecked_after_evidence_moves(self):
        from unittest import mock
        import subprocess
        self.approve()
        (self.old / "dispatch-plan.json").write_text('{"selected":[]}')
        (self.old / "loop-plan.json").write_text('{"nodes":[]}')
        (self.old / "loop-state.json").write_text('{"nodes":{"closure":{"state":"PASS"}}}')
        original_rmtree = cleanup.shutil.rmtree
        called = {"n": 0}
        def interrupt_once(directory):
            called["n"] += 1
            if called["n"] == 1:
                raise OSError("Pause before deleting quarantined QA")
            return original_rmtree(directory)
        with mock.patch.object(cleanup.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)) as verifier:
            with mock.patch.object(cleanup.shutil, "rmtree", side_effect=interrupt_once):
                with self.assertRaises(cleanup.PartialCleanup):
                    self.manager.transition(self.old, self.next, True, confirmed=True)
            # Because previously accepted raw evidence has been quarantined,
            # rerunning assert-complete would fail; the frozen journal is authoritative.
            self.assertEqual(self.manager.transition(self.old, self.next, True, confirmed=True)["action"], "CLEANED")
            self.assertEqual(verifier.call_count, 1)
        self.assertFalse((self.old / "loop-state.json").exists())

    def test_terminal_cleanup_journal_blocks_execution_loop_writes(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("cleanup_loop", ROOT / "scripts/execution-loop.py")
        loop = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(loop)
        (self.old / ".qa-cleanup-transaction.json").write_text('{"schema":1}')
        with self.assertRaisesRegex(ValueError, "frozen by active QA cleanup transaction"):
            loop.initialize(self.old)
        self.assertTrue(self.qa.exists())

    def test_lock_is_held_against_concurrent_registration(self):
        self.approve()
        with self.manager.guard(self.old):
            with self.assertRaisesRegex(cleanup.UnsafeCleanup, "registering or deleting|Concurrent"):
                self.manager.register(self.old, self.workspace / "another-qa", self.workspace)
        self.assertTrue(self.qa.exists())

    def test_refuses_invalid_task_or_sibling_workspace(self):
        with self.assertRaises(cleanup.UnsafeCleanup):
            self.manager.task(self.workspace / "fake-not-in-repo")
        unrelated = self.workspace.parent / "other-workspace"
        with self.assertRaises(cleanup.UnsafeCleanup):
            self.manager.register(self.old, unrelated / "qa-artifacts", unrelated)


# The helper above exercises the actual filesystem. New-task queue bootstrapping
# is checked separately so the integration cannot quietly skip the callback.
class CleanupQueueIntegrationTests(unittest.TestCase):
    @staticmethod
    def _load_loop():
        import importlib.util
        s = importlib.util.spec_from_file_location("queue_cleanup_probe", ROOT / "scripts/execution-loop.py")
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)
        return m

    def _run(self, *, previous: bool, status: int = 0):
        import contextlib
        import io
        import subprocess
        from unittest import mock
        module = self._load_loop()
        args = ["execution-loop.py", "tasks/2026-12-11-new-work", "init"]
        if previous:
            args += ["--previous-task", "tasks/2026-12-10-old-work", "--cleanup-confirmed"]
        completed = subprocess.CompletedProcess([], status, stdout='{"action":"CLEANED","ready":true}', stderr="blocked")
        output = io.StringIO()
        with mock.patch.object(module, "initialize"), mock.patch.object(module, "next_actions", return_value={"decision": "CONTINUE", "actions": []}), mock.patch.object(module.subprocess, "run", return_value=completed) as runner, mock.patch.object(module.sys, "argv", args), contextlib.redirect_stdout(output):
            self.assertEqual(module.main(), 0)
        return json.loads(output.getvalue()), runner

    def test_explicit_previous_task_triggers_guarded_cleanup(self):
        result, runner = self._run(previous=True)
        self.assertEqual(result["previous_task_cleanup"]["status"], "CLEANED")
        command = runner.call_args.args[0]
        self.assertIn("task-artifact-cleanup.py", command[1])
        self.assertEqual(command[2], "transition")
        self.assertIn("--apply", command)

    def test_missing_approval_keeps_evidence_and_new_task_proceeds(self):
        result, runner = self._run(previous=True, status=2)
        self.assertEqual(result["previous_task_cleanup"]["status"], "CLEANUP_PENDING")
        self.assertEqual(runner.call_count, 1)
        self.assertEqual(result["decision"], "CONTINUE")

    def test_unconfirmed_predecessor_does_not_execute_destructive_command(self):
        import contextlib
        import io
        import subprocess
        from unittest import mock
        module = self._load_loop()
        args = ["execution-loop.py", "tasks/2026-12-11-new-work", "init",
                "--previous-task", "tasks/2026-12-10-old-work"]
        done = subprocess.CompletedProcess([], 0, stdout='{"action":"DRY_RUN_ONLY","ready":true}', stderr="")
        out = io.StringIO()
        with mock.patch.object(module, "initialize"), mock.patch.object(module, "next_actions", return_value={"decision": "CONTINUE", "actions": []}), mock.patch.object(module.subprocess, "run", return_value=done) as runner, mock.patch.object(module.sys, "argv", args), contextlib.redirect_stdout(out):
            self.assertEqual(module.main(), 0)
        self.assertEqual(json.loads(out.getvalue())["previous_task_cleanup"]["status"], "CLEANUP_PENDING")
        self.assertEqual(runner.call_args.args[0][2], "plan")
        self.assertNotIn("--apply", runner.call_args.args[0])

    def test_no_predecessor_never_guesses_a_task_to_delete(self):
        result, runner = self._run(previous=False)
        self.assertNotIn("previous_task_cleanup", result)
        runner.assert_not_called()


if __name__ == "__main__":
    unittest.main()
