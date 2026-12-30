#!/usr/bin/env python3
"""Plan or apply a reversible native Codex skill-discovery profile."""
import argparse
import copy
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "skills-index/SKILL-REGISTRY.json"
BEGIN = "# BEGIN AI WORKFLOW LEAN SKILLS"
END = "# END AI WORKFLOW LEAN SKILLS"
HOST_OPTIONAL = {"codex-with-chatgpt", "img2threejs", "orca-cli", "orca-computer-use", "orchestration"}


class ProfileError(ValueError):
    def __init__(self, code, message):
        self.code = code
        super().__init__(f"{code}: {message}")


def require(condition, code, message):
    if not condition:
        raise ProfileError(code, message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def absolute(path):
    return Path(path).expanduser().absolute()


def parse(data):
    try:
        return tomllib.loads(data.decode("utf-8"))
    except (UnicodeError, tomllib.TOMLDecodeError):
        raise ProfileError("TOML", "Selected configuration is not valid UTF-8 TOML") from None


@dataclass(frozen=True)
class Snapshot:
    exists: bool
    data: bytes
    mode: int

    @property
    def fingerprint(self):
        return digest(json.dumps({"exists": self.exists, "sha256": digest(self.data),
                                  "mode": self.mode}, sort_keys=True).encode())


def snapshot(path):
    require(not path.is_symlink(), "SCOPE", "Refusing a symlinked configuration target")
    if not path.exists():
        return Snapshot(False, b"", 0o600)
    info = path.stat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
            "SCOPE", "Configuration must be a regular, singly linked file")
    return Snapshot(True, path.read_bytes(), stat.S_IMODE(info.st_mode))


def skill_rows(data):
    skills = data.get("skills", {})
    require(isinstance(skills, dict), "TOML", "Native skills settings must be a table")
    rows = skills.get("config", [])
    require(isinstance(rows, list) and all(isinstance(row, dict) and
            isinstance(row.get("path"), str) and isinstance(row.get("enabled"), bool) for row in rows),
            "TOML", "Native skill records need a path and a boolean enabled field")
    return rows


def identity(path):
    return str(absolute(path).resolve(strict=False))


def declared_name(path):
    """Read identity only; do not print arbitrary skill content."""
    try:
        with path.open("rb") as stream:
            lines = stream.read(8192).decode("utf-8").splitlines()
        if not lines or lines[0] != "---":
            return None
        for line in lines[1:]:
            if line == "---":
                break
            if line.startswith("name:"):
                value = line.partition(":")[2].strip()
                if value.startswith('"'):
                    value = json.loads(value)
                elif value.startswith("'") and value.endswith("'"):
                    value = value[1:-1].replace("''", "'")
                return value if isinstance(value, str) and re.fullmatch(r"[a-z0-9][a-z0-9_-]*", value) else None
    except (OSError, UnicodeError, ValueError):
        pass
    return None


def owned_block(raw):
    begin, end = BEGIN.encode(), END.encode()
    if not raw.count(begin) and not raw.count(end):
        return raw, b"", None
    require(raw.count(begin) == raw.count(end) == 1, "MARKER", "Malformed or duplicate managed markers")
    start = raw.index(begin)
    stop = raw.index(end)
    require(start < stop and (start == 0 or raw[start - 1:start] == b"\n"),
            "MARKER", "Managed markers must be complete ordered comment lines")
    start_line = raw.find(b"\n", start)
    end_line = raw.find(b"\n", stop)
    end_line = len(raw) if end_line < 0 else end_line + 1
    require(raw[start:start_line].rstrip(b"\r") == begin and
            raw[stop:end_line].rstrip(b"\r\n") == end,
            "MARKER", "Managed markers must be complete comment lines")
    return raw[:start], raw[end_line:], raw[start:end_line]


def without_records(data, paths):
    result = copy.deepcopy(data)
    skills = result.get("skills")
    if skills is not None:
        rows = [row for row in skill_rows(result) if identity(row["path"]) not in paths]
        if rows:
            skills["config"] = rows
        else:
            skills.pop("config", None)
        if not skills:
            result.pop("skills", None)
    return result


@dataclass(frozen=True)
class ProfilePlan:
    config: Path
    before: Snapshot
    after: bytes
    summary: dict


