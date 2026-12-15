#!/usr/bin/env python3
"""Enumerate owner-scoped skill capabilities from the authoritative registry.

This is discovery only. It never selects all specialists or dispatches workers.
"""

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "skills-index/SKILL-REGISTRY.json"


def describe_roles(registry, requested=None):
    core = {row["id"]: row for row in registry["skills"] if row["kind"] == "core"}
    if requested and requested not in core:
        raise ValueError(f"Unknown canonical role: {requested}")
    roles = {}
    for role_id in (sorted(core) if requested is None else (requested,)):
        role = core[role_id]
        attached = [
            {
                "id": item["id"],
                "kind": item["kind"],
                "gate": item["gate"],
                "path": item["path"],
                "requires": item["requires"],
                "trigger": item["trigger"],
            }
            for item in registry["skills"] if item["owner"] == role_id and item["id"] != role_id
        ]
        roles[role_id] = {
            "gate": role["gate"],
            "core_skill": role["path"],
            "specialists_and_tools": sorted(attached, key=lambda item: item["id"]),
        }
    return roles


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--role", help="one exact canonical role ID")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    args = parser.parse_args()
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    try:
        roles = describe_roles(registry, args.role)
    except ValueError as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps({"catalog_skills": len(registry["skills"]),
                          "roles": roles, "host_availability": "NOT_VERIFIED",
                          "dispatch_authorized": False}, indent=2))
        return
    for role, info in roles.items():
        print(f"Gate {info['gate']} — {role}: {info['core_skill']}")
        for item in info["specialists_and_tools"]:
            print(f"    [{item['kind']}] {item['id']} — {item['path']}")
        if not info["specialists_and_tools"]:
            print("    No additional specialist; the canonical core skill owns this role.")
    print("Catalog lookup only: filter by the actual task, risk, dependencies and host availability.")


if __name__ == "__main__":
    main()
