#!/usr/bin/env python3
"""Guarded, scoped, resumable cleanup of disposable QA after task acceptance.

This CLI cannot authenticate a chat message. Destructive calls therefore need
an explicit operator assertion (--confirm-user-approval), as well as an exact
approval record for the task, verified technical closure, a new task and no
active workers. Never treat a user-editable Markdown file as trusted consent.
"""

from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import date, datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import stat
import subprocess
import sys
from typing import Any
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
META = ".qa-owner.json"
MANIFEST = "manifest.json"
LOCAL = "_qa"
APPROVAL = "APPROVAL.md"
RECEIPT = "CLEANUP-RECEIPT.md"
JOURNAL = ".qa-cleanup-transaction.json"
LOCK = ".qa-cleanup.lock"
RUNTIME = ("dispatch-plan.json", "loop-plan.json", "loop-state.json")
PROTECTED = {".git", ".github", "src", "lib", "ios", "android", "assets",
             "documents", "docs", "test", "tests", "build", "dist", "vendor", "tasks"}
QA_SUFFIX = {".log", ".trace", ".har", ".xcresult", ".profraw", ".profdata",
             ".mp4", ".mov", ".webm", ".png", ".jpg", ".jpeg", ".webp"}
FINAL_MARKER = re.compile(r"(?i)(^|[-_.])(final|approved|deliverable|handoff|release)([-_.]|$)")
FINAL_FORMATS = {".pdf", ".docx", ".pptx", ".xlsx", ".glb", ".blend", ".key", ".pages"}


class UnsafeCleanup(ValueError):
    """Refused before mutation or during safe recovery."""


class PartialCleanup(UnsafeCleanup):
    """A cleanup transaction was prepared; resume using the same task pair."""


def require(ok: bool, message: str) -> None:
    if not ok:
        raise UnsafeCleanup(message)


def no_links(path: Path) -> None:
    for ancestor in (path, *path.parents):
        require(not ancestor.is_symlink(), f"Symlink path forbidden: {ancestor}")


def regular_text(path: Path) -> str:
    no_links(path)
    try:
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
        try:
            meta = os.fstat(fd)
            require(stat.S_ISREG(meta.st_mode), f"Expected regular control file: {path}")
            require(meta.st_size <= 2 * 1024 * 1024, f"Oversize control file: {path}")
            with os.fdopen(fd, "rb", closefd=False) as file:
                raw = file.read(2 * 1024 * 1024 + 1)
            return raw.decode("utf-8")
        finally:
            os.close(fd)
    except (OSError, UnicodeError) as error:
        raise UnsafeCleanup(f"Cannot safely read {path}: {error}") from error


