"""Behavioral tests for the Graphify CLI adapter with a recording CLI stub."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1]
HELPER = SKILL / "scripts/graphify-codebase.py"


class GraphifyAdapterTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.repo = self.root / "project"
        self.repo.mkdir()
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        self.source = self.repo / "api.py"
        self.source.write_text("def checkout(): return 200\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(self.repo), "add", "api.py"], check=True)

        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.log = self.root / "cli-log.txt"
        fake = self.bin / "graphify"
        fake.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, pathlib, sys\n"
            "args = sys.argv[1:]\n"
            "with open(os.environ['FAKE_GRAPHIFY_LOG'], 'a') as stream:\n"
            "    stream.write(json.dumps({'args': args, 'backend': os.environ.get('GRAPHIFY_BACKEND'), "
            "'query_log': os.environ.get('GRAPHIFY_QUERY_LOG_DISABLE')}) + '\\n')\n"
            "out = pathlib.Path('graphify-out')\n"
            "out.mkdir(exist_ok=True)\n"
            "if args[0] in ('extract', 'update'):\n"
            "    (out / 'graph.json').write_text('{}')\n"
            "if args[0] == 'query':\n"
            "    print('FAKE GRAPH RESULT')\n",
            encoding="utf-8",
        )
        fake.chmod(0o755)
        self.environment = os.environ.copy()
        self.environment["PATH"] = str(self.bin) + os.pathsep + self.environment.get("PATH", "")
        self.environment["FAKE_GRAPHIFY_LOG"] = str(self.log)
        self.environment["PYTHONDONTWRITEBYTECODE"] = "1"

    def call(self, *arguments, environment=None):
        return subprocess.run(
            [sys.executable, str(HELPER), "--repo", str(self.repo), *arguments],
            capture_output=True,
            text=True,
            env=environment or self.environment,
            check=False,
        )

    def invocations(self):
        if not self.log.exists():
            return []
        return [__import__("json").loads(line) for line in self.log.read_text().splitlines()]

    def test_status_reports_missing_graph_without_running_cli(self):
        result = self.call("status")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("exists=False", result.stdout)
        self.assertIn("stale=True", result.stdout)
        self.assertEqual(self.invocations(), [])

    def test_build_uses_real_cli_argument_shape_and_forces_local_backend(self):
        result = self.call("build")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.invocations(),
            [
                {"args": ["extract", ".", "--code-only"], "backend": "none", "query_log": "1"},
                {"args": ["cluster-only", ".", "--no-label"], "backend": "none", "query_log": "1"},
            ],
        )
        self.assertEqual(self.source.read_text(), "def checkout(): return 200\n")

    def test_fresh_query_runs_against_existing_graph(self):
        self.assertEqual(self.call("build").returncode, 0)
        self.log.unlink()
        result = self.call("query", "checkout route")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("FAKE GRAPH RESULT", result.stdout)
        self.assertEqual(
            self.invocations(),
            [{"args": ["query", "checkout route"], "backend": "none", "query_log": "1"}],
        )

    def test_stale_source_runs_update_before_query(self):
        self.assertEqual(self.call("build").returncode, 0)
        self.log.unlink()
        graph = self.repo / "graphify-out/graph.json"
        timestamp = graph.stat().st_mtime + 5
        os.utime(self.source, (timestamp, timestamp))
        result = self.call("query", "checkout route")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("outdated", result.stderr)
        self.assertEqual(
            [item["args"] for item in self.invocations()],
            [["update", "."], ["query", "checkout route"]],
        )
        status = self.call("status")
        self.assertEqual(status.returncode, 0, status.stderr)
        self.assertIn("stale=False", status.stdout)
        self.log.unlink()
        result = self.call("query", "checkout route")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            [item["args"] for item in self.invocations()],
            [["query", "checkout route"]],
        )

    def test_query_without_graph_fails_without_running_cli(self):
        result = self.call("query", "checkout")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Graph missing", result.stderr)
        self.assertEqual(self.invocations(), [])

    def test_bad_repository_and_missing_cli_fail_with_clear_result(self):
        result = self.call("status", environment={**self.environment, "PATH": "/usr/bin:/bin"})
        self.assertEqual(result.returncode, 0)
        result = self.call("build", environment={**self.environment, "PATH": "/usr/bin:/bin"})
        self.assertEqual(result.returncode, 2)
        self.assertIn("graphify CLI not installed", result.stderr)
        invalid = subprocess.run(
            [sys.executable, str(HELPER), "--repo", str(self.root), "status"],
            capture_output=True, text=True,
            env={**self.environment, "PATH": "/usr/bin:/bin"},
        )
        self.assertEqual(invalid.returncode, 2)
        self.assertIn("target must be a Git repository", invalid.stderr)


if __name__ == "__main__":
    unittest.main()
