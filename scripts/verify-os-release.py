#!/usr/bin/env python3
"""Fail closed on missing OS behavioral evaluations and release evidence.

This is a structural verifier. Host session and human grader identities are
declared evidence, not cryptographic attestations.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_CASES = {f"WT-{number:02d}" for number in range(1, 16)}
REQUIRED_RELEASE_GATES = {"gate-0", "gate-7", "gate-8"}


def hash_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def file_evidence(root, record, label, errors):
    if not isinstance(record, dict) or not isinstance(record.get("path"), str):
        errors.append(f"{label}: evidence path is missing")
        return
    try:
        path = (root / record["path"]).resolve()
        if not path.is_relative_to(root.resolve()) or not path.is_file() or path.stat().st_size == 0:
            raise ValueError("not a nonempty repository-local file")
        if hash_file(path) != record.get("sha256"):
            raise ValueError("SHA-256 mismatch")
    except (OSError, ValueError) as exc:
        errors.append(f"{label}: {exc}")


def recorded_evals(root, version, errors):
    """Require the owner-facing result log to agree with the release manifest."""
    try:
        lines = (root / "docs/EVALS.md").read_text(encoding="utf-8").splitlines()
    except OSError:
        errors.append("docs/EVALS.md release results log is missing")
        return
    rows = []
    for line in lines:
        if line.startswith("|") and line.endswith("|"):
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if cells and cells[0] == version:
                rows.append(cells)
    if len(rows) != 1 or len(rows[0]) != 18:
        errors.append("docs/EVALS.md must contain one complete release-version results row")
    elif not rows[0][1] or any(result != "PASS" for result in rows[0][2:17]):
        errors.append("docs/EVALS.md has unrun/failed WT cases for this release version")


def verify_source_revision(root, evaluated_revision, errors):
    """Allow a manifest-only follow-up commit without weakening source identity."""
    if not isinstance(evaluated_revision, str) or not re.fullmatch(r"[0-9a-fA-F]{40,64}", evaluated_revision):
        errors.append("eval source_revision must be a full Git commit SHA")
        return
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root,
                          capture_output=True, text=True)
    if head.returncode != 0:
        errors.append("cannot determine current release commit")
        return
    if evaluated_revision == head.stdout.strip():
        return
    ancestor = subprocess.run(["git", "merge-base", "--is-ancestor", evaluated_revision, "HEAD"],
                              cwd=root, capture_output=True, text=True)
    if ancestor.returncode != 0:
        errors.append("eval source_revision is not an ancestor of the release commit")
        return
    delta = subprocess.run(["git", "diff", "--name-only", evaluated_revision, "HEAD", "--"],
                           cwd=root, capture_output=True, text=True)
    if delta.returncode != 0:
        errors.append("cannot compare evaluated source with release commit")
    elif set(delta.stdout.splitlines()) - {"docs/evals/release-manifest.json"}:
        errors.append("source changed after the evaluated commit; rerun current-source evaluations")


def verify(root, data, version=None):
    errors = []
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        return ["release manifest requires schema_version=1"]
    if not isinstance(data.get("os_version"), str) or not data["os_version"].strip():
        errors.append("OS version is missing")
    if version and data.get("os_version") != version:
        errors.append(f"tag version {version} differs from manifest version")
    recorded_evals(root, data.get("os_version"), errors)
    if not isinstance(data.get("host"), str) or not data["host"].strip():
        errors.append("tested host/configuration is missing")
    verify_source_revision(root, data.get("source_revision"), errors)

    cases = data.get("cases")
    if not isinstance(cases, list):
        cases = []
        errors.append("behavioral evaluation case inventory is missing")
    ids = [case.get("id") for case in cases if isinstance(case, dict)]
    if len(cases) != len(ids) or any(not isinstance(case_id, str) for case_id in ids):
        errors.append("behavioral evaluation cases are malformed or duplicated")
    elif len(ids) != len(set(ids)):
        errors.append("behavioral evaluation cases are malformed or duplicated")
    if not all(isinstance(case_id, str) for case_id in ids) or set(
            case_id for case_id in ids if isinstance(case_id, str)) != REQUIRED_CASES:
        errors.append("WT-01 through WT-15 must each appear exactly once")
    sessions, case_evidence = set(), set()
    for case in cases:
        if not isinstance(case, dict):
            continue
        identifier = str(case.get("id", "unknown"))
        if case.get("result") != "PASS":
            errors.append(f"{identifier}: result is not PASS")
        session = case.get("session_id")
        if not isinstance(session, str) or not session.strip() or session in sessions:
            errors.append(f"{identifier}: fresh unique session identity is missing")
        else:
            sessions.add(session)
        if not isinstance(case.get("checker"), str) or not case["checker"].strip() or \
                case.get("checker") == case.get("executor"):
            errors.append(f"{identifier}: independent checker identity is missing")
        if not isinstance(case.get("executor"), str) or not case["executor"].strip():
            errors.append(f"{identifier}: executor identity is missing")
        receipt = case.get("evidence")
        receipt_path = receipt.get("path") if isinstance(receipt, dict) else None
        if isinstance(receipt_path, str):
            if receipt_path in case_evidence:
                errors.append(f"{identifier}: a case-specific evidence file is required")
            case_evidence.add(receipt_path)
        file_evidence(root, case.get("evidence"), identifier, errors)

    file_evidence(root, data.get("artifact"), "release artifact", errors)
    file_evidence(root, data.get("prepublication_check"), "prepublication readiness", errors)
    file_evidence(root, data.get("publication_authorization"), "specific publication authority", errors)
    task_relative = data.get("release_task")
    if not isinstance(task_relative, str) or not task_relative:
        errors.append("release task ledger path is missing")
        return errors
    task = (root / task_relative).resolve()
    if not task.is_relative_to((root / "tasks").resolve()) or not task.is_dir():
        errors.append("release task must be an existing repository-local tasks/ folder")
        return errors
    try:
        plan = json.loads((task / "loop-plan.json").read_text(encoding="utf-8"))
        ledger = json.loads((task / "loop-state.json").read_text(encoding="utf-8"))
        nodes = {node["id"] for node in plan["nodes"]}
        if not REQUIRED_RELEASE_GATES <= nodes:
            errors.append("release plan lacks required Gate 0, Gate 7 or Gate 8")
        for name in ("gate-0", "gate-7"):
            row = ledger["nodes"].get(name, {})
            if row.get("state") != "PASS" or not isinstance(row.get("gate_verification"), dict):
                errors.append(f"{name}: canonical verifier-backed PASS is missing")
        # Gate 8 is completed AFTER actual publication, so its PASS is not a
        # prerequisite for a pre-publication tag audit. All upstream work must
        # be accepted and the only remaining action must be that Gate itself.
        for name, row in ledger["nodes"].items():
            if name not in {"gate-8", "closure"} and row.get("state") != "PASS":
                errors.append(f"{name}: upstream release prerequisite is not PASS")
        gate8 = ledger["nodes"].get("gate-8", {})
        closure = ledger["nodes"].get("closure", {})
        queue = subprocess.run(
            [sys.executable, str(root / "scripts/execution-loop.py"), str(task), "next"],
            cwd=root, capture_output=True, text=True,
        )
        if queue.returncode != 0:
            errors.append("release task queue failed structural or evidence revalidation")
        else:
            outcome = json.loads(queue.stdout)
            if gate8.get("state") == "PENDING" and closure.get("state") == "PENDING":
                if outcome != {"decision": "CONTINUE", "actions": [
                        {"node": "gate-8", "action": "RUN_CHECK", "worker": None}]}:
                    errors.append("prepublication queue has outstanding work beyond Gate 8")
            elif gate8.get("state") == "PASS" and closure.get("state") == "PASS":
                if not isinstance(gate8.get("gate_verification"), dict) or outcome.get("decision") != "COMPLETE":
                    errors.append("postpublication Gate 8 or closure is not verified")
            else:
                errors.append("Gate 8 and closure must be pending prepublication or both PASS after publication")
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        errors.append(f"release task ledger is invalid: {type(exc).__name__}: {exc}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--version", help="Version from the release tag without its leading v")
    args = parser.parse_args()
    try:
        data = json.loads(args.manifest.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(json.dumps({"decision": "BLOCKED", "errors": [f"release manifest missing/invalid: {exc}"]}))
        return 2
    errors = verify(ROOT, data, args.version)
    print(json.dumps({"decision": "BLOCKED" if errors else "ELIGIBLE",
                      "errors": errors}, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