def obj(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(regular_text(path))
    except ValueError as error:
        raise UnsafeCleanup(f"Malformed JSON {path}: {error}") from error
    require(isinstance(value, dict), f"Expected JSON object: {path}")
    return value


def atomic_json(path: Path, data: dict[str, Any]) -> None:
    no_links(path)
    tmp = path.with_name(f".{path.name}.{uuid4().hex}.tmp")
    try:
        with tmp.open("x", encoding="utf-8") as stream:
            json.dump(data, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def atomic_text(path: Path, data: str) -> None:
    no_links(path)
    tmp = path.with_name(f".{path.name}.{uuid4().hex}.tmp")
    try:
        with tmp.open("x", encoding="utf-8") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def identity(path: Path) -> dict[str, int]:
    no_links(path)
    meta = path.lstat()
    require(stat.S_ISDIR(meta.st_mode), f"Not a genuine directory: {path}")
    return {"dev": meta.st_dev, "inode": meta.st_ino}


def footprint(path: Path, owner: Path | None = None) -> tuple[int, int]:
    if not path.exists():
        return 0, 0
    no_links(path)
    root_device = identity(path)["dev"]
    files, size = 0, 0

    def on_error(error: OSError) -> None:
        raise UnsafeCleanup(f"QA scan failed: {error}") from error

    for base, dirs, names in os.walk(path, topdown=True, followlinks=False, onerror=on_error):
        current = Path(base)
        require(current.lstat().st_dev == root_device, f"Mount crossing inside QA scope: {current}")
        if (current / META).exists() and owner is not None:
            require(obj(current / META).get("task") == str(owner),
                    f"Foreign task owns nested QA directory: {current}")
        for name in dirs:
            f = current / name
            require(not f.is_symlink() and f.is_dir(), f"Symlink/special QA dir: {f}")
            require(f.lstat().st_dev == root_device, f"Mounted foreign directory: {f}")
        for name in names:
            f = current / name
            meta = f.lstat()
            require(stat.S_ISREG(meta.st_mode), f"Symlink/special QA file: {f}")
            require(meta.st_dev == root_device, f"Mounted foreign QA file: {f}")
            files += 1
            size += meta.st_size
    return files, size


def named_field(doc: str, label: str) -> str | None:
    values = re.findall(r"(?m)^[ \t]*(?:-[ \t]*)?" + re.escape(label) + r":[ \t]*(.+?)[ \t]*$", doc)
    return values[0].strip() if len(values) == 1 else None


class ArtifactManager:
    def __init__(self, repo: Path = ROOT):
        no_links(Path(repo))
        self.repo = Path(repo).resolve()

    def task(self, value: str | Path) -> Path:
        path = Path(value)
        if not path.is_absolute():
            path = self.repo / path
        no_links(path)
        path = path.resolve()
        require(path.parent == self.repo / "tasks", "Task must be directly inside repo/tasks/")
        require(bool(re.fullmatch(r"20\d\d-\d\d-\d\d-[a-z0-9][a-z0-9-]*", path.name)),
                "Invalid task ID")
        require(path.is_dir(), f"Task is not a directory: {path}")
        regular_text(path / "STATUS.md")
        return path

    @staticmethod
    def _overlaps(left: Path, right: Path) -> bool:
        # macOS commonly uses case-insensitive volumes; treating case variants
        # as overlapping is conservative even on a case-sensitive volume.
        a, b = str(left).casefold().rstrip("/"), str(right).casefold().rstrip("/")
        return a == b or a.startswith(b + "/") or b.startswith(a + "/")

    def foreign_scopes(self, owner: Path) -> list[Path]:
        found: list[Path] = []
        for other in (self.repo / "tasks").iterdir():
            if other == owner or not other.is_dir():
                continue
            no_links(other)
            manifest = other / LOCAL / MANIFEST
            if manifest.exists():
                data = obj(manifest)
                require(isinstance(data.get("external"), list),
                        f"Invalid foreign QA ownership inventory: {manifest}")
                for item in data["external"]:
                    require(isinstance(item, dict) and isinstance(item.get("path"), str),
                            "Malformed foreign QA registration")
                    path = Path(item["path"])
                    no_links(path)
                    require(path.is_absolute(), "Foreign QA scope not absolute")
                    found.append(path)
            journal = other / JOURNAL
            if journal.exists():
                data = obj(journal)
                for row in data.get("records", []):
                    for name in ("original", "staged"):
                        if isinstance(row, dict) and isinstance(row.get(name), str):
                            found.append(Path(row[name]))
        return found

    def check_foreign(self, owner: Path, candidate: Path) -> None:
        for foreign in self.foreign_scopes(owner):
            require(not self._overlaps(candidate, foreign),
                    f"QA scope overlaps evidence owned by another task: {candidate} vs {foreign}")

    @contextmanager
    def guard(self, task: Path, *, create: bool = False, coordinate_loop: bool = False):
        path = task / LOCK
        no_links(path)
        workspace_lock = self.repo / ".qa-global.lock"
        no_links(workspace_lock)
        # A read-only plan never creates global metadata. On an older workspace
        # without this lock, its result is provisional; apply recreates the
        # lock and revalidates ownership before modifying any files.
        global_fd = None
        if create or coordinate_loop or workspace_lock.exists():
            flags = ((os.O_CREAT | os.O_RDWR) if create or coordinate_loop
                     else os.O_RDONLY) | getattr(os, "O_NOFOLLOW", 0)
            global_fd = os.open(workspace_lock, flags, 0o600)
            try:
                fcntl.flock(global_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as error:
                os.close(global_fd)
                raise UnsafeCleanup("Another task is registering or deleting QA evidence") from error
        try:
            if create and not path.exists():
                fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_RDWR |
                             getattr(os, "O_NOFOLLOW", 0), 0o600)
            else:
                require(path.is_file(), f"Cleanup lock not initialized: {path}")
                fd = os.open(path, os.O_RDWR | getattr(os, "O_NOFOLLOW", 0))
        except BaseException:
            if global_fd is not None:
                fcntl.flock(global_fd, fcntl.LOCK_UN)
                os.close(global_fd)
            raise
        connection = None
        try:
            require(stat.S_ISREG(os.fstat(fd).st_mode), "Invalid cleanup lock")
            # execution-loop.py serializes record/init against this same SQLite
            # transaction. Acquire the loop lock first to prevent deadlock.
            if coordinate_loop:
                loop_lock = task / ".loop-lock.sqlite3"
                no_links(loop_lock)
                connection = sqlite3.connect(loop_lock, timeout=2)
                connection.execute("BEGIN IMMEDIATE")
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            yield
            if connection is not None:
                connection.commit()
        except (BlockingIOError, sqlite3.OperationalError) as error:
            raise UnsafeCleanup(f"Concurrent worker ledger/cleanup mutation: {task}: {error}") from error
        finally:
            if connection is not None:
                connection.close()
            fcntl.flock(fd, fcntl.LOCK_UN)
            os.close(fd)
            if global_fd is not None:
                fcntl.flock(global_fd, fcntl.LOCK_UN)
                os.close(global_fd)

    def initial(self, task: Path) -> Path:
        root = task / LOCAL
        require(not (task / LOCK).exists(), "QA cleanup lock already exists, cannot reinitialize")
        with self.guard(task, create=True):
            no_links(root)
            require(not root.exists(), f"QA scope already exists (cannot adopt existing): {root}")
            root.mkdir()
            atomic_json(root / MANIFEST, {"schema": 2, "task": str(task),
                                              "nonce": uuid4().hex, "local_identity": identity(root),
                                              "external": []})
        return root

    def _load(self, task: Path) -> dict[str, Any]:
        root = task / LOCAL
        require(root.is_dir() and not root.is_symlink(), "Initialize _qa before using cleanup")
        manifest = obj(root / MANIFEST)
        require(manifest.get("schema") == 2 and manifest.get("task") == str(task),
                "QA manifest has wrong owner/schema")
        require(re.fullmatch(r"[0-9a-f]{32}", str(manifest.get("nonce", ""))) is not None,
                "Invalid QA nonce")
        require(manifest.get("local_identity") == identity(root), "Local QA inode changed")
        require(isinstance(manifest.get("external"), list), "Invalid external QA scope list")
        return manifest

    def _validate_external(self, directory: Path, base: Path, *, needs_new: bool | None) -> None:
        require(directory.is_absolute() and base.is_absolute(), "Scope/workspace must be absolute")
        no_links(directory)
        no_links(base)
        require(directory == directory.resolve() and base == base.resolve(),
                "External scope not canonical")
        require(base == self.repo.parent and directory != base and directory.is_relative_to(base),
                "External QA path outside approved workspace")
        require(directory.parent.is_dir(), "External QA parent directory absent")
        require(not directory.is_relative_to(self.repo / "tasks"), "Cannot use other task as QA")
        require(not any(part.casefold() in PROTECTED for part in directory.relative_to(base).parts),
                "External QA overlaps protected source/build directory")
        name = directory.name.lower()
        require(name.startswith("qa-") or name.endswith("-qa") or
                name.endswith("-validation") or name in ("qa-artifacts", "qa-evidence", "test-artifacts"),
                "External directory must be clearly QA-named")
        if directory.is_relative_to(self.repo):
            require(directory.parent == self.repo, "Only top-level external scopes inside repo")
        if needs_new is True:
            require(not directory.exists(), "External QA directory already exists; cannot adopt legacy files")
        elif needs_new is False:
            require(directory.is_dir(), "Registered QA directory missing")

    def register(self, task: Path, external: Path, workspace: Path) -> Path:
        directory, base = Path(external), Path(workspace)
        with self.guard(task, coordinate_loop=True):
            manifest = self._load(task)
            self._validate_external(directory, base, needs_new=True)
            self.check_foreign(task, directory)
            require(str(directory) not in {entry["path"] for entry in manifest["external"]},
                    "Duplicate external QA scope")
            require(not (task / JOURNAL).exists() and not (task / RECEIPT).exists(),
                    "Task QA ownership already frozen or cleaned")
            directory.mkdir()
            marker = {"schema": 2, "task": str(task), "nonce": manifest["nonce"]}
            atomic_json(directory / META, marker)
            manifest["external"].append({"path": str(directory), "workspace": str(base),
                                         "identity": identity(directory)})
            atomic_json(task / LOCAL / MANIFEST, manifest)
        return directory

    def locations(self, task: Path, manifest: dict[str, Any]) -> list[dict[str, Any]]:
        entries, used = [], set()
        for item in manifest["external"]:
            require(isinstance(item, dict), "Malformed external scope entry")
            directory = Path(item["path"])
            base = Path(item["workspace"])
            self._validate_external(directory, base, needs_new=False)
            require(str(directory) not in used, "Duplicate QA scope")
            used.add(str(directory))
            require(item.get("identity") == identity(directory), "External QA inode changed")
            require(obj(directory / META) == {"schema": 2, "task": str(task),
                                                "nonce": manifest["nonce"]},
                    "External QA ownership marker mismatch")
            entries.append({"path": directory, "identity": item["identity"]})
        for idx, entry in enumerate(entries):
            require(not any(entry["path"].is_relative_to(other["path"]) or
                            other["path"].is_relative_to(entry["path"])
                            for other in entries[:idx]), "Overlapping QA scopes")
        for entry in entries:
            self.check_foreign(task, entry["path"])
        entries.append({"path": task / LOCAL, "identity": manifest["local_identity"]})
        return entries

    def unregistered(self, task: Path) -> list[str]:
        issues = []
        for path in task.rglob("*"):
            if path.is_relative_to(task / LOCAL):
                continue
            relative = path.relative_to(task)
            if any(part.lower() in ("deliverables", "final") for part in relative.parts):
                continue
            if path.is_symlink():
                issues.append(str(relative))
                continue
            if path.is_dir() and path.suffix.lower() == ".xcresult":
                issues.append(str(relative))
            elif path.is_file() and path.name not in (APPROVAL, RECEIPT, LOCK, JOURNAL, *RUNTIME) and (
                    path.suffix.lower() in QA_SUFFIX or path.suffix.lower() == ".json"):
                issues.append(str(relative))
        return sorted(set(issues))

    @staticmethod
    def suspicious_final(entries: list[dict[str, Any]]) -> list[str]:
        issues = []
        for entry in entries:
            for file in entry["path"].rglob("*"):
                if file.is_file() and file.name not in (META, MANIFEST) and (
                        file.suffix.lower() in FINAL_FORMATS or
                        (file.suffix.lower() not in {".log", ".trace", ".har", ".profraw", ".profdata"}
                         and FINAL_MARKER.search(file.stem))):
                    issues.append(str(file))
        return issues

    def closure(self, old: Path, new: Path) -> list[str]:
        issues = []
        if old == new:
            issues.append("Next task must differ from previous task")
        newidea = new / "00-idea.md"
        try:
            regular_text(newidea)
        except UnsafeCleanup:
            issues.append("Next task lacks a genuine, regular 00-idea.md")
        approval_file = old / APPROVAL
        try:
            doc = regular_text(approval_file)
        except UnsafeCleanup:
            doc = ""
        required = {"Decision": "USER_APPROVED", "Task ID": old.name,
                    "Next task": new.name}
        for key, expected in required.items():
            if named_field(doc, key) != expected:
                issues.append(f"Approval {key} must refer to exact task: {expected}")
        for key in ("Approval source", "Approval quote"):
            if not named_field(doc, key) or len(named_field(doc, key) or "") < 10:
                issues.append(f"Approval missing real {key}; local file cannot authenticate user")
        when = named_field(doc, "Approved at")
        try:
            day = date.fromisoformat(when or "")
            if day < date.fromisoformat(old.name[:10]) or day > date.today():
                issues.append("Approval date outside task window")
            if date.fromisoformat(new.name[:10]) < day:
                issues.append("New task ID date predates actual approval")
        except ValueError:
            issues.append("Missing valid Approved at ISO date")
        status = regular_text(old / "STATUS.md")
        if named_field(status, "Technical closure") != "COMPLETE":
            issues.append("Old task not technically COMPLETE")
        if named_field(status, "Worker state") != "QUIESCENT":
            issues.append("No confirmed QUIESCENT worker state")
        ledger = old / "loop-state.json"
        if not ledger.exists() and any((old / x).exists() for x in RUNTIME):
            issues.append("Routed task has plan but no canonical loop-state")
        if ledger.exists():
            try:
                record = obj(ledger)
                if any(row.get("state") != "PASS" for row in record.get("nodes", {}).values()):
                    issues.append("Active/blocked/pending worker nodes in loop-state")
                result = subprocess.run([sys.executable, str(self.repo / "scripts/execution-loop.py"),
                                         str(old), "assert-complete"], capture_output=True, text=True)
                if result.returncode:
                    issues.append(f"Canonical loop is not COMPLETE (exit {result.returncode})")
            except (OSError, UnsafeCleanup, ValueError, AttributeError) as error:
                issues.append(f"Cannot verify task ledger: {error}")
        return issues

    def _plan_locked(self, old: Path, new: Path) -> dict[str, Any]:
        require(not (old / JOURNAL).exists(), "Unfinished cleanup transaction: resume transition --apply")
        manifest = self._load(old)
        entries = self.locations(old, manifest)
        total_files = 0
        total_size = 0
        for entry in entries:
            count, size = footprint(entry["path"], old)
            total_files += count
            total_size += size
        stray = self.unregistered(old)
        blockers = self.closure(old, new)
        finals = self.suspicious_final(entries)
        if finals:
            blockers.append("Possible final deliverable inside QA; classify first: " + ", ".join(finals[:10]))
        if stray:
            blockers.append("Unregistered evidence inside task; classify first: " + ", ".join(stray[:20]))
        for item in RUNTIME:
            path = old / item
            if path.exists():
                regular_text(path)
                total_files += 1
                total_size += path.stat().st_size
        return {"old_task": str(old), "new_task": str(new),
                "scopes": [str(entry["path"]) for entry in entries],
                "files": total_files, "bytes": total_size,
                "unregistered": stray, "blockers": blockers, "ready": not blockers}

    def plan(self, old: Path, new: Path) -> dict[str, Any]:
        # Read-only plan may require the initialized task lock, but never creates it.
        with self.guard(old):
            return self._plan_locked(old, new)

    def validate_journal(self, old: Path, new: Path, transaction: dict[str, Any]) -> None:
        require(transaction.get("schema") == 1 and
                transaction.get("old_task") == str(old) and
                transaction.get("new_task") == str(new),
                "Cleanup journal has wrong task pair")
        nonce = transaction.get("nonce")
        require(isinstance(nonce, str) and re.fullmatch(r"[0-9a-f]{32}", nonce) is not None,
                "Cleanup journal has invalid nonce")
        records = transaction.get("records")
        require(isinstance(records, list) and records, "Cleanup journal has no safe scope records")
        phase = transaction.get("phase")
        require(phase in ("PREPARED", "REMOVING", "FINALIZING"),
                "Cleanup journal phase invalid")
        require(transaction.get("verified_closure") is True,
                "Cleanup journal lacks independently preflight-verified closure")
        seen = set()
        for row in records:
            require(isinstance(row, dict) and set(row) == {"original", "staged", "identity"},
                    "Cleanup journal row invalid")
            src, target = Path(row["original"]), Path(row["staged"])
            require(src.is_absolute() and target.is_absolute(), "Non-absolute cleanup journal path")
            no_links(src)
            no_links(target)
            require(target == src.with_name(src.name + ".qa-trash-" + nonce[:12]),
                    "Quarantine name must be derived from original registered scope")
            require(src not in seen, "Duplicate cleanup journal scope")
            seen.add(src)
            if src != old / LOCAL:
                self._validate_external(src, self.repo.parent, needs_new=None)
                self.check_foreign(old, src)
            require(isinstance(row["identity"], dict) and
                    all(isinstance(row["identity"].get(k), int) and
                        row["identity"][k] > 0 for k in ("inode", "dev")),
                    "Cleanup scope identity is invalid")
            present = target if target.exists() else src
            if present.exists():
                require(identity(present) == row["identity"],
                        "Quarantine/original inode no longer matches journal")
                # During partial rmtree, the manifest/marker itself may already
                # have been unlinked even though the directory inode survives.
                # Only the verified, frozen REMOVING journal may recover this.
                control = present / (MANIFEST if src == old / LOCAL else META)
                if control.exists():
                    if src == old / LOCAL:
                        require(obj(control).get("nonce") == nonce,
                                "Local QA journal nonce mismatch")
                    else:
                        require(obj(control) == {"schema": 2, "task": str(old),
                                                 "nonce": nonce},
                                "External QA journal marker mismatch")
                else:
                    require(phase in ("REMOVING", "FINALIZING") and
                            target.exists() and not src.exists(),
                            "Ownership control missing before verified removal phase")
        require(records[-1]["original"] == str(old / LOCAL),
                "Cleanup journal must stage local QA last")
        require(not any(Path(a["original"]).is_relative_to(Path(b["original"])) or
                        Path(b["original"]).is_relative_to(Path(a["original"]))
                        for i, a in enumerate(records) for b in records[:i]),
                "Overlapping cleanup journal records")
        # When the original manifest still exists, corroborate the journal with
        # the original frozen registration inventory, not just its own claims.
        manifest_path = old / LOCAL / MANIFEST
        if not manifest_path.exists():
            manifest_path = Path(records[-1]["staged"]) / MANIFEST
        if manifest_path.exists():
            require(hashlib.sha256(regular_text(manifest_path).encode()).hexdigest() ==
                    transaction.get("manifest_sha256"),
                    "Frozen QA manifest changed since preflight")
            manifest = obj(manifest_path)
            expected = [entry["path"] for entry in manifest["external"]] + [str(old / LOCAL)]
            require([row["original"] for row in records] == expected,
                    "Cleanup journal scopes differ from registered QA inventory")
        elif phase == "PREPARED":
            raise UnsafeCleanup("Frozen registration manifest missing before removal")

    def transition(self, old: Path, new: Path, apply: bool,
                   confirmed: bool = False) -> dict[str, Any]:
        if not apply:
            result = self.plan(old, new)
            result["action"] = "DRY_RUN_ONLY"
            return result
        require(confirmed, "Explicit --confirm-user-approval required; text file alone is not consent")
        require(shutil.rmtree.avoids_symlink_attacks,
                "Runtime lacks symlink-safe directory deletion; refusing destructive cleanup")
        with self.guard(old, coordinate_loop=True):
            require(not (old / RECEIPT).exists() or (old / JOURNAL).exists(),
                    "Already cleaned; receipt exists")
            journal_path = old / JOURNAL
            if journal_path.exists():
                try:
                    transaction = obj(journal_path)
                    self.validate_journal(old, new, transaction)
                    status_data = regular_text(old / "STATUS.md")
                    require(named_field(status_data, "Technical closure") == "COMPLETE" and
                            named_field(status_data, "Worker state") == "QUIESCENT",
                            "Task/worker state changed during unfinished cleanup")
                    import hashlib
                    for key, path in (("approval_sha256", old / APPROVAL),
                                      ("next_idea_sha256", new / "00-idea.md")):
                        require(transaction.get(key) == hashlib.sha256(regular_text(path).encode()).hexdigest(),
                                "Approval or next task changed during cleanup")
                    # Closure was fully verified BEFORE any evidence moved.
                    # A re-run of assert-complete after _qa has been renamed
                    # would incorrectly flag prior QA digests as stale. Instead
                    # validate the frozen, COMPLETE queue and unchanged bytes.
                    if transaction["phase"] != "FINALIZING":
                        require(transaction.get("verified_closure") is True,
                                "No frozen verified completion checkpoint")
                        for filename, frozen_sha in transaction.get("queue_hashes", {}).items():
                            require(filename in RUNTIME, "Unexpected queue filename in journal")
                            path = old / filename
                            current_sha = hashlib.sha256(regular_text(path).encode()).hexdigest() if path.exists() else None
                            require(current_sha == frozen_sha,
                                    "Canonical queue changed during cleanup: " + filename)
                        ledger = old / "loop-state.json"
                        if ledger.exists():
                            require(all(node.get("state") == "PASS" for node in
                                        obj(ledger).get("nodes", {}).values()),
                                    "Worker was reactivated during cleanup")
                    info = transaction["summary"]
                except (UnsafeCleanup, OSError, ValueError, TypeError) as error:
                    raise PartialCleanup(f"PARTIAL_CLEANUP journal exists; refuse unsafe resume: {error}") from error
            else:
                info = self._plan_locked(old, new)
                require(info["ready"], "Cleanup blocked: " + "; ".join(info["blockers"]))
                manifest = self._load(old)
                entries = self.locations(old, manifest)
                nonce = manifest["nonce"][:12]
                records = []
                for entry in entries:
                    src = entry["path"]
                    target = src.with_name(src.name + ".qa-trash-" + nonce)
                    no_links(target)
                    require(not target.exists(), f"Quarantine already exists: {target}")
                    records.append({"original": str(src), "staged": str(target),
                                    "identity": entry["identity"]})
                import hashlib
                transaction = {"schema": 1, "old_task": str(old), "new_task": str(new),
                               "records": records, "summary": info, "phase": "PREPARED",
                               "nonce": manifest["nonce"],
                               "approval_sha256": hashlib.sha256(regular_text(old / APPROVAL).encode()).hexdigest(),
                               "next_idea_sha256": hashlib.sha256(regular_text(new / "00-idea.md").encode()).hexdigest(),
                               "loop_sha256": (hashlib.sha256(regular_text(old / "loop-state.json").encode()).hexdigest()
                                               if (old / "loop-state.json").exists() else None),
                               "manifest_sha256": hashlib.sha256(regular_text(old / LOCAL / MANIFEST).encode()).hexdigest(),
                               "queue_hashes": {name: (hashlib.sha256(regular_text(old / name).encode()).hexdigest()
                                                        if (old / name).exists() else None)
                                                for name in RUNTIME},
                               "verified_closure": True}
                atomic_json(journal_path, transaction)
            # At this point a persistent journal exists. Any failure must be
            # recorded as PARTIAL/RECOVERABLE, never 'NO_FILES_DELETED'.
            try:
                if transaction["phase"] != "FINALIZING":
                    for item in transaction["records"]:
                        src, target = Path(item["original"]), Path(item["staged"])
                        no_links(src)
                        no_links(target)
                        if target.exists():
                            require(not src.exists(), f"Both live and quarantined scope exist: {src}")
                            require(identity(target) == item["identity"], "Quarantine inode mismatch")
                        elif transaction["phase"] == "REMOVING" and not src.exists():
                            # A prior attempt already removed this exact scope.
                            continue
                        else:
                            require(src.exists() and identity(src) == item["identity"],
                                    f"Missing or changed QA scope at transition: {src}")
                            footprint(src, old)
                            os.rename(src, target)
                    transaction["phase"] = "REMOVING"
                    atomic_json(journal_path, transaction)
                    for item in transaction["records"]:
                        target = Path(item["staged"])
                        if target.exists():
                            require(identity(target) == item["identity"], "Quarantine altered")
                            footprint(target, old)
                            require(not self.suspicious_final([{"path": target}]),
                                    "Final product appeared inside quarantined QA")
                            shutil.rmtree(target)
                    # All scopes are gone before queue files can be removed.
                    require(not any(Path(row["staged"]).exists() or Path(row["original"]).exists()
                                    for row in transaction["records"]),
                            "Cleanup postcondition failed before FINALIZING")
                    transaction["phase"] = "FINALIZING"
                    atomic_json(journal_path, transaction)
                else:
                    require(not any(Path(row["staged"]).exists() or Path(row["original"]).exists()
                                    for row in transaction["records"]),
                            "Cannot finalize: QA scope has reappeared")
                # The three exact queue JSONs may be removed only after every
                # registered QA scope was actually purged.
                require(not any(Path(row["staged"]).exists() or Path(row["original"]).exists()
                                for row in transaction["records"]),
                        "Cleanup postcondition failed: scope still exists")
                for item in RUNTIME:
                    path = old / item
                    if path.exists():
                        regular_text(path)
                        path.unlink()
                require(not any((old / item).exists() for item in RUNTIME),
                        "Cleanup postcondition failed: runtime JSON still exists")
                line = "Cleanup state: CLEANED_AFTER_USER_APPROVAL"
                status = old / "STATUS.md"
                body = regular_text(status)
                if named_field(body, "Cleanup state") is None:
                    body += ("" if body.endswith("\n") else "\n") + line + "\n"
                else:
                    body = re.sub(r"(?m)^([ \t]*-?[ \t]*)Cleanup state:.*$", r"\1" + line, body)
                atomic_text(status, body)
                receipt = "\n".join([
                    "# QA artifact cleanup receipt", "", "State: CLEANED_AFTER_USER_APPROVAL",
                    f"Previous task: {old.name}", f"Next task: {new.name}",
                    f"Removed files (including runtime manifests): {info['files']}",
                    f"Removed bytes: {info['bytes']}",
                    f"Completed UTC: {datetime.now(timezone.utc).isoformat()}",
                    "User approval was explicitly confirmed by the invoking operator.",
                    "Registered QA artifacts have been deleted. Source and final outputs preserved.",
                    "Raw QA evidence is no longer available for re-verification.", ""])
                atomic_text(old / RECEIPT, receipt)
                require((old / RECEIPT).is_file() and
                        named_field(regular_text(old / "STATUS.md"), "Cleanup state") ==
                        "CLEANED_AFTER_USER_APPROVAL", "Cleanup postcondition failed: receipt/status")
                # Last operation only; interrupted commits remain recoverable.
                journal_path.unlink()
                return {**info, "action": "CLEANED", "ready": True}
            except (OSError, UnsafeCleanup, ValueError) as error:
                raise PartialCleanup(f"PARTIAL_CLEANUP journal={journal_path}, resume needed: {error}") from error


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=ROOT, help=argparse.SUPPRESS)
    sub = parser.add_subparsers(dest="action", required=True)
    init = sub.add_parser("init")
    init.add_argument("task")
    register = sub.add_parser("register")
    register.add_argument("task")
    register.add_argument("--dir", type=Path, required=True)
    register.add_argument("--workspace-root", type=Path, required=True)
    for name in ("plan", "transition"):
        p = sub.add_parser(name)
        p.add_argument("task")
        p.add_argument("--next-task", required=True)
        if name == "transition":
            p.add_argument("--apply", action="store_true")
            p.add_argument("--confirm-user-approval", action="store_true",
                           help="Operator attest actual user consent and task ID")
    args = parser.parse_args()
    try:
        manager = ArtifactManager(args.repo)
        old = manager.task(args.task)
        if args.action == "init":
            result = {"initialized": str(manager.initial(old))}
        elif args.action == "register":
            result = {"registered": str(manager.register(old, args.dir, args.workspace_root))}
        else:
            new = manager.task(args.next_task)
            result = manager.transition(old, new, args.action == "transition" and args.apply,
                                        getattr(args, "confirm_user_approval", False))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if args.action in ("plan", "transition") and not result["ready"]:
            return 2
        return 0
    except (PartialCleanup, UnsafeCleanup, OSError, ValueError) as error:
        partial = isinstance(error, PartialCleanup)
        print(json.dumps({"action": "PARTIAL_CLEANUP" if partial else "NO_FILES_DELETED",
                          "error": str(error)}, ensure_ascii=False))
        return 3 if partial else 2


if __name__ == "__main__":
    sys.exit(main())