def build_plan(config, skills_roots, registry_path=REGISTRY):
    config = absolute(config)
    before = snapshot(config)
    parsed = parse(before.data)
    skill_rows(parsed)
    try:
        entries = json.loads(Path(registry_path).read_text())["skills"]
        kinds = {entry["id"]: entry["kind"] for entry in entries}
        require(len(kinds) == len(entries) and all(kind in {"core", "tool", "specialist"}
                for kind in kinds.values()), "REGISTRY", "Invalid or duplicate registry skill identities")
    except (OSError, ValueError, KeyError, TypeError):
        raise ProfileError("REGISTRY", "Cannot read valid skill identity metadata") from None
    prefix, suffix, owned = owned_block(before.data)
    owned_rows = skill_rows(parse(owned)) if owned else []
    require(all(set(row) == {"path", "enabled"} for row in owned_rows),
            "MARKER", "Managed block contains unsupported settings")
    owned_paths = {identity(row["path"]) for row in owned_rows}
    manual_rows = [row for row in skill_rows(parsed) if identity(row["path"]) not in owned_paths]
    manual_paths = {identity(row["path"]) for row in manual_rows}
    targets, core, unknown, manual = [], set(), set(), set()
    seen = set()
    for folder in skills_roots:
        folder = absolute(folder)
        require(".system" not in folder.parts and ".system" not in folder.resolve().parts,
                "SCOPE", "Built-in system roots are outside this profile")
        require(folder.is_dir(), "SCOPE", "Selected user skill root must exist")
        for path in sorted(folder.glob("*/SKILL.md")):
            if not path.is_file() or ".system" in path.parts:
                continue
            name = path.parent.name
            resolved = identity(path)
            if resolved in seen:
                continue
            seen.add(resolved)
            if declared_name(path) != name:
                unknown.add(name)
            elif kinds.get(name) == "core":
                core.add(name)
            elif name in kinds or name in HOST_OPTIONAL:
                if resolved in manual_paths:
                    manual.add(name)
                else:
                    targets.append((name, str(path)))
            else:
                unknown.add(name)
    for row in owned_rows:
        name = Path(row["path"]).parent.name
        require(kinds.get(name) in {"tool", "specialist"} or name in HOST_OPTIONAL,
                "SCOPE", "Managed block contains a no-longer-recognized optional skill")
    targets.sort()
    lines = [BEGIN]
    for _, path in targets:
        lines.extend(["[[skills.config]]", "path = " + json.dumps(path), "enabled = false", ""])
    lines.append(END)
    block = ("\n".join(lines) + "\n").encode() if targets else b""
    if owned is None:
        separator = b"\n" if prefix.endswith(b"\n") else b"\n\n"
        after = prefix + ((separator if prefix else b"") + block if block else b"")
    else:
        after = prefix + block + suffix
    generated = parse(after)
    generated_paths = {identity(path) for _, path in targets}
    require(without_records(parsed, owned_paths) == without_records(generated, generated_paths),
            "SEMANTIC", "Managed markers would change non-managed settings")
    for _, path in targets:
        rows = [row for row in skill_rows(generated) if identity(row["path"]) == identity(path)]
        require(len(rows) == 1 and rows[0] == {"path": path, "enabled": False},
                "SEMANTIC", "Managed settings are not native skill records")
    summary = {"action": "plan", "config": str(config), "changed": before.data != after,
               "input_fingerprint": before.fingerprint, "before_sha256": digest(before.data),
               "after_sha256": digest(after), "core_preserved": sorted(core),
               "disabled": [name for name, _ in targets], "disabled_count": len(targets),
               "unknown_preserved": sorted(unknown), "manual_preserved": sorted(manual)}
    return ProfilePlan(config, before, after, summary)


def check_current(path, expected):
    require(snapshot(path) == expected, "CONFLICT", "Selected configuration changed; plan again")


