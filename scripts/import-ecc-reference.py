#!/usr/bin/env python3
"""Import a pinned, text-only ECC reference subset; never install its runtime.

The input must be an already-reviewed local checkout of affaan-m/ECC at the
explicit pinned Git revision. No npm, hooks, MCP servers or ECC code executes.
Existing stored snapshots are immutable unless intentionally re-pinned.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DESTINATION = ROOT / "vendor/approved-skill-sources/ecc"
UPSTREAM = "https://github.com/affaan-m/ECC"
PINNED_COMMIT = "4adeee6732a12d1540f49a4d50a38ce8c97f9a53"
SELECTED = (
    "skills/continuous-learning-v2/SKILL.md",
    "skills/context-budget/SKILL.md",
    "skills/strategic-compact/SKILL.md",
    "skills/iterative-retrieval/SKILL.md",
    "skills/unified-memory/SKILL.md",
    "skills/agent-harness-construction/SKILL.md",
    "skills/security-scan/SKILL.md",
    "skills/verification-loop/SKILL.md",
    "skills/agent-eval/SKILL.md",
    "docs/MANUAL-ADAPTATION-GUIDE.md",
    "docs/architecture/verified-work-item-outcomes.md",
    "LICENSE",
)


def git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), *args],
                                   text=True, timeout=30).strip()


def checked_checkout(repo: Path):
    if git(repo, "rev-parse", "HEAD") != PINNED_COMMIT:
        raise ValueError("ECC revision changed: review and re-pin explicitly")
    remote = git(repo, "remote", "get-url", "origin")
    if remote not in (UPSTREAM, UPSTREAM + ".git", "git@github.com:affaan-m/ECC.git"):
        raise ValueError("ECC repository origin is not the pinned official source")
    if git(repo, "status", "--porcelain"):
        raise ValueError("Local ECC checkout contains unreviewed changes")


def sha256(file: Path) -> str:
    return hashlib.sha256(file.read_bytes()).hexdigest()


def inventory(tree: Path) -> dict[str, str]:
    return {p.relative_to(tree).as_posix(): sha256(p)
            for p in tree.rglob("*") if p.is_file()}


def render(repo: Path, destination: Path) -> dict:
    checked_checkout(repo)
    records = []
    for name in SELECTED:
        origin = repo / name
        if origin.is_symlink() or not origin.is_file() or not origin.resolve().is_relative_to(repo.resolve()):
            raise ValueError("Missing, symlinked or out-of-repo ECC guide: " + name)
        if origin.suffix not in (".md", "") and name != "LICENSE":
            raise ValueError("Executable or non-document ECC reference forbidden")
        stored = (str(Path(name).with_name("UPSTREAM.md"))
                  if name.endswith("/SKILL.md") else name)
        target = destination / stored
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(origin, target)
        records.append({
            "source": name, "stored": stored,
            "source_sha256": sha256(origin), "stored_sha256": sha256(target)
        })
    data = {
        "source": UPSTREAM,
        "commit": PINNED_COMMIT,
        "license": "MIT (upstream LICENSE retained)",
        "status": "Pinned, read-only Markdown. No ECC hooks, agents or scripts activated.",
        "files": records,
    }
    (destination / "SOURCE-INDEX.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=True) + "\n")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", type=Path, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="aco-ecc-reference-") as temp:
        prepared = Path(temp) / "ecc"
        manifest = render(args.checkout.resolve(), prepared)
        if DESTINATION.exists():
            if inventory(DESTINATION) != inventory(prepared):
                raise ValueError("Stored ECC snapshot differs from pinned source; refusing overwrite")
        else:
            DESTINATION.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(prepared, DESTINATION)
    print("ECC_REFERENCE_PINNED:", manifest["commit"], len(manifest["files"]),
          "files (no upstream execution)")


if __name__ == "__main__":
    main()
