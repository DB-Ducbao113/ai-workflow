#!/usr/bin/env python3
"""Fail-closed preflight for scoped worker operations (host must invoke it)."""
import argparse
import json
from pathlib import Path


SENSITIVE = {"deploy", "publish", "schema-migrate", "secret-read", "delete"}


def check(policy, worker, operation, target):
    if not isinstance(policy, dict) or not isinstance(policy.get("workers"), dict):
        return False, "invalid policy"
    entry = policy["workers"].get(worker)
    if not isinstance(entry, dict) or entry.get("status") != "active":
        return False, "worker not active"
    if operation not in entry.get("operations", []):
        return False, "operation not allowed"
    if operation in SENSITIVE and operation not in policy.get("approved_operations", []):
        return False, "sensitive operation lacks approval"
    if not isinstance(target, str) or not target.startswith("/"):
        return False, "target must be absolute"
    path = Path(target).resolve(strict=False)
    scopes = entry.get("write_paths", []) if operation in {"write", "delete", "schema-migrate"} else entry.get("read_paths", [])
    if not isinstance(scopes, list) or not scopes:
        return False, "no path scope"
    for scope in scopes:
        if not isinstance(scope, str) or not scope.startswith("/"):
            continue
        root = Path(scope).resolve(strict=False)
        if path == root or root in path.parents:
            return True, "allowed"
    return False, "target outside scope"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("policy", type=Path)
    parser.add_argument("--worker", required=True)
    parser.add_argument("--operation", required=True)
    parser.add_argument("--target", required=True)
    args = parser.parse_args()
    try:
        policy = json.loads(args.policy.read_text(encoding="utf-8"))
        allowed, reason = check(policy, args.worker, args.operation, args.target)
    except (OSError, ValueError, TypeError) as exc:
        allowed, reason = False, f"policy unreadable: {type(exc).__name__}"
    print(json.dumps({"allowed": allowed, "reason": reason}))
    return 0 if allowed else 2


if __name__ == "__main__":
    raise SystemExit(main())
