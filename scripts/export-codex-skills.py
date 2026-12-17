#!/usr/bin/env python3
"""Copy verified AI Workflow skills into one explicitly selected project."""

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "skills-index/SKILL-REGISTRY.json"
CATALOG = ROOT / "packs/CATALOG.json"
VALIDATOR_PATH = ROOT / "scripts/validate-skill-registry.py"
SPEC = importlib.util.spec_from_file_location("skill_registry_metadata", VALIDATOR_PATH)
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)


class ExportError(ValueError):
    pass


def fail(condition: bool, message: str) -> None:
    if not condition:
        raise ExportError(message)


def run_git(root: Path, *args: str) -> str:
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    if result.returncode:
        raise ExportError(f"git {' '.join(args)} failed: {result.stderr.strip()[:300]}")
    return result.stdout.strip()


def regular_files(root: Path) -> dict[str, Path]:
    fail(root.is_dir() and not root.is_symlink(), f"Not a real directory: {root}")
    found = {}
    for current, dirs, names in os.walk(root, topdown=True, followlinks=False):
        parent = Path(current)
        for name in list(dirs):
            path = parent / name
            fail(not path.is_symlink(), f"Symlinked directory is not exportable: {path}")
            if name in {".git", "__pycache__"}:
                dirs.remove(name)
        for name in names:
            path = parent / name
            if name == ".git":
                continue
            fail(not path.is_symlink() and path.is_file(), f"Symlink/special file is not exportable: {path}")
            relative = path.relative_to(root).as_posix()
            fail(".." not in PurePosixPath(relative).parts, f"Unsafe source path: {relative}")
            found[relative] = path
    return found


def verify_pack(pack: dict, directory: Path, *, allow_uncommitted: bool) -> list[tuple[str, Path]]:
    expected_branch, expected_commit = pack["branch"], pack["commit"]
    fail(directory.is_dir(), f"Missing pack worktree: {directory}")
    fail(run_git(directory, "branch", "--show-current") == expected_branch,
         f"Pack {pack['name']} is not on {expected_branch}")
    head = run_git(directory, "rev-parse", "HEAD")
    fail(head == expected_commit, f"Pack {pack['name']} HEAD differs from the reviewed catalog pin")
    status = run_git(directory, "status", "--porcelain", "--untracked-files=all")
    fail(not status or allow_uncommitted,
         f"Pack {pack['name']} has local changes; review them and pass --allow-uncommitted to export explicitly")

    manifest_path = directory / "pack.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    fail(manifest.get("git_branch") == expected_branch,
         f"Pack {pack['name']} manifest branch mismatch")
    skills = manifest.get("skills", [])
    ids = [skill.get("id") for skill in skills]
    fail(len(ids) == len(set(ids)), f"Pack {pack['name']} has duplicate skill IDs")
    declared_catalog = set(pack["skills"])
    declared_manifest = set(ids)
    if not status:
        fail(declared_manifest == declared_catalog,
             f"Pack {pack['name']} skill inventory differs from its reviewed pin")
    else:
        fail(declared_catalog <= declared_manifest,
             f"Pack {pack['name']} dropped a skill from its reviewed pin")

    declared_files = manifest.get("files_sha256")
    fail(isinstance(declared_files, dict) and declared_files,
         f"Pack {pack['name']} lacks its digest inventory")
    actual_files = regular_files(directory)
    allowed = set(declared_files) | {"README.md", "pack.json"}
    fail(set(actual_files) == allowed,
         f"Pack {pack['name']} tree and pack.json file inventory differ")
    for name, digest in declared_files.items():
        path = PurePosixPath(name)
        fail(not path.is_absolute() and ".." not in path.parts,
             f"Unsafe path in {pack['name']} pack manifest: {name}")
        fail(re.fullmatch(r"[a-f0-9]{64}", digest) is not None,
             f"Malformed digest for {pack['name']}:{name}")
        fail(hashlib.sha256(actual_files[name].read_bytes()).hexdigest() == digest,
             f"Digest mismatch in {pack['name']}:{name}")

    result = []
    for item in skills:
        skill_id, rel = item.get("id"), item.get("path")
        fail(isinstance(skill_id, str) and rel == f"skills-it/skills/{skill_id}/SKILL.md",
             f"Invalid skill path in pack {pack['name']}: {rel}")
        skill_root = directory / "skills-it/skills" / skill_id
        files = regular_files(skill_root)
        fail("SKILL.md" in files, f"Missing {skill_id}/SKILL.md")
        metadata = VALIDATOR.metadata(files["SKILL.md"])
        fail(metadata["name"] == skill_id,
             f"Skill ID {skill_id} does not match its frontmatter")
        expected_trigger = item.get("trigger")
        fail(metadata["description"] == expected_trigger,
             f"Skill {skill_id} trigger differs from pack manifest")
        result.extend((f"{skill_id}/{relative}", file) for relative, file in files.items())
    return result


