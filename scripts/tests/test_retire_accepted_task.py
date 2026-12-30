import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'retire-accepted-task.py'
TASK = '2026-12-25-example'

class RetirementTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name)
        self.task = self.repo / 'tasks' / TASK
        self.task.mkdir(parents=True)
        (self.task / 'STATUS.md').write_text('Technical closure: COMPLETE\nWorker state: QUIESCENT\n')
        (self.task / 'APPROVAL.md').write_text(f'Decision: USER_APPROVED\nTask ID: {TASK}\nApproval source: chat:123\nApproval quote: accepted\nApproved at: 2026-12-28\n')
        (self.task / 'RETIREMENT-READY.md').write_text('Gate verification: PASS\nDeliverables preserved: YES\nDependencies cleared: YES\nWorkers inactive: YES\nLedger verification: PASS\n')
        (self.task / 'evidence').mkdir()
        (self.task / 'evidence' / 'sample.txt').write_text('test evidence')

    def invoke(self, *extra):
        p = subprocess.run([sys.executable, str(SCRIPT), '--repo', str(self.repo), '--task', TASK, *extra], capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)

    def test_plan_is_read_only(self):
        code, result = self.invoke()
        self.assertEqual(code, 0)
        self.assertEqual(result['status'], 'ELIGIBLE')
        self.assertTrue(self.task.exists())

    def test_apply_requires_both_attestations(self):
        code, result = self.invoke('--apply', '--confirm-user-approval')
        self.assertEqual(code, 2)
        self.assertEqual(result['status'], 'RETIREMENT_PENDING')
        self.assertTrue(self.task.exists())

    def test_apply_retires_exact_directory_and_writes_receipt(self):
        code, result = self.invoke('--apply', '--confirm-user-approval', '--confirm-workers-quiescent')
        self.assertEqual(code, 0, result)
        self.assertFalse(self.task.exists())
        self.assertIn('Status: RETIRED', (self.repo / 'tasks-archive' / (TASK + '.md')).read_text())

    def test_missing_approval_blocks(self):
        (self.task / 'APPROVAL.md').unlink()
        code, _ = self.invoke('--apply', '--confirm-user-approval', '--confirm-workers-quiescent')
        self.assertEqual(code, 2)
        self.assertTrue(self.task.exists())

    def test_blocked_status_blocks(self):
        with (self.task / 'STATUS.md').open('a') as f:
            f.write('Gate 4: BLOCKED\n')
        code, _ = self.invoke('--apply', '--confirm-user-approval', '--confirm-workers-quiescent')
        self.assertEqual(code, 2)
        self.assertTrue(self.task.exists())

    def test_symlink_blocks(self):
        (self.task / 'evidence' / 'link').symlink_to(self.task / 'STATUS.md')
        code, _ = self.invoke('--apply', '--confirm-user-approval', '--confirm-workers-quiescent')
        self.assertEqual(code, 2)
        self.assertTrue(self.task.exists())

if __name__ == '__main__':
    unittest.main()
