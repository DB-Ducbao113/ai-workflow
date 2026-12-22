import importlib.util
import pathlib
import tempfile
import unittest


SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "harness-policy.py"
spec = importlib.util.spec_from_file_location("harness_policy", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)
        self.policy = {"workers": {"dev": {"status": "active", "operations": ["read", "write", "delete"], "read_paths": [str(self.root)], "write_paths": [str(self.root / "src")]}}}

    def test_scoped_write(self):
        self.assertTrue(module.check(self.policy, "dev", "write", str(self.root / "src" / "a.py"))[0])

    def test_prefix_escape(self):
        self.assertFalse(module.check(self.policy, "dev", "write", str(self.root / "src-evil" / "a.py"))[0])

    def test_parent_escape(self):
        self.assertFalse(module.check(self.policy, "dev", "write", str(self.root / "src" / ".." / "outside"))[0])

    def test_sensitive_denied_without_approval(self):
        self.assertFalse(module.check(self.policy, "dev", "delete", str(self.root / "src" / "a.py"))[0])

    def test_inactive_worker_denied(self):
        self.policy["workers"]["dev"]["status"] = "retired"
        self.assertFalse(module.check(self.policy, "dev", "read", str(self.root / "src"))[0])

    def test_missing_scope_denied(self):
        self.assertFalse(module.check(self.policy, "other", "read", str(self.root))[0])


if __name__ == "__main__":
    unittest.main()
