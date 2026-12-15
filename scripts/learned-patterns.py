#!/usr/bin/env python3
"""Opt-in project-scoped engineering lessons; no transcript capture or hooks.

Inspired by ECC's atomic, scoped instincts, with stricter review boundaries:
recorded observations are never automatically promoted to active skills,
global instructions or other projects. No source code/prompt bodies stored.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import tempfile

HERE = Path(__file__).resolve().parents[1]
DEFAULT_STORE = HERE / ".aco-learning/lessons.json"
PROJECT = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._-]{0,63}$")
RECEIPT = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._:/-]{0,119}$")
SECRET = re.compile(
    r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|"
    r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{25,}\b|"
    r"\bsk-(?:proj-)?[A-Za-z0-9_-]{30,}\b|"
    r"\bAIza[0-9A-Za-z_-]{35}\b|"
    r"\bAKIA[A-Z0-9]{16}\b"
)
MAX_RECORDS = 5000
MAX_BYTES = 4 * 1024 * 1024
MAX_EVIDENCE_BYTES = 1024 * 1024


class LearningError(Exception):
    pass


def valid_text(value: str, kind: str, limit=240) -> str:
    if not 8 <= len(value) <= limit or any(ord(x) < 32 for x in value):
        raise LearningError(kind + " must be 8.." + str(limit) + " printable characters")
    if SECRET.search(value) or "-----BEGIN" in value or "https://" in value or "http://" in value:
        raise LearningError(kind + " might contain source/secret/remote content")
    return value


def valid_name(value: str, pattern, kind: str) -> str:
    if not pattern.fullmatch(value):
        raise LearningError("Invalid " + kind)
    return value


def record_key(trigger: str, practice: str) -> str:
    return hashlib.sha256((trigger.casefold().strip() + "\0" +
                           practice.casefold().strip()).encode()).hexdigest()[:20]


def evidence_record(root: Path, evidence_file: Path) -> dict:
    """Attest to existing local bytes without storing the original content.

    This is a *file presence/digest* check. It does not authenticate the
    claimed reviewer, prove the file's assertions, or grant a gate PASS.
    """
    if evidence_file is None or root is None:
        raise LearningError("A concrete evidence file and workspace root are required")
    root_input = Path(root).absolute()
    root = root_input.resolve()
    original = Path(evidence_file)
    target = original if original.is_absolute() else root_input / original
    for item in (target, *target.parents):
        if item in (root_input, root):
            break
        if item.is_symlink():
            raise LearningError("Evidence symlinks are not allowed")
    target = target.resolve()
    if not target.is_relative_to(root) or not target.is_file():
        raise LearningError("Evidence must be a local file inside the selected workspace")
    try:
        mode = target.stat()
        if not stat.S_ISREG(mode.st_mode) or not 0 < mode.st_size <= MAX_EVIDENCE_BYTES:
            raise LearningError("Evidence must be a nonempty regular file within size limits")
        payload = target.read_bytes()
        if len(payload) != mode.st_size:
            raise LearningError("Evidence changed while being read")
    except OSError as exc:
        raise LearningError("Evidence is unavailable") from exc
    return {
        "path": target.relative_to(root).as_posix(),
        "sha256": hashlib.sha256(payload).hexdigest(),
        "size": len(payload),
    }


def verify_existing_evidence(root: Path, record: dict) -> None:
    if not isinstance(record, dict) or not isinstance(record.get("path"), str):
        raise LearningError("Evidence record is incomplete")
    now = evidence_record(root, Path(record["path"]))
    if now != record:
        raise LearningError("Evidence changed since the recorded review/observation")


def open_store(path: Path) -> dict:
    if path.is_symlink():
        raise LearningError("Learning store symlink is forbidden")
    if not path.exists():
        return {"schema_version": 1, "patterns": []}
    if path.stat().st_size > MAX_BYTES:
        raise LearningError("Learning store exceeds size limit")
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError, UnicodeError) as exc:
        raise LearningError("Invalid learning store") from exc
    if (not isinstance(data, dict) or data.get("schema_version") != 1 or
            not isinstance(data.get("patterns"), list) or
            len(data["patterns"]) > MAX_RECORDS):
        raise LearningError("Unsupported learning store schema")
    return data


def save(path: Path, data: dict):
    if path.is_symlink() or path.parent.is_symlink():
        raise LearningError("Learning store symlink is forbidden")
    payload = json.dumps(data, indent=2, ensure_ascii=True, sort_keys=True) + "\n"
    if len(payload.encode()) > MAX_BYTES:
        raise LearningError("Learning store exceeds size limit")
    path.parent.mkdir(parents=True, exist_ok=True)
    # Use create-only temporary file + atomic rename; do not leak private
    # lessons by writing a world-readable intermediate file.
    descriptor, temporary = tempfile.mkstemp(prefix=".lessons-", dir=path.parent)
    try:
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as out:
            out.write(payload)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def add(data: dict, *, project: str, trigger: str, practice: str,
        receipt: str, basis: str, evidence_file: Path,
        evidence_root: Path) -> dict:
    project = valid_name(project, PROJECT, "project")
    receipt = valid_name(receipt, RECEIPT, "receipt")
    trigger, practice = valid_text(trigger, "trigger"), valid_text(practice, "practice", 400)
    proof = evidence_record(evidence_root, evidence_file)
    key = record_key(trigger, practice)
    rows = data["patterns"]
    row = next((x for x in rows if x["project"] == project and x["id"] == key), None)
    if row is None:
        if len(rows) >= MAX_RECORDS:
            raise LearningError("Learning store record limit exceeded")
        row = {"id": key, "project": project, "trigger": trigger, "practice": practice,
               "status": "proposed", "observations": [], "review": None}
        rows.append(row)
    if row["status"] != "proposed":
        raise LearningError("Reviewed/rejected pattern is immutable; create a revised rule")
    if any(obs["receipt"] == receipt for obs in row["observations"]):
        return {"id": key, "change": "duplicate-ignored", "evidence_count": len(row["observations"])}
    if len(row["observations"]) >= 32:
        raise LearningError("Observation cap reached; send for review")
    row["observations"].append({"receipt": receipt, "basis": basis,
                                "evidence": proof})
    return {"id": key, "change": "added", "evidence_count": len(row["observations"])}


def review(data: dict, *, project: str, identifier: str, decision: str,
           reviewer: str, evidence: str, evidence_file: Path,
           evidence_root: Path) -> dict:
    valid_name(project, PROJECT, "project")
    valid_name(reviewer, PROJECT, "reviewer")
    valid_name(evidence, RECEIPT, "review evidence")
    row = next((x for x in data["patterns"]
                if x["project"] == project and x["id"] == identifier), None)
    if row is None:
        raise LearningError("Pattern not found in specified project")
    if row["status"] != "proposed":
        raise LearningError("Pattern already reviewed; cannot overwrite past verdict")
    if not row["observations"]:
        raise LearningError("Cannot review without evidence")
    for observation in row["observations"]:
        verify_existing_evidence(evidence_root, observation.get("evidence"))
    proof = evidence_record(evidence_root, evidence_file)
    if proof["sha256"] in {
            x["evidence"]["sha256"] for x in row["observations"]}:
        raise LearningError("A review must use a distinct evidence artifact")
    row["status"] = "accepted" if decision == "accept" else "rejected"
    row["review"] = {"reviewer": reviewer, "evidence_ref": evidence,
                     "decision": decision, "evidence": proof}
    return {"id": identifier, "status": row["status"],
            "note": "Review label is not authenticated; not a gate PASS or globally active skill"}


def proposals(data: dict, *, evidence_root: Path, minimum: int = 2) -> list[dict]:
    # A candidate requires evidence from distinct projects AND distinct
    # review artifacts. These are still editable metadata, not proof of
    # authenticated human independence or permission to change a global skill.
    by_id = {}
    for row in data["patterns"]:
        if row["status"] == "accepted":
            for obs in row["observations"]:
                verify_existing_evidence(evidence_root, obs.get("evidence"))
            verify_existing_evidence(evidence_root, (row.get("review") or {}).get("evidence"))
            by_id.setdefault(row["id"], {})[row["project"]] = row["review"]["evidence"]["sha256"]
    return [{"id": key, "accepted_projects": sorted(projects),
             "state": "manual-global-review-required"}
            for key, projects in sorted(by_id.items())
            if len(projects) >= minimum and len(set(projects.values())) >= minimum]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", type=Path, default=DEFAULT_STORE)
    parser.add_argument("--evidence-root", type=Path, default=Path.cwd(),
                        help="Project workspace containing actual evidence; hashes are verified")
    sub = parser.add_subparsers(dest="op", required=True)
    record = sub.add_parser("record", help="Explicit small verified lesson; no chat log capture")
    record.add_argument("--project", required=True)
    record.add_argument("--trigger", required=True)
    record.add_argument("--practice", required=True)
    record.add_argument("--receipt", required=True,
                        help="Sanitized reference to existing review/QA evidence, not content")
    record.add_argument("--evidence-file", type=Path, required=True,
                        help="A real nonempty evidence artifact inside --evidence-root")
    record.add_argument("--basis", choices=("user-correction", "verified-test", "review"), required=True)
    summary = sub.add_parser("list")
    summary.add_argument("--project", required=True)
    assess = sub.add_parser("review", help="Human/owner review without activating skill")
    assess.add_argument("--project", required=True)
    assess.add_argument("--id", required=True)
    assess.add_argument("--decision", choices=("accept", "reject"), required=True)
    assess.add_argument("--reviewer", required=True)
    assess.add_argument("--evidence", required=True)
    assess.add_argument("--evidence-file", type=Path, required=True,
                        help="Independent review record distinct from original evidence")
    sub.add_parser("suggest-global", help="Candidates only, never automatic promotion")
    args = parser.parse_args(argv)
    try:
        data = open_store(args.store)
        if args.op == "record":
            result = add(data, project=args.project, trigger=args.trigger,
                         practice=args.practice, receipt=args.receipt, basis=args.basis,
                         evidence_file=args.evidence_file, evidence_root=args.evidence_root)
            save(args.store, data)
        elif args.op == "review":
            result = review(data, project=args.project, identifier=args.id,
                            decision=args.decision, reviewer=args.reviewer,
                            evidence=args.evidence, evidence_file=args.evidence_file,
                            evidence_root=args.evidence_root)
            save(args.store, data)
        elif args.op == "list":
            valid_name(args.project, PROJECT, "project")
            result = [{"id": x["id"], "trigger": x["trigger"],
                       "status": x["status"], "evidence_count": len(x["observations"])}
                      for x in data["patterns"] if x["project"] == args.project]
        else:
            result = proposals(data, evidence_root=args.evidence_root)
    except (LearningError, OSError) as exc:
        print("LEARNING_BLOCKED:", str(exc))
        return 2
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
