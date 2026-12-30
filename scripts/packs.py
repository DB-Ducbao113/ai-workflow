#!/usr/bin/env python3
"""Inspect or install a pinned domain-skill branch into this core checkout.

Only the files named by the signed-off core catalog and a matching pack
manifest may be copied. Installation preserves existing user files and runs
the canonical registry validator before reporting success.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "packs/CATALOG.json"
REGISTRY = ROOT / "skills-index/SKILL-REGISTRY.json"
MARKETPLACE = ROOT / ".claude-plugin/marketplace.json"
ALLOWED_FILE = re.compile(r"^skills-it/skills/([a-z0-9-]+)/(.+)$")
MAX_FILE_BYTES = 2_000_000


class PackError(Exception):
    """Unsafe, unverified or conflicting pack."""


def git(*args: str, binary: bool = False) -> bytes | str:
    p = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)
    if p.returncode:
        raise PackError(f"git {args[0]} failed: {p.stderr.decode(errors='replace')[:350]}")
    return p.stdout if binary else p.stdout.decode().strip()


def catalog() -> dict:
    result = json.loads(CATALOG.read_text(encoding="utf-8"))
    packs = result.get("packs")
    if result.get("schema_version") != 1 or not isinstance(packs, list):
        raise PackError("Unrecognized pack catalog")
    names = [item["name"] for item in packs]
    if len(names) != len(set(names)) or not all(re.fullmatch(r"[a-z0-9-]+", n) for n in names):
        raise PackError("Invalid or duplicated pack names")
    skill_ids = [skill for item in packs for skill in item["skills"]]
    if len(skill_ids) != len(set(skill_ids)):
        raise PackError("The same specialist is declared in multiple packs")
    return result


def pinned_manifest(pack: dict, *, offline: bool = False) -> tuple[dict, dict[str, bytes]]:
    branch, commit = pack["branch"], pack["commit"]
    if branch != "packs/" + pack["name"] or not re.fullmatch(r"[a-f0-9]{40}", commit):
        raise PackError("Invalid pack branch or commit pin")

    if not offline:
        git("fetch", "--no-tags", "origin",
            f"refs/heads/{branch}:refs/remotes/origin/{branch}")
        remote_commit = git("rev-parse", "refs/remotes/origin/" + branch)
        if remote_commit != commit:
            raise PackError(f"{branch} differs from the pinned catalog commit; review before updating")
    else:
        local_commit = git("rev-parse", "refs/heads/" + branch)
        if local_commit != commit:
            raise PackError(f"Local {branch} does not match its catalog pin")

    manifest = json.loads(git("show", commit + ":pack.json"))
    expected_ids = set(pack["skills"])
    actual_ids = [s["id"] for s in manifest.get("skills", [])]
    if (manifest.get("schema_version") != 1 or
            manifest.get("git_branch") != branch or
            set(actual_ids) != expected_ids or len(actual_ids) != len(expected_ids) or
            manifest.get("canonical_orchestrator") != "orchestrator-intake (in core only)"):
        raise PackError("Pack manifest identity or skill inventory differs from catalog")

    declared = manifest.get("files_sha256")
    if not isinstance(declared, dict) or not declared:
        raise PackError("Missing pack file digest inventory")
    entries = git("ls-tree", "-rz", commit, binary=True).split(b"\0")
    observed = set()
    for item in entries:
        if not item:
            continue
        meta, file_bytes = item.split(b"\t", 1)
        mode, kind, _ = meta.decode().split()
        file = file_bytes.decode("utf-8")
        if kind != "blob" or mode not in {"100644", "100755"}:
            raise PackError(f"Unsafe Git object type in pack: {file}")
        observed.add(file)
    if observed != set(declared) | {"README.md", "pack.json"}:
        raise PackError("Pack tree differs from its manifest")

    files: dict[str, bytes] = {}
    for path, digest in declared.items():
        match = ALLOWED_FILE.fullmatch(path)
        if (not match or match.group(1) not in expected_ids or
                ".." in Path(path).parts or
                not re.fullmatch(r"[a-f0-9]{64}", digest)):
            raise PackError(f"Unsafe path or digest in pack: {path}")
        data = git("show", commit + ":" + path, binary=True)
        if len(data) > MAX_FILE_BYTES or hashlib.sha256(data).hexdigest() != digest:
            raise PackError(f"Pack file digest/size mismatch: {path}")
        files[path] = data

    for skill in manifest["skills"]:
        path = skill["path"]
        if path != f"skills-it/skills/{skill['id']}/SKILL.md" or path not in files:
            raise PackError(f"Invalid skill entry: {skill['id']}")
        if skill["kind"] != "specialist":
            raise PackError("Pack cannot replace a core role or tool")
    return manifest, files


def installation_files(pack: dict, manifest: dict, files: dict[str, bytes]) -> dict[str, bytes]:
    """Repair the verified web release's metadata without modifying the Git payload."""
    if pack["commit"] != "f4c575dd2955895212e461a6d8f3e7c8387311b4":
        return files
    entry = next(s for s in manifest["skills"] if s["id"] == "frontend-design-system")
    path = entry["path"]
    # The pinned entrypoint predates the authority header and has an older trigger.
    # Retire this adapter when the upstream pin is replaced.
    source = files[path].decode("utf-8")
    _, body = source.split("\n---\n", 1)
    header = (
        "---\nname: frontend-design-system\n"
        f'description: {json.dumps(entry["trigger"])}\n---\n\n'
        "> AI Workflow unified policy: this is a specialist owned by `ui-ux-design` "
        "(Gate 3). The core owner and Orchestrator retain gate authority.\n"
    )
    corrected = (header + body).encode("utf-8")
    if hashlib.sha256(corrected).hexdigest() != "97824c10a15fbab2887290b6f70eb2d555187c2e9ff88f44268d21b880c870c6":
        raise PackError("Unexpected frontend-design-system installation digest")
    return {**files, path: corrected}


