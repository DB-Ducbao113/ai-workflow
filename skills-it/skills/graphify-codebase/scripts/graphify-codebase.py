#!/usr/bin/env python3
"""Use local Graphify as a scoped, source-verifiable code navigation index.

Graphify is supplied separately by the pinned graphifyy distribution. This
adapter never installs it, enables a network backend, or edits project source.
"""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time


SOURCE_SUFFIXES = {
    ".py", ".dart", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs",
    ".java", ".kt", ".kts", ".swift", ".go", ".rs", ".c", ".cc",
    ".cpp", ".h", ".hpp", ".cs", ".rb", ".php", ".scala", ".sql",
    ".sh", ".bash", ".zsh", ".yml", ".yaml", ".toml", ".json",
}
IGNORED_PARTS = {
    ".git", ".tools", "graphify-out", "node_modules", ".venv", "build",
    "dist", "DerivedData", "__pycache__", "vendor",
}


def cli(repo: Path) -> str:
    """Find the installed CLI on PATH or in the selected project venv."""
    candidates = [
        shutil.which("graphify"),
        str(repo / ".venv/graphify-venv/bin/graphify"),
    ]
    for executable in candidates:
        if executable and Path(executable).is_file() and os.access(executable, os.X_OK):
            return executable
    raise RuntimeError(
        "graphify CLI not installed. Requires Python 3.11.5–3.14; install "
        "the reviewed graphifyy==0.9.129 in a dedicated environment."
    )


def source_mtime(repo: Path) -> tuple[float, int]:
    """Conservatively check supported, non-ignored Git worktree source files."""
    listing = subprocess.run(
        [
            "git", "-C", str(repo), "ls-files", "--cached", "--others",
            "--exclude-standard", "-z",
        ],
        capture_output=True,
        check=False,
    )
    if listing.returncode:
        raise RuntimeError(f"target must be a Git repository: {repo}")
    latest, count = 0.0, 0
    for name in listing.stdout.split(b"\0"):
        if not name:
            continue
        relative = Path(os.fsdecode(name))
        if not relative.parts or any(part in IGNORED_PARTS for part in relative.parts):
            continue
        if relative.suffix.lower() not in SOURCE_SUFFIXES:
            continue
        source = repo / relative
        if source.is_file() and not source.is_symlink():
            count += 1
            latest = max(latest, source.stat().st_mtime)
    return latest, count


def graph_status(repo: Path) -> tuple[Path, bool, bool, int]:
    graph = repo / "graphify-out/graph.json"
    latest, count = source_mtime(repo)
    exists = graph.is_file() and graph.stat().st_size > 0
    stale = not exists or latest > graph.stat().st_mtime
    return graph, exists, stale, count


def mark_graph_current(repo: Path, graph: Path) -> None:
    """Record a completed CLI refresh in filesystem metadata.

    Graphify may preserve an older graph.json mtime during incremental writes.
    After its successful update, advance only that artifact's mtime to the
    newest indexed source time so later navigation does not repeat the refresh.
    """
    if not graph.is_file() or graph.stat().st_size == 0:
        raise RuntimeError(f"Graphify reported success without a usable graph: {graph}")
    latest_source, _ = source_mtime(repo)
    info = graph.stat()
    newest_ns = max(time.time_ns(), int(latest_source * 1_000_000_000)) + 1_000
    os.utime(graph, ns=(info.st_atime_ns, newest_ns))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo", type=Path, default=Path.cwd(),
        help="existing Git worktree to map (defaults to the current directory)",
    )
    parser.add_argument(
        "action",
        choices=[
            "status", "build", "update", "query", "explain", "path", "affected",
            "def", "callers", "callees", "chain", "importers", "tests", "outline",
            "cycles", "god-nodes",
        ],
    )
    parser.add_argument("terms", nargs="*", help="question, symbol or two node names")
    args = parser.parse_args(argv)
    repo = args.repo.resolve()
    if not repo.is_dir():
        parser.error(f"target directory does not exist: {repo}")

    try:
        graph, exists, stale, count = graph_status(repo)
        if args.action == "status":
            print(
                f"repo={repo}\ngraph={graph}\nexists={exists}\n"
                f"stale={stale}\nsource_files_checked={count}"
            )
            return 0

        one_term = {
            "query", "explain", "affected", "def", "callers", "callees",
            "importers", "tests", "outline",
        }
        two_terms = {"path", "chain"}
        no_terms = {"build", "update", "status", "cycles", "god-nodes"}
        if args.action in one_term and len(args.terms) != 1:
            parser.error(f"{args.action} expects exactly one question, symbol or path")
        if args.action in two_terms and len(args.terms) != 2:
            parser.error(f"{args.action} expects exactly two node names")
        if args.action in no_terms and args.terms:
            parser.error(f"{args.action} does not accept terms")

        executable = cli(repo)
        environment = os.environ.copy()
        environment["GRAPHIFY_BACKEND"] = "none"
        environment["GRAPHIFY_QUERY_LOG_DISABLE"] = "1"

        def run(*parts: str) -> int:
            print("graphify", " ".join(parts), file=sys.stderr, flush=True)
            return subprocess.run(
                [executable, *parts], cwd=repo, env=environment, check=False
            ).returncode

        def build() -> int:
            result = run("extract", ".", "--code-only")
            if not result:
                result = run("cluster-only", ".", "--no-label")
            if result == 0:
                mark_graph_current(repo, graph)
            return result

        if args.action == "build":
            return build()
        if args.action == "update":
            if not exists:
                return build()
            result = run("update", ".")
            if result == 0:
                mark_graph_current(repo, graph)
            return result
        if not exists:
            print("Graph missing: run the build command first.", file=sys.stderr)
            return 2
        if stale:
            print("Graph outdated; applying incremental code-only update.", file=sys.stderr)
            result = run("update", ".")
            if result:
                return result
            mark_graph_current(repo, graph)
        return run(args.action, *args.terms)
    except (RuntimeError, OSError) as error:
        print("Graphify navigation error:", error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
