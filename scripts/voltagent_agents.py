#!/usr/bin/env python3
"""Validate and safely install curated VoltAgent Claude Code subagent profiles."""

import argparse
import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "integrations/voltagent/manifest.json"
READ_TOOLS = {"Read", "Glob", "Grep"}
WRITE_TOOLS = READ_TOOLS | {"Edit", "Write", "Bash"}
ID_PATTERN = re.compile(r"[a-z][a-z0-9-]*\Z")
SHA_PATTERN = re.compile(r"[0-9a-f]{40}\Z")
CHECKSUM_PATTERN = re.compile(r"[0-9a-f]{64}\Z")


class ValidationError(ValueError):
    """Unsafe or inconsistent third-party agent inventory."""


def _read_frontmatter(path: Path) -> tuple[dict[str, str], str]:
    content = path.read_text(encoding="utf-8")
    if not content.startswith("---\n") or "\n---\n" not in content[4:]:
        raise ValidationError(f"Missing Claude Code YAML frontmatter: {path}")
    header, body = content[4:].split("\n---\n", 1)
    fields = {}
    for line in header.splitlines():
        key, sep, value = line.partition(":")
        if not sep or not key or key in fields:
            raise ValidationError(f"Malformed frontmatter: {path}")
        fields[key] = value.strip()
    return fields, body


def verify(root: Path = ROOT) -> dict:
    """Check selected source hashes, license and narrow Claude Code adapters."""
    source = root / MANIFEST
    data = json.loads(source.read_text(encoding="utf-8"))
    if data.get("schema_version") != 1 or not SHA_PATTERN.fullmatch(data.get("source_commit", "")):
        raise ValidationError("Invalid manifest version or pinned upstream revision")
    if data.get("source_repository") != "https://github.com/VoltAgent/awesome-claude-code-subagents":
        raise ValidationError("Unexpected upstream repository")
    license_path = root / "vendor/voltagent-subagents/LICENSE"
    license_text = license_path.read_text(encoding="utf-8")
    if "MIT License" not in license_text or "Copyright (c) 2025 VoltAgent" not in license_text:
        raise ValidationError("Missing upstream MIT license attribution")
    agents = data.get("agents")
    if not isinstance(agents, list) or not agents:
        raise ValidationError("No curated agents")
    ids = set()
    profile_paths = set()
    for item in agents:
        identifier = item["id"]
        if not ID_PATTERN.fullmatch(identifier) or identifier in ids:
            raise ValidationError(f"Invalid or duplicate agent ID: {identifier}")
        ids.add(identifier)
        upstream_path = item["upstream_path"]
        expected_source = f"vendor/voltagent-subagents/{upstream_path}"
        if (not upstream_path.startswith("categories/") or ".." in Path(upstream_path).parts
                or Path(upstream_path).name != f"{identifier}.md"
                or item["vendored_path"] != expected_source):
            raise ValidationError(f"Unsafe upstream location: {identifier}")
        vendor_file = root / expected_source
        digest = hashlib.sha256(vendor_file.read_bytes()).hexdigest()
        if not CHECKSUM_PATTERN.fullmatch(item["sha256"]) or digest != item["sha256"]:
            raise ValidationError(f"Source hash mismatch: {identifier}")
        profile_rel = f".claude/agents/aiwf-volt-{identifier}.md"
        if item["profile_path"] != profile_rel or profile_rel in profile_paths:
            raise ValidationError(f"Unsafe or duplicate agent profile: {identifier}")
        profile_paths.add(profile_rel)
        profile_file = root / profile_rel
        frontmatter, body = _read_frontmatter(profile_file)
        if set(frontmatter) != {"name", "description", "tools", "model"}:
            raise ValidationError(f"Unexpected profile metadata: {identifier}")
        if frontmatter["name"] != f"aiwf-volt-{identifier}" or frontmatter["model"] != "inherit":
            raise ValidationError(f"Invalid profile identity/model: {identifier}")
        if not frontmatter["description"] or not body.strip():
            raise ValidationError(f"Empty profile: {identifier}")
        expected_tools = WRITE_TOOLS if item["mode"] == "write" else READ_TOOLS if item["mode"] == "read" else None
        tools = {part.strip() for part in frontmatter["tools"].split(",")}
        if expected_tools is None or tools != expected_tools or len(frontmatter["tools"].split(",")) != len(tools):
            raise ValidationError(f"Unexpected tool permissions: {identifier}")
        if item["owner"] not in {
            "orchestrator-intake", "developer", "qa-tester", "security-engineer", "solution-architect"
        } or item["gate"] not in {"0", "2", "4", "5", "7"}:
            raise ValidationError(f"Unknown core gate owner: {identifier}")
        if data["source_commit"] not in body or "VoltAgent" not in body:
            raise ValidationError(f"Missing source attribution: {identifier}")
        if "AI Workflow" not in body:
            raise ValidationError(f"Missing primary workflow boundary: {identifier}")
    return data