def install(name: str, *, offline: bool = False) -> int:
    matches = [p for p in catalog()["packs"] if p["name"] == name]
    if not matches:
        raise PackError(f"Unknown pack: {name}")
    manifest, files = pinned_manifest(matches[0], offline=offline)
    files = installation_files(matches[0], manifest, files)
    current = json.loads(REGISTRY.read_text(encoding="utf-8"))
    marketplace = json.loads(MARKETPLACE.read_text(encoding="utf-8"))
    existing_by_id = {skill["id"]: skill for skill in current["skills"]}
    desired = [s for s in manifest["skills"] if s["id"] not in existing_by_id]
    for skill in manifest["skills"]:
        old = existing_by_id.get(skill["id"])
        if old is not None and old != skill:
            raise PackError(f"Installed skill metadata conflict: {skill['id']}")
    for path, data in files.items():
        target = ROOT / path
        if target.is_symlink():
            raise PackError(f"Symlink at destination: {path}")
        if target.exists() and (not target.is_file() or target.read_bytes() != data):
            raise PackError(f"Existing file differs, refusing overwrite: {path}")

    # Reconcile all metadata in memory before writing to the worktree.
    revised = dict(current, skills=current["skills"] + desired)
    plugin = marketplace["plugins"][0]
    updated_plugin = dict(plugin)
    existing_paths = list(plugin["skills"])
    updated_plugin["skills"] = existing_paths + [
        "./" + s["path"].removesuffix("/SKILL.md")
        for s in desired
    ]
    updated_marketplace = dict(marketplace, plugins=[updated_plugin])
    previous_registry = REGISTRY.read_bytes()
    previous_marketplace = MARKETPLACE.read_bytes()
    created = []
    try:
        for path, data in files.items():
            target = ROOT / path
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                created.append(target)
        REGISTRY.write_text(json.dumps(revised, indent=2, ensure_ascii=True) + "\n")
        MARKETPLACE.write_text(json.dumps(updated_marketplace, indent=2, ensure_ascii=True) + "\n")
        spec = importlib.util.spec_from_file_location("skill_validation", ROOT / "scripts/validate-skill-registry.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        issues = module.validate(ROOT, revised, updated_marketplace)
        if issues:
            raise PackError("Registry validation failed: " + "; ".join(issues[:5]))
    except Exception:
        REGISTRY.write_bytes(previous_registry)
        MARKETPLACE.write_bytes(previous_marketplace)
        for file in reversed(created):
            file.unlink()
        raise
    print(f"Installed {name}: {len(manifest['skills'])} verified specialist skill(s); "
          f"{len(files)} hashed files (new registry entries: {len(desired)}).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("list")
    installer = sub.add_parser("install")
    installer.add_argument("name", help="Pack name listed by the catalog")
    installer.add_argument("--offline", action="store_true",
                           help="Use an existing local packs/<name> branch without fetching")
    args = parser.parse_args()
    try:
        if args.action == "list":
            for item in catalog()["packs"]:
                print(f"{item['name']:<16} {len(item['skills']):>2} skills  {item['purpose']}")
            return 0
        return install(args.name, offline=args.offline)
    except (PackError, ValueError, KeyError, OSError) as exc:
        print("PACK BLOCKED: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