def atomic_write(path, data, mode, expected=None):
    fd, name = tempfile.mkstemp(prefix="." + path.name + "-", dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(fd, "wb") as stream:
            os.fchmod(stream.fileno(), mode)
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if expected is not None:
            check_current(path, expected)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def private_backup_root(path):
    path = absolute(path)
    resolved = path.resolve(strict=False)
    ancestors = {path, *path.parents, resolved, *resolved.parents}
    require(not path.is_symlink() and not resolved.is_relative_to(ROOT.resolve()) and
            not any((parent / ".git").exists() for parent in ancestors),
            "SCOPE", "Backups must be in a private directory outside repositories")
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    info = path.stat()
    require(path.is_dir() and stat.S_IMODE(info.st_mode) == 0o700 and info.st_uid == os.getuid(),
            "SCOPE", "Backup root must be user-owned with mode 0700")
    return path


def apply_profile(plan, backup_root, expected_fingerprint=None):
    require(expected_fingerprint is None or expected_fingerprint == plan.before.fingerprint,
            "CONFLICT", "Selected configuration differs from the supplied preflight fingerprint")
    check_current(plan.config, plan.before)
    result = dict(plan.summary, action="apply")
    if plan.before.data == plan.after:
        return dict(result, changed=False, receipt=None)
    require(plan.config.parent.is_dir(), "SCOPE", "Configuration parent directory must already exist")
    backup_root = private_backup_root(backup_root)
    backup = Path(tempfile.mkdtemp(prefix="lean-skills-", dir=backup_root))
    backup.chmod(0o700)
    original = backup / "original.toml"
    fd = os.open(original, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(plan.before.data)
        stream.flush()
        os.fsync(stream.fileno())
    receipt = backup / "receipt.json"
    record = {"schema_version": 1, "at": datetime.now(timezone.utc).isoformat(), "status": "prepared",
              "target": str(plan.config.resolve(strict=False)), "original_exists": plan.before.exists,
              "original_mode": plan.before.mode, "original_sha256": digest(plan.before.data),
              "result_sha256": digest(plan.after), "backup_file": "original.toml"}
    atomic_write(receipt, (json.dumps(record, indent=2) + "\n").encode(), 0o600)
    atomic_write(plan.config, plan.after, plan.before.mode, plan.before)
    record["status"] = "applied"
    atomic_write(receipt, (json.dumps(record, indent=2) + "\n").encode(), 0o600)
    return dict(result, changed=True, receipt=str(receipt))


def restore_profile(receipt, config):
    receipt, config = absolute(receipt), absolute(config)
    require(not receipt.is_symlink() and receipt.is_file(), "INTEGRITY", "Receipt must be a regular file")
    try:
        record = json.loads(receipt.read_text())
        require(record["schema_version"] == 1 and isinstance(record["original_exists"], bool) and
                isinstance(record["original_mode"], int) and 0 <= record["original_mode"] <= 0o777 and
                record["backup_file"] == "original.toml", "INTEGRITY", "Invalid recovery receipt")
        require(record["target"] == str(config.resolve(strict=False)), "TARGET", "Receipt target does not match selected configuration")
        original = receipt.parent / record["backup_file"]
        require(not original.is_symlink() and original.is_file(), "INTEGRITY", "Missing regular backup file")
        require(stat.S_IMODE(receipt.parent.stat().st_mode) == 0o700 and
                all(stat.S_IMODE(p.stat().st_mode) == 0o600 and p.stat().st_uid == os.getuid()
                    for p in (receipt, original)), "INTEGRITY", "Recovery files must remain private and user-owned")
        data = original.read_bytes()
        require(digest(data) == record["original_sha256"], "INTEGRITY", "Backup digest does not match receipt")
        current = snapshot(config)
        old = Snapshot(record["original_exists"], data, record["original_mode"])
        if current == old:
            return {"action": "restore", "config": str(config), "changed": False}
        require(current.exists and digest(current.data) == record["result_sha256"] and
                current.mode == record["original_mode"], "CONFLICT", "Configuration changed after profile application")
        if old.exists:
            atomic_write(config, data, old.mode, current)
        else:
            check_current(config, current)
            config.unlink()
        return {"action": "restore", "config": str(config), "changed": True,
                "restored_sha256": digest(data), "original_exists": old.exists}
    except (OSError, ValueError, KeyError, TypeError) as error:
        if isinstance(error, ProfileError):
            raise
        raise ProfileError("INTEGRITY", "Cannot read a valid recovery receipt or backup") from None


def main(argv=None):
    default_config = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))) / "config.toml"
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("plan", "apply"):
        child = commands.add_parser(command)
        child.add_argument("--config", type=Path, default=default_config)
        child.add_argument("--skills-root", type=Path, action="append")
        child.add_argument("--registry", type=Path, default=REGISTRY)
        if command == "apply":
            child.add_argument("--backup-root", type=Path, default=Path.home() / ".agents/skill-profile-backups")
            child.add_argument("--expected-fingerprint")
    child = commands.add_parser("restore")
    child.add_argument("--config", type=Path, default=default_config)
    child.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args(argv if argv is not None else (sys.argv[1:] or ["plan"]))
    try:
        if args.command == "restore":
            result = restore_profile(args.receipt, args.config)
        else:
            roots = args.skills_root or [Path.home() / ".agents/skills", Path.home() / ".codex/skills"]
            plan = build_plan(args.config, roots, args.registry)
            result = plan.summary if args.command == "plan" else apply_profile(plan, args.backup_root, args.expected_fingerprint)
        print(json.dumps(result, indent=2))
        return 0
    except (ProfileError, OSError) as error:
        code = error.code if isinstance(error, ProfileError) else "IO"
        message = str(error) if isinstance(error, ProfileError) else "Selected filesystem operation failed"
        print(json.dumps({"error": code, "message": message}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