def collect(*, packs_root: Path, allow_uncommitted: bool = False) -> tuple[list[tuple[str, Path]], list[str]]:
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    exports: list[tuple[str, Path]] = []
    ids = set()

    for entry in registry["skills"]:
        source = (ROOT / entry["path"]).parent
        files = regular_files(source)
        fail("SKILL.md" in files, f"Missing core skill document: {entry['id']}")
        metadata = VALIDATOR.metadata(files["SKILL.md"])
        skill_id = entry["id"]
        fail(metadata["name"] == skill_id == source.name,
             f"Core skill identity mismatch: {skill_id}")
        fail(metadata["description"] == entry["trigger"],
             f"Core trigger differs from registry: {skill_id}")
        fail(skill_id not in ids, f"Duplicate exported skill ID: {skill_id}")
        ids.add(skill_id)
        exports.extend((f"{skill_id}/{relative}", file) for relative, file in files.items())

    pack_names = []
    for pack in catalog["packs"]:
        pack_names.append(pack["name"])
        sources = verify_pack(pack, packs_root / pack["name"], allow_uncommitted=allow_uncommitted)
        pack_ids = {relative.split("/", 1)[0] for relative, _ in sources}
        duplicate_ids = pack_ids & ids
        fail(not duplicate_ids, f"Duplicate exported skill IDs: {sorted(duplicate_ids)}")
        ids.update(pack_ids)
        exports.extend(sources)
    return exports, pack_names


def export(destination: Path, *, project_root: Path, packs_root: Path, allow_uncommitted: bool = False,
           dry_run: bool = False) -> dict:
    destination = destination.expanduser()
    project_root = project_root.expanduser()
    fail(destination.name == "skills" and destination.parent.name == ".agents",
         "Choose a project-local .agents/skills destination; global skill directories are not allowed")
    fail(project_root.exists() and project_root.is_dir() and not project_root.is_symlink(),
         f"Project root must exist as a real directory: {project_root}")
    fail(destination.resolve(strict=False) == (project_root / ".agents/skills").resolve(strict=False),
         "Output must be exactly <project-root>/.agents/skills")
    fail(project_root.resolve() != Path.home().resolve(),
         "The home directory cannot be used as a project root")
    fail(not destination.is_symlink(), f"Refusing symlink destination: {destination}")
    if destination.exists():
        fail(destination.is_dir() and not any(destination.iterdir()),
             f"Destination exists and is not empty: {destination}")
    exports, pack_names = collect(packs_root=packs_root.expanduser(),
                                  allow_uncommitted=allow_uncommitted)
    skill_ids = {relative.split("/", 1)[0] for relative, _ in exports}
    if dry_run:
        return {"skills": len(skill_ids), "files": len(exports), "packs": pack_names,
                "destination": str(destination), "dry_run": True}

    destination.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".ai-workflow-skills-", dir=destination.parent))
    try:
        for relative, source in exports:
            target = stage / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        if destination.exists():
            destination.rmdir()
        os.replace(stage, destination)
    except Exception:
        raise
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    return {"skills": len(skill_ids), "files": len(exports), "packs": pack_names,
            "destination": str(destination), "dry_run": False,
            "uncommitted_pack_content_allowed": allow_uncommitted}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True,
                        help="new or empty project .agents/skills directory")
    parser.add_argument("--project-root", type=Path, required=True,
                        help="existing project root containing the selected .agents/skills destination")
    parser.add_argument("--packs-root", type=Path, default=ROOT.parent / "packs")
    parser.add_argument("--allow-uncommitted", action="store_true",
                        help="explicitly export local pack edits whose updated pack.json digests verify")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(export(args.output, project_root=args.project_root, packs_root=args.packs_root,
                                allow_uncommitted=args.allow_uncommitted,
                                dry_run=args.dry_run), indent=2))
        return 0
    except (ExportError, OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(f"CODEX SKILL EXPORT BLOCKED: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
