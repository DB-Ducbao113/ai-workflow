#!/usr/bin/env python3
"""Offline-first, evidence-bound hackathon rehearsal/contest preflight.

This local tool neither authenticates event organizers/reviewers nor
replaces Agent Company OS gates. It never runs submitted code, calls
remote services, changes Git branches or submits competition work.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from functools import wraps
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

if os.name == "nt":
    import msvcrt
else:
    import fcntl

SCHEMA = 1
EVIDENCE_LIMIT = 100 * 1024 * 1024
STATE_LIMIT = 1024 * 1024
CASE_ID = re.compile(r"^AC-[0-9]{2,3}$")
PRIVATE_NAME = re.compile(
    r"(?:^|/)(?:\.env(?:\..+)?|id_rsa|id_ed25519|service_account\.json|"
    r"service-account\.json|credentials\.json)(?:$|/)|"
    r"\.(?:map|pem|p12|pfx|jks|keystore|symbols)$", re.I
)
SECRET_PATTERNS = (
    re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(rb"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{25,}\b"),
    re.compile(rb"\bsk-(?:proj-)?[A-Za-z0-9_-]{30,}\b"),
    re.compile(rb"\bAIza[0-9A-Za-z_-]{35}\b"),
    re.compile(rb"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
)
ARTIFACTS = ("demo", "runbook", "pitch", "fallback")
DOC_EXTENSIONS = {".html", ".htm", ".md", ".txt", ".pdf", ".png", ".jpg",
                  ".jpeg", ".webp", ".mp4", ".webm"}
SCHEDULE = (
    ("brief", 0, 2, "Sponsor prompt, exact scope and constraints"),
    ("contract", 2, 4, "Minimal architecture, storyboard and cases"),
    ("build", 4, 13, "One integrated vertical slice"),
    ("integration", 13, 18, "Real E2E, failure/retry/offline tests"),
    ("hardening", 18, 21, "Fix defects, stable demo and security"),
    ("pitch", 21, 23, "Rehearse with a truthful fallback"),
    ("submission", 23, 24, "Final preflight; organizer submit separately"),
)


class KitError(Exception):
    pass


def sha(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def check_text(value: str, name: str, maximum: int = 700) -> str:
    if not isinstance(value, str) or not 4 <= len(value.strip()) <= maximum:
        raise KitError(name + " must have 4.." + str(maximum) + " characters")
    if any(ord(c) < 32 for c in value):
        raise KitError(name + " must not include control characters")
    if any(pattern.search(value.encode()) for pattern in SECRET_PATTERNS):
        raise KitError(name + " contains a possible credential")
    return value.strip()


def path_in_workspace(root: Path, user_path: str | Path) -> Path:
    base = root.resolve(strict=True)
    submitted = Path(user_path)
    candidate = submitted if submitted.is_absolute() else base / submitted
    # Reject symlinks in any target component. A symlink may point back
    # inside the workspace today and outside it tomorrow.
    probe = candidate.absolute()
    if any(part.is_symlink() for part in (probe, *probe.parents)
           if part != base and part != base.parent):
        raise KitError("Symlink in evidence/artifact path")
    try:
        path = candidate.resolve(strict=True)
    except (OSError, RuntimeError) as exc:
        raise KitError("Evidence is missing or inaccessible") from exc
    if not path.is_relative_to(base) or not path.is_file():
        raise KitError("File is missing or outside the workspace")
    if path.is_relative_to(base / ".hackathon") or path.is_relative_to(base / ".git"):
        raise KitError("Internal session/Git files cannot be used as evidence")
    mode = path.stat()
    if not stat.S_ISREG(mode.st_mode) or not 0 < mode.st_size <= EVIDENCE_LIMIT:
        raise KitError("Evidence must be a nonempty regular file within size limit")
    return path


def snapshot(root: Path, source: str | Path) -> dict:
    path = path_in_workspace(root, source)
    contents = path.read_bytes()
    return {"path": path.relative_to(root.resolve()).as_posix(),
            "sha256": sha(contents), "size": len(contents)}


def current_snapshot(root: Path, record: object) -> tuple[bool, str]:
    if not isinstance(record, dict) or not isinstance(record.get("path"), str):
        return False, "evidence absent"
    try:
        actual = snapshot(root, record["path"])
    except (KitError, OSError):
        return False, "evidence unavailable"
    recorded_bytes = {key: record.get(key) for key in ("path", "sha256", "size")}
    return ((True, "verified file bytes") if actual == recorded_bytes
            else (False, "evidence modified"))


def evidence_scope_hash(state: dict) -> str:
    """Bind review to the exact rules, brief, test results and deliverables.

    SHA coherence is not authenticated approval or evidence that the
    stated tests actually executed; canonical independent QA remains.
    """
    data = {name: state.get(name) for name in
            ("event", "team_size", "source_revision", "rules",
             "challenge", "acceptance", "artifacts")}
    return sha(json.dumps(data, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=True).encode())


def state_file(root: Path) -> Path:
    return root / ".hackathon/session.json"


@contextmanager
def session_guard(root: Path, *, create: bool = False):
    """Serialize all local session mutations, even from separate CLI processes.

    No claim of protection against an adversarial same-UID process that
    edits files outside this script. A stale lock does not survive process
    exit: it is an OS file lock, not an unowned .lock directory.
    """
    if root.is_symlink():
        raise KitError("Workspace symlink is forbidden")
    if create:
        root.mkdir(parents=True, exist_ok=True)
    elif not state_file(root).is_file():
        raise KitError("No initialized hackathon workspace")
    directory = state_file(root).parent
    if directory.is_symlink():
        raise KitError("Session directory symlink refused")
    directory.mkdir(parents=True, exist_ok=True)
    lock_path = directory / ".lock"
    if lock_path.is_symlink():
        raise KitError("Lock path symlink refused")
    flags = os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(lock_path, flags, 0o600)
    try:
        with os.fdopen(fd, "r+b", closefd=False) as lock:
            if os.name == "nt":
                if lock.seek(0, os.SEEK_END) == 0:
                    lock.write(b"\0")
                    lock.flush()
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
            else:
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                if os.name == "nt":
                    lock.seek(0)
                    msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
    finally:
        os.close(fd)


def synchronized(operation):
    @wraps(operation)
    def wrapped(root: Path, *args, **kwargs):
        with session_guard(root, create=operation.__name__ == "init"):
            return operation(root, *args, **kwargs)
    return wrapped


def read_state(root: Path) -> dict:
    file = state_file(root)
    if file.is_symlink() or file.parent.is_symlink():
        raise KitError("Session file and directory must not be symlinks")
    if not file.exists() or file.stat().st_size > STATE_LIMIT:
        raise KitError("Session missing or too large; use init in a dedicated workspace")
    try:
        state = json.loads(file.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeError) as exc:
        raise KitError("Invalid session state") from exc
    if not isinstance(state, dict) or state.get("schema_version") != SCHEMA:
        raise KitError("Unknown session schema")
    if type(state.get("team_size")) is not int or not 3 <= state["team_size"] <= 5:
        raise KitError("Team size outside expected range")
    if state.get("duration_hours") != 24:
        raise KitError("This version requires a 24-hour session")
    if type(state.get("source_revision")) is not int or state["source_revision"] < 0:
        raise KitError("Malformed source revision")
    if not isinstance(state.get("acceptance"), dict) or not isinstance(state.get("artifacts"), dict):
        raise KitError("Malformed acceptance or artifact state")
    return state


def store_state(root: Path, state: dict) -> None:
    target = state_file(root)
    if target.is_symlink() or target.parent.is_symlink():
        raise KitError("Symlink state store refused")
    target.parent.mkdir(parents=True, exist_ok=True)
    content = (json.dumps(state, indent=2, sort_keys=True, ensure_ascii=True) + "\n").encode()
    if len(content) > STATE_LIMIT:
        raise KitError("Session state exceeds size budget")
    handle, temporary = tempfile.mkstemp(prefix=".session-", dir=target.parent)
    try:
        os.fchmod(handle, 0o600)
        with os.fdopen(handle, "wb") as stream:
            stream.write(content)
        os.replace(temporary, target)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


@synchronized
def init(root: Path, event: str, team_size: int) -> dict:
    if not 3 <= team_size <= 5:
        raise KitError("Competition profile requires 3-5 team members")
    if root.is_symlink():
        raise KitError("Workspace symlink is forbidden")
    root.mkdir(parents=True, exist_ok=True)
    if state_file(root).exists() or state_file(root).is_symlink():
        raise KitError("Existing session must not be overwritten")
    state = {"schema_version": SCHEMA, "event": check_text(event, "event"),
             "duration_hours": 24, "team_size": team_size,
             "rules": None, "challenge": None, "source_revision": 0,
             "acceptance": {},
             "artifacts": {}, "review": None,
             "provenance": "Owner-supplied event facts; official rules unverified",
             "note": "Local preflight is never Gate PASS or submission"}
    store_state(root, state)
    ignore = root / ".hackathon/.gitignore"
    if not ignore.exists():
        ignore.write_text("*\n!.gitignore\n")
    return state


@synchronized
def bind(root: Path, kind: str, filename: str) -> dict:
    state = read_state(root)
    if kind not in ("rules", "challenge"):
        raise KitError("Unknown organizer source kind")
    record = snapshot(root, filename)
    if state[kind] != record:
        state["source_revision"] += 1
        state[kind] = record
    store_state(root, state)
    return state[kind]


@synchronized
def add_acceptance(root: Path, identifier: str, expected: str) -> dict:
    if not CASE_ID.fullmatch(identifier):
        raise KitError("Case ID must be AC-01 through AC-999")
    state = read_state(root)
    if identifier in state["acceptance"]:
        raise KitError("Existing acceptance cannot be silently overwritten")
    state["acceptance"][identifier] = {
        "expected": check_text(expected, "acceptance", 1000),
        "result": "NOT_RUN", "evidence": None, "observed": None}
    store_state(root, state)
    return state["acceptance"][identifier]


@synchronized
def record_case(root: Path, identifier: str, result: str, evidence: str,
                observed: str) -> dict:
    state = read_state(root)
    if identifier not in state["acceptance"]:
        raise KitError("Acceptance ID missing from frozen contract")
    if result not in ("PASS", "FAIL", "BLOCKED"):
        raise KitError("Invalid result")
    source_valid, _ = current_snapshot(root, state.get("challenge"))
    if not source_valid:
        raise KitError("Cannot assert a test without the current challenge source")
    record = snapshot(root, evidence)
    for other, entry in state["acceptance"].items():
        if other != identifier and isinstance(entry, dict):
            other_evidence = entry.get("evidence")
            if isinstance(other_evidence, dict) and other_evidence.get("sha256") == record["sha256"]:
                raise KitError("Test evidence must be distinct for each acceptance case")
    state["acceptance"][identifier].update({
        "result": result, "evidence": record,
        "observed": check_text(observed, "observed outcome", 1000),
        "source_revision": state["source_revision"],
        "expected_sha256": sha(state["acceptance"][identifier]["expected"].encode())})
    store_state(root, state)
    return state["acceptance"][identifier]


@synchronized
def bind_artifact(root: Path, key: str, file: str) -> dict:
    if key not in ARTIFACTS:
        raise KitError("Unknown deliverable key")
    state = read_state(root)
    record = snapshot(root, file)
    if any(other != key and isinstance(item, dict) and item.get("sha256") == record["sha256"]
           for other, item in state["artifacts"].items()):
        raise KitError("Distinct deliverables cannot reuse identical file bytes")
    state["artifacts"][key] = record
    store_state(root, state)
    return state["artifacts"][key]


@synchronized
def bind_review(root: Path, file: str) -> dict:
    state = read_state(root)
    record = snapshot(root, file)
    hashes = {x.get("sha256") for x in state["artifacts"].values() if isinstance(x, dict)}
    hashes.update(x.get("evidence", {}).get("sha256")
                  for x in state["acceptance"].values()
                  if isinstance(x, dict) and isinstance(x.get("evidence"), dict))
    if record["sha256"] in hashes:
        raise KitError("Review evidence must differ from test and deliverable files")
    record["scope_sha256"] = evidence_scope_hash(state)
    state["review"] = record
    store_state(root, state)
    return record


def inspect_payload(relative: str, payload: bytes) -> tuple[bool, str]:
    if PRIVATE_NAME.search(relative) or Path(relative).suffix.lower() not in DOC_EXTENSIONS:
        return False, "artifact extension or private filename not permitted in local bundle"
    if not 0 < len(payload) <= EVIDENCE_LIMIT:
        return False, "artifact too large"
    # Never let an archive masquerade as a reviewed HTML/image/text file.
    # Archive contents require a separately reviewed, capable scanner.
    is_archive_magic = (
        payload.startswith((b"PK\x03\x04", b"PK\x05\x06",
                            b"PK\x07\x08", b"\x1f\x8b",
                            b"7z\xbc\xaf\x27\x1c", b"Rar!\x1a\x07")) or
        (len(payload) >= 262 and payload[257:262] == b"ustar")
    )
    if is_archive_magic:
        return False, "archive payload is not a permitted preview media file"
    # Binary media is not deeply scanned and cannot be called cleared of
    # metadata/embedded sources. This check covers high-confidence tokens
    # in the byte stream, not every possible secret.
    if any(pattern.search(payload) for pattern in SECRET_PATTERNS):
        return False, "suspected credential in artifact"
    if b"sourceMappingURL=" in payload or b"-----BEGIN" in payload:
        return False, "source-map or private-key indication"
    return True, "hash and narrow leak preflight verified"


def inspect_public_content(root: Path, item: dict) -> tuple[bool, str]:
    if not isinstance(item, dict) or not isinstance(item.get("path"), str):
        return False, "evidence absent"
    try:
        target = path_in_workspace(root, item["path"])
        payload = target.read_bytes()
    except (KitError, OSError):
        return False, "evidence unavailable"
    verified = {"path": target.relative_to(root.resolve()).as_posix(),
                "size": len(payload), "sha256": sha(payload)}
    if verified != {key: item.get(key) for key in ("path", "size", "sha256")}:
        return False, "evidence changed during artifact validation"
    return inspect_payload(item["path"], payload)


def _preflight_unlocked(root: Path, profile: str) -> dict:
    state = read_state(root)
    findings = []
    def add(key: str, ok: bool, note: str):
        findings.append({"check": key, "status": "PASS" if ok else "BLOCKED",
                         "detail": note})
    add("TEAM_SIZE", 3 <= state["team_size"] <= 5,
        "Actual team eligibility/registration is separate")
    ok, message = current_snapshot(root, state.get("challenge"))
    add("CHALLENGE_SOURCE", ok, message)
    if profile == "contest":
        ok, message = current_snapshot(root, state.get("rules"))
        add("ORGANIZER_RULE_COPY", ok, message + "; authenticity still requires external verification")
    cases = state["acceptance"]
    add("AC_PRESENT", bool(cases), "At least one testable acceptance condition")
    for identifier, entry in sorted(cases.items()):
        if not isinstance(entry, dict) or not CASE_ID.fullmatch(identifier):
            add("CASE_" + identifier, False, "Invalid acceptance case record")
            continue
        valid, message = current_snapshot(root, entry.get("evidence"))
        expected = entry.get("expected")
        expected_bound = (isinstance(expected, str) and
                          entry.get("expected_sha256") == sha(expected.encode()))
        source_bound = entry.get("source_revision") == state["source_revision"]
        passed = (entry.get("result") == "PASS" and valid and
                  bool(entry.get("observed")) and expected_bound and source_bound)
        add("CASE_" + identifier, passed,
            ("Evidence present, external test assertion not independently authenticated"
             if passed else "Missing/failed/stale requirements or source: " + message))
    evidence_hashes = [
        row.get("evidence", {}).get("sha256")
        for row in cases.values()
        if isinstance(row, dict) and isinstance(row.get("evidence"), dict)
    ]
    if len(evidence_hashes) != len(set(evidence_hashes)):
        add("CASE_EVIDENCE_UNIQUENESS", False,
            "One test result artifact is referenced by multiple cases")
    for key in ARTIFACTS:
        item = state["artifacts"].get(key)
        if not isinstance(item, dict):
            add("ARTIFACT_" + key.upper(), False, "Deliverable not bound")
            continue
        valid, message = inspect_public_content(root, item)
        add("ARTIFACT_" + key.upper(), valid, message)
    artifact_hashes = [entry.get("sha256")
                       for entry in state["artifacts"].values()
                       if isinstance(entry, dict)]
    if len(artifact_hashes) != len(set(artifact_hashes)):
        add("ARTIFACT_UNIQUENESS", False,
            "Duplicate deliverable bytes cannot serve independent roles")
    review = state.get("review")
    valid, message = current_snapshot(root, review)
    # Require a genuinely separate file. This checks physical bytes,
    # not reviewer identity or correctness of the claimed outcome.
    if valid and isinstance(review, dict):
        all_records = [v for v in state["artifacts"].values()
                       if isinstance(v, dict)]
        all_records += [v["evidence"] for v in cases.values()
                        if isinstance(v, dict) and isinstance(v.get("evidence"), dict)]
        if review["sha256"] in {v.get("sha256") for v in all_records}:
            valid, message = False, "Review duplicates implementation/test artifact"
        elif review.get("scope_sha256") != evidence_scope_hash(state):
            valid, message = False, "Requirements, tests or deliverables changed since review"
    add("INDEPENDENT_REVIEW_RECORD", valid,
        ("Distinct review file exists; identity and independence UNVERIFIED"
         if valid else message))
    blocked = sum(x["status"] != "PASS" for x in findings)
    return {"schema_version": SCHEMA, "event": state["event"], "profile": profile,
            "status": "LOCAL_PREFLIGHT_PASS" if blocked == 0 else "BLOCKED",
            "checks": findings,
            "summary": {"passed": len(findings) - blocked, "blocked": blocked},
            "canonical_gate": "NOT_VERIFIED",
            "external_eligibility": "UNVERIFIED",
            "official_submission": "NOT_VERIFIED",
            "limitation": ("Evidence file integrity only: no organizer authenticity, "
                           "actual code execution, device E2E or reviewer authentication")}


@synchronized
def preflight(root: Path, profile: str) -> dict:
    return _preflight_unlocked(root, profile)


@synchronized
def create_bundle(root: Path, output: Path, profile: str) -> dict:
    # The same OS lock covers validation, the exact state snapshot and ZIP
    # creation, so a second compliant CLI process cannot swap the records
    # between preflight and publication.
    original_session_digest = sha(state_file(root).read_bytes())
    result = _preflight_unlocked(root, profile)
    if result["status"] != "LOCAL_PREFLIGHT_PASS":
        raise KitError("Bundle blocked: local required evidence missing or stale")
    if sha(state_file(root).read_bytes()) != original_session_digest:
        raise KitError("Session was modified during local preflight")
    state = read_state(root)
    if output.exists() or output.is_symlink():
        raise KitError("Existing output may not be overwritten")
    artifacts = {key: entry for key, entry in state["artifacts"].items()
                 if key in ARTIFACTS}
    output.parent.mkdir(parents=True, exist_ok=True)
    manifest = {
        "schema_version": 1, "event": state["event"],
        "profile": profile, "official_submission": "NOT_VERIFIED",
        "canonical_gate": "NOT_VERIFIED", "artifacts": artifacts}
    handle, temporary = tempfile.mkstemp(prefix=".hackathon-package-", dir=output.parent)
    os.close(handle)
    try:
        with ZipFile(temporary, "w", ZIP_DEFLATED) as archive:
            names = set()
            for key, record in sorted(artifacts.items()):
                real = path_in_workspace(root, record["path"])
                payload = real.read_bytes()
                if sha(payload) != record["sha256"]:
                    raise KitError("Artifact changed during bundle creation")
                permitted, _ = inspect_payload(record["path"], payload)
                if not permitted:
                    raise KitError("Deliverable security policy failed during bundle creation")
                name = "deliverables/" + key + real.suffix.lower()
                if name in names:
                    raise KitError("Duplicate archive entry")
                names.add(name)
                archive.writestr(name, payload)
            archive.writestr("LOCAL-MANIFEST.json", json.dumps(manifest, indent=2) + "\n")
        if sha(state_file(root).read_bytes()) != original_session_digest:
            raise KitError("Session changed while creating local bundle")
        # Atomic create-only publish: os.replace() can unexpectedly
        # clobber a file that appeared after the exists() check.
        os.link(temporary, output)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return {"status": "LOCAL_BUNDLE_CREATED", "sha256": sha(output.read_bytes()),
            "path": str(output), "external_submission": "NOT_PERFORMED"}


def current_phase(elapsed: int) -> dict:
    if not 0 <= elapsed <= 24:
        raise KitError("Elapsed hour must be within 0..24")
    for key, start, end, goal in SCHEDULE:
        if start <= elapsed < end:
            return {"hour": elapsed, "phase": key, "start": start, "end": end,
                    "goal": goal, "note": "Planning target, not official clock"}
    return {"hour": 24, "phase": "finished", "goal": "Do not invent submission status"}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True,
                        help="Dedicated local workspace containing files and .hackathon session")
    sub = parser.add_subparsers(dest="operation", required=True)
    start = sub.add_parser("init")
    start.add_argument("--event", required=True)
    start.add_argument("--team-size", type=int, required=True)
    bind_parser = sub.add_parser("bind-source")
    bind_parser.add_argument("--kind", choices=("rules", "challenge"), required=True)
    bind_parser.add_argument("--file", required=True)
    ac = sub.add_parser("add-ac")
    ac.add_argument("--id", required=True)
    ac.add_argument("--expected", required=True)
    record = sub.add_parser("record-case")
    record.add_argument("--id", required=True)
    record.add_argument("--result", choices=("PASS", "FAIL", "BLOCKED"), required=True)
    record.add_argument("--evidence", required=True)
    record.add_argument("--observed", required=True)
    art = sub.add_parser("bind-artifact")
    art.add_argument("--kind", choices=ARTIFACTS, required=True)
    art.add_argument("--file", required=True)
    review = sub.add_parser("bind-review")
    review.add_argument("--file", required=True)
    verify = sub.add_parser("check")
    verify.add_argument("--profile", choices=("rehearsal", "contest"), required=True)
    timed = sub.add_parser("phase")
    timed.add_argument("--elapsed-hour", type=int, required=True)
    bundle = sub.add_parser("bundle")
    bundle.add_argument("--profile", choices=("rehearsal", "contest"), required=True)
    bundle.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        submitted_root = args.root.absolute()
        if submitted_root.is_symlink():
            raise KitError("Workspace symlink is forbidden")
        root = submitted_root.resolve()
        if args.operation == "init":
            result = init(root, args.event, args.team_size)
        elif args.operation == "bind-source":
            result = bind(root, args.kind, args.file)
        elif args.operation == "add-ac":
            result = add_acceptance(root, args.id, args.expected)
        elif args.operation == "record-case":
            result = record_case(root, args.id, args.result, args.evidence, args.observed)
        elif args.operation == "bind-artifact":
            result = bind_artifact(root, args.kind, args.file)
        elif args.operation == "bind-review":
            result = bind_review(root, args.file)
        elif args.operation == "check":
            result = preflight(root, args.profile)
        elif args.operation == "phase":
            result = current_phase(args.elapsed_hour)
        else:
            result = create_bundle(root, args.output.resolve(), args.profile)
    except (KitError, OSError, ValueError, TypeError, KeyError) as exc:
        print("HACKATHON_KIT_BLOCKED: " + str(exc), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=True, indent=2))
    if isinstance(result, dict) and result.get("status") == "BLOCKED":
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
