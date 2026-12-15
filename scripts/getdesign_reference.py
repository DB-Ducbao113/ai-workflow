#!/usr/bin/env python3
"""Inspect and import pinned, MIT-licensed DESIGN.md references without running remote code."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[1]
CATALOG = "integrations/getdesign-md/catalog.json"
SLUG = re.compile(r"[a-z0-9][a-z0-9._-]{0,79}\Z")
SHA = re.compile(r"[0-9a-f]{40}\Z")
HASH = re.compile(r"[0-9a-f]{64}\Z")


class ReferenceError(ValueError):
    """Failed pinned reference and destination checks."""


def load_catalog(root: Path = ROOT) -> dict:
    data = json.loads((root / CATALOG).read_text(encoding="utf-8"))
    if (data.get("schema_version") != 1
            or data.get("repository") != "https://github.com/VoltAgent/awesome-design-md"
            or data.get("license") != "MIT"
            or not SHA.fullmatch(data.get("commit", ""))):
        raise ReferenceError("Unrecognized source catalog")
    designs = data.get("designs")
    if not isinstance(designs, dict) or not designs:
        raise ReferenceError("Empty design inventory")
    for slug, digest in designs.items():
        if not SLUG.fullmatch(slug) or slug in {".", ".."} or ".." in slug or not HASH.fullmatch(digest):
            raise ReferenceError("Invalid catalog entry")
    return data


def verify_source(source: Path, catalog: dict) -> None:
    if source.is_symlink() or not source.is_dir():
        raise ReferenceError("Source must be an existing non-symlink checkout")
    outcome = subprocess.run(
        ["git", "-C", str(source), "rev-parse", "HEAD"],
        capture_output=True, text=True, check=False,
    )
    if outcome.returncode != 0 or outcome.stdout.strip() != catalog["commit"]:
        raise ReferenceError("Source checkout is not at the catalog's pinned commit")
    license_file = source / "LICENSE"
    if license_file.is_symlink() or not license_file.is_file():
        raise ReferenceError("Missing source license")
    license_text = license_file.read_text(encoding="utf-8")
    if "MIT License" not in license_text or "Copyright (c) 2026 VoltAgent" not in license_text:
        raise ReferenceError("Unexpected source license attribution")


def checked_reference(source: Path, catalog: dict, slug: str) -> bytes:
    if slug not in catalog["designs"]:
        raise ReferenceError(f"Unknown reference: {slug}")
    directory = source / "design-md" / slug
    target = directory / "DESIGN.md"
    if directory.is_symlink() or target.is_symlink() or not target.is_file():
        raise ReferenceError(f"Missing or unsafe reference: {slug}")
    content = target.read_bytes()
    if hashlib.sha256(content).hexdigest() != catalog["designs"][slug]:
        raise ReferenceError(f"Reference checksum mismatch: {slug}")
    if not content.strip() or len(content) > 250_000:
        raise ReferenceError(f"Empty or unexpectedly large reference: {slug}")
    return content


def import_reference(source: Path, slug: str, target: Path, *, dry_run=False, root=ROOT) -> list[str]:
    catalog = load_catalog(root)
    verify_source(source, catalog)
    original = checked_reference(source, catalog, slug)
    if target.is_symlink() or not target.is_dir():
        raise ReferenceError("Destination must be an existing non-symlink project directory")
    dest_dir = target / "design-references"
    if dest_dir.is_symlink() or (dest_dir.exists() and not dest_dir.is_dir()):
        raise ReferenceError("Unsafe design-references destination")
    evidence = (
        "# Design reference provenance\n\n"
        f"- Source: {catalog['repository']}/blob/{catalog['commit']}/design-md/{slug}/DESIGN.md\n"
        f"- Pinned revision: `{catalog['commit']}`\n"
        f"- SHA-256: `{catalog['designs'][slug]}`\n"
        "- License: VoltAgent MIT; see LICENSE-VoltAgent.txt.\n"
        "- Status: Third-party analysis for inspiration, not the referenced company's official design system.\n"
        "- Reuse: Derive your own project tokens and components; do not copy logos, artwork, or trademark identity.\n"
        "- Authority: Project DESIGN.md and approved product design direction take precedence.\n"
    ).encode("utf-8")
    files = [
        (dest_dir / f"{slug}.DESIGN.md", original),
        (dest_dir / f"{slug}.SOURCE.md", evidence),
        (dest_dir / "LICENSE-VoltAgent.txt", (source / "LICENSE").read_bytes()),
    ]
    results = []
    for path, content in files:
        if path.is_symlink() or (path.exists() and (not path.is_file() or path.read_bytes() != content)):
            raise ReferenceError(f"Refusing to replace existing content: {path}")
        results.append(f"{'UNCHANGED' if path.exists() else 'DRY-RUN' if dry_run else 'IMPORTED'} {path}")
    if not dry_run:
        dest_dir.mkdir(parents=True, exist_ok=True)
        for path, content in files:
            if not path.exists():
                with path.open("xb") as stream:
                    stream.write(content)
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    choices = parser.add_subparsers(dest="command", required=True)
    choices.add_parser("list", help="List pinned catalog slugs without fetching or executing anything")
    verify = choices.add_parser("verify", help="Check pinned local checkout, license and all 134 references")
    verify.add_argument("--source", required=True, type=Path)
    inspect = choices.add_parser("inspect", help="Print provenance and top-level design token families")
    inspect.add_argument("--source", required=True, type=Path)
    inspect.add_argument("--slug", required=True)
    imp = choices.add_parser("import", help="Copy one reviewed reference and its attribution to a project")
    imp.add_argument("--source", required=True, type=Path)
    imp.add_argument("--slug", required=True)
    imp.add_argument("--target", required=True, type=Path)
    imp.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        catalog = load_catalog()
        if args.command == "list":
            print("\n".join(sorted(catalog["designs"])))
        elif args.command == "verify":
            verify_source(args.source, catalog)
            for slug in catalog["designs"]:
                checked_reference(args.source, catalog, slug)
            print(f"PASS: {len(catalog['designs'])} pinned DESIGN.md files and MIT attribution")
        elif args.command == "inspect":
            verify_source(args.source, catalog)
            content = checked_reference(args.source, catalog, args.slug).decode("utf-8")
            families = re.findall(r"^([a-zA-Z][a-zA-Z0-9_-]*):\s*$", content, re.MULTILINE)
            print(json.dumps({"slug": args.slug, "source_commit": catalog["commit"],
                              "sha256": catalog["designs"][args.slug],
                              "top_level_sections": families,
                              "bytes": len(content.encode("utf-8"))}, indent=2))
        else:
            print("\n".join(import_reference(args.source, args.slug, args.target, dry_run=args.dry_run)))
    except (ReferenceError, OSError, KeyError, UnicodeError, ValueError) as exc:
        parser.exit(1, f"FAIL: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