def install(target: Path, selected: list[str], dry_run: bool = False, root: Path = ROOT) -> list[str]:
    """Preflight collisions before creating any agent files; never overwrite other work."""
    catalog = verify(root)
    if target.is_symlink() or not target.is_dir():
        raise ValidationError(f"Target must be an existing non-symlink project directory: {target}")
    known = {item["id"]: item for item in catalog["agents"]}
    if not selected or len(selected) != len(set(selected)):
        raise ValidationError("Specify unique agent IDs")
    unknown = set(selected) - set(known)
    if unknown:
        raise ValidationError(f"Unknown agent IDs: {sorted(unknown)}")
    claude_dir = target / ".claude"
    agent_dir = claude_dir / "agents"
    for parent in (claude_dir, agent_dir):
        if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
            raise ValidationError(f"Unsafe destination directory: {parent}")
    actions = []
    for identifier in selected:
        original = root / known[identifier]["profile_path"]
        destination = agent_dir / original.name
        if destination.is_symlink():
            raise ValidationError(f"Refusing destination symlink: {destination}")
        if destination.exists():
            if not destination.is_file() or destination.read_bytes() != original.read_bytes():
                raise ValidationError(f"Refusing to overwrite changed agent: {destination}")
            actions.append(f"UNCHANGED {destination}")
        else:
            actions.append(f"{'DRY-RUN' if dry_run else 'INSTALLED'} {destination}")
    if not dry_run:
        agent_dir.mkdir(parents=True, exist_ok=True)
        for identifier in selected:
            source = root / known[identifier]["profile_path"]
            destination = agent_dir / source.name
            if not destination.exists():
                with destination.open("xb") as stream:
                    stream.write(source.read_bytes())
    return actions


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    command = parser.add_subparsers(dest="command", required=True)
    command.add_parser("verify", help="Validate pinned source and all adapted profiles")
    command.add_parser("list", help="List verified, curated subagents")
    installer = command.add_parser("install", help="Copy selected profiles into an existing project")
    installer.add_argument("--target", type=Path, required=True, help="Existing target project directory")
    choice = installer.add_mutually_exclusive_group(required=True)
    choice.add_argument("--agents", nargs="+", help="Curated agent IDs")
    choice.add_argument("--all", action="store_true", help="Explicitly select all curated profiles")
    installer.add_argument("--dry-run", action="store_true", help="Print prospective writes only")
    args = parser.parse_args()
    try:
        manifest = verify()
        if args.command == "verify":
            print(f"PASS: {len(manifest['agents'])} pinned VoltAgent references and adapters")
        elif args.command == "list":
            for item in manifest["agents"]:
                print(f"{item['id']}: {item['purpose']} ({item['owner']} gate {item['gate']}; {item['mode']})")
        elif args.command == "install":
            names = [item["id"] for item in manifest["agents"]] if args.all else args.agents
            print("\n".join(install(args.target, names, args.dry_run)))
    except (ValidationError, OSError, KeyError, ValueError) as exc:
        parser.exit(1, f"FAIL: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
