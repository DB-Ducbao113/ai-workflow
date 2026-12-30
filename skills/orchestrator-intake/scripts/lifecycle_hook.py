#!/usr/bin/env python3
"""Session-scoped, host-neutral lifecycle hooks for Agent Company OS.

The command receives a lifecycle event as JSON on stdin. It NEVER dispatches
workers, performs user operations, or claims that a check passed. Stop decisions
read the authoritative execution ledger. Bind or arm a task deliberately.
"""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sqlite3
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
MAX_STDIN_BYTES = 131072
MAX_REPEATED_STOPS = 3
EVENTS = {"SessionStart", "Stop", "PreCompact", "PostCompact",
          "SubagentStop", "SessionEnd", "StopFailure"}


def state_home():
    return Path(os.environ.get("ACO_HOOK_STATE_DIR", str(Path.home() / ".agent-company-os" / "hooks"))).expanduser().resolve()


@contextmanager
def database():
    root = state_home()
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    path = root / "sessions.sqlite3"
    is_new = not path.exists()
    conn = sqlite3.connect(path, timeout=5)
    try:
        if is_new:
            os.chmod(path, 0o600)
        conn.execute("PRAGMA busy_timeout=5000")
        conn.execute("CREATE TABLE IF NOT EXISTS bindings ("
                     "session_id TEXT PRIMARY KEY, task TEXT NOT NULL, workspace TEXT NOT NULL,"
                     "fingerprint TEXT NOT NULL DEFAULT '', repeated INTEGER NOT NULL DEFAULT 0)")
        conn.execute("CREATE TABLE IF NOT EXISTS armed ("
                     "workspace TEXT PRIMARY KEY, task TEXT NOT NULL, created INTEGER NOT NULL)")
        with conn:
            yield conn
    finally:
        conn.close()


def stamp():
    return datetime.now(timezone.utc).isoformat()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def atomic_json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent,
                                     delete=False) as stream:
        temporary = Path(stream.name)
        try:
            json.dump(payload, stream, sort_keys=True, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            temporary.unlink(missing_ok=True)
            raise
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def normalize_task(task):
    path = Path(task).expanduser().resolve()
    if not path.is_dir():
        raise ValueError("task folder does not exist")
    return str(path)


def bind(session, task, workspace):
    if not session or not session.strip():
        raise ValueError("session ID is required")
    task = normalize_task(task)
    workspace = str(Path(workspace).expanduser().resolve())
    if not Path(workspace).is_dir():
        raise ValueError("workspace root does not exist")
    with database() as conn:
        existing = conn.execute("SELECT task, workspace FROM bindings WHERE session_id=?",
                                (session,)).fetchone()
        if existing and existing != (task, workspace):
            raise ValueError("session is already bound; unbind explicitly before switching tasks")
        conn.execute("INSERT OR IGNORE INTO bindings(session_id, task, workspace) VALUES (?, ?, ?)",
                     (session, task, workspace))
    return {"bound": True, "session_id": session, "task": task, "workspace": workspace}


def arm(task, workspace):
    task = normalize_task(task)
    workspace = str(Path(workspace).expanduser().resolve())
    if not Path(workspace).is_dir():
        raise ValueError("workspace root does not exist")
    with database() as conn:
        conn.execute("INSERT INTO armed(workspace, task, created) VALUES (?, ?, ?)"
                     " ON CONFLICT(workspace) DO UPDATE SET task=excluded.task, created=excluded.created",
                     (workspace, task, int(datetime.now(timezone.utc).timestamp())))
    return {"armed": True, "task": task, "workspace": workspace,
            "next": "The next matching lifecycle event binds exactly one session"}


def session_binding(session, cwd):
    if not isinstance(session, str) or not session or not isinstance(cwd, str) or not cwd:
        return None
    if not (state_home() / "sessions.sqlite3").is_file():
        # A plugin may be installed across many unrelated projects; never
        # create any hook state until a task was explicitly bound or armed.
        return None
    workdir = Path(cwd).expanduser().resolve()
    with database() as conn:
        conn.execute("BEGIN IMMEDIATE")
        saved = conn.execute("SELECT task, workspace FROM bindings WHERE session_id=?",
                             (session,)).fetchone()
        if saved is None:
            pending = conn.execute("SELECT workspace, task, created FROM armed").fetchall()
            eligible = [(Path(workspace), task, created) for workspace, task, created in pending
                        if workdir.is_relative_to(Path(workspace))
                        and int(datetime.now(timezone.utc).timestamp()) - created < 86400]
            if eligible:
                root, task, _ = max(eligible, key=lambda item: len(item[0].parts))
                conn.execute("DELETE FROM armed WHERE workspace=?", (str(root),))
                conn.execute("INSERT INTO bindings(session_id, task, workspace) VALUES (?, ?, ?)",
                             (session, task, str(root)))
                saved = (task, str(root))
        # Exact session binding survives cd/worktree moves. Workspace limits
        # only the initial one-shot arm claim, never an already-bound session.
        if saved and Path(saved[0]).is_dir():
            return Path(saved[0])
    return None


def queue(task):
    script = ROOT / "scripts" / "execution-loop.py"
    if not script.is_file():
        raise FileNotFoundError("Agent Company OS execution-loop.py is unavailable; use full repository or plugin")
    spec = importlib.util.spec_from_file_location("aco_execution_loop", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.next_actions(task)


def fingerprint(task, outcome):
    ledger = task / "loop-state.json"
    contents = {"queue": outcome, "ledger_sha256": digest(ledger) if ledger.is_file() else None}
    return hashlib.sha256(json.dumps(contents, sort_keys=True).encode()).hexdigest()


def update_streak(session, task, outcome):
    signature = fingerprint(task, outcome)
    with database() as conn:
        conn.execute("BEGIN IMMEDIATE")
        old = conn.execute("SELECT fingerprint, repeated FROM bindings WHERE session_id=?",
                           (session,)).fetchone()
        if old is None:
            return 1
        repeated = old[1] + 1 if old[0] == signature else 1
        conn.execute("UPDATE bindings SET fingerprint=?, repeated=? WHERE session_id=?",
                     (signature, repeated, session))
    return repeated


def summary(task, outcome):
    if outcome.get("decision") == "CONTINUE":
        entries = outcome.get("actions", [])[:12]
        steps = ", ".join(f"{row['node']}:{row['action']}" for row in entries)
        if len(outcome.get("actions", [])) > 12:
            steps += ", ... (read ledger for remaining actions)"
        return f"{outcome['decision']} — {steps}"
    if outcome.get("decision") == "CHECKPOINT":
        held = outcome.get("held", [])[:8]
        return "CHECKPOINT — " + ", ".join(
            f"{row['node']}:{row['state']} ({row.get('next_action') or 'reconcile blocker'})"
            for row in held)
    return outcome.get("decision", "UNKNOWN")


def checkpoint(task, session, event, outcome):
    path = task / ".hook-runtime" / (hashlib.sha256(session.encode()).hexdigest()[:24] + ".json")
    ledger = task / "loop-state.json"
    atomic_json(path, {
        "schema": 1, "recorded_at": stamp(), "event": event, "task": str(task),
        "decision": outcome.get("decision"), "summary": summary(task, outcome),
        "ledger_sha256": digest(ledger) if ledger.is_file() else None,
        "next_actions": outcome.get("actions", [])[:32],
        "held": outcome.get("held", [])[:32],
        "note": "Diagnostic checkpoint only; authoritative state is loop-state.json and gate evidence."
    })
    return path


def hook(event):
    if not isinstance(event, dict):
        return {}
    event_name = event.get("hook_event_name")
    if event_name not in EVENTS:
        return {}
    session = event.get("session_id")
    task = session_binding(session, event.get("cwd"))
    if task is None:
        return {}
    try:
        outcome = queue(task)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, sqlite3.Error) as exc:
        outcome = {"decision": "ERROR", "error": str(exc), "actions": []}
    checkpoint(task, session, event_name, outcome)
    decision = outcome.get("decision")
    note = summary(task, outcome)
    context = (f"Agent Company OS task {task}: {note}. Re-open STATUS.md and loop-state.json. "
               "Continue only authorized ready actions, reconcile real worker results, and verify final "
               "closure before reporting completion. Never convert CHECKPOINT or ERROR to PASS.")
    if event_name == "Stop":
        if decision == "COMPLETE":
            update_streak(session, task, outcome)
            return {}
        if decision == "CHECKPOINT":
            update_streak(session, task, outcome)
            return {"systemMessage": f"Agent Company OS task remains INCOMPLETE: {note}"}
        repeated = update_streak(session, task, outcome)
        if repeated >= MAX_REPEATED_STOPS:
            return {"systemMessage": (
                f"Agent Company OS INCOMPLETE; identical state reached {repeated} Stop events. "
                "Stop continuation suppressed to prevent an infinite loop. Reconcile this task "
                "from its persistent checkpoint on the next invocation. " + note)}
        return {"decision": "block", "reason": context}
    if event_name == "SessionStart":
        return {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": context}}
    if event_name == "PreCompact":
        # Claude Code inserts stdout into its compaction prompt; Codex may ignore plain text.
        return context
    if event_name == "SubagentStop":
        return {"hookSpecificOutput": {"hookEventName": "SubagentStop",
                                        "additionalContext": (
                                            "A subagent stopped. Match its actual identity and dispatch receipt, "
                                            "verify the submitted artifact, and update the task ledger. " + context)}}
    if event_name == "PostCompact":
        # A compacted model may retain the task summary but lose skill instructions.
        # Re-read only the canonical loader and the skills selected for this task;
        # the hook itself never executes skill content or expands the selection.
        reload = (" POST-COMPACTION SKILL RELOAD REQUIRED before any further work: "
                  "read the CURRENT ai-workflow/skills/orchestrator-intake/SKILL.md and "
                  "ai-workflow/workflow/SKILL-SELECTION.md from disk; inspect this "
                  "task's dispatch-plan.json and 00-spec-and-routing.md to recover "
                  "the currently selected skill IDs; resolve their paths against "
                  "skills-index/SKILL-REGISTRY.json and re-read ONLY those selected "
                  "SKILL.md files from disk. Reconcile task STATUS.md, loop-state.json, "
                  "live source and worker status before resuming. Do not load all skills, "
                  "trust the compacted summary as skill text, or mark a gate PASS "
                  "merely because context was restored. If a selected skill or routing "
                  "record is missing, report BLOCKED instead of guessing.")
        return {"hookSpecificOutput": {"hookEventName": "PostCompact", "additionalContext": context + reload}}
    # SessionEnd / StopFailure: persist only; do not override host lifecycle.
    return {}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    b = sub.add_parser("bind", help="bind an exact session ID to an active task")
    b.add_argument("--task", required=True)
    b.add_argument("--session-id", required=True)
    b.add_argument("--workspace", required=True)
    a = sub.add_parser("arm", help="bind the NEXT session event under workspace, once")
    a.add_argument("--task", required=True)
    a.add_argument("--workspace", required=True)
    u = sub.add_parser("unbind", help="clear a session binding")
    u.add_argument("--session-id", required=True)
    e = sub.add_parser("event", help="read event JSON from stdin")
    e.add_argument("name", choices=sorted(EVENTS))
    args = parser.parse_args()
    try:
        if args.action == "bind":
            result = bind(args.session_id, args.task, args.workspace)
        elif args.action == "arm":
            result = arm(args.task, args.workspace)
        elif args.action == "unbind":
            with database() as conn:
                conn.execute("DELETE FROM bindings WHERE session_id=?", (args.session_id,))
            result = {"unbound": True, "session_id": args.session_id}
        else:
            raw = sys.stdin.buffer.read(MAX_STDIN_BYTES + 1)
            if len(raw) > MAX_STDIN_BYTES:
                raise ValueError("hook input exceeds size limit")
            payload = json.loads(raw)
            if not isinstance(payload, dict):
                raise ValueError("hook input must be a JSON object")
            result = hook(payload) if payload.get("hook_event_name") == args.name else {}
        if isinstance(result, str):
            print(result)
        else:
            print(json.dumps(result))
    except (OSError, ValueError, TypeError, KeyError, sqlite3.Error, json.JSONDecodeError) as exc:
        # Do not break unrelated sessions or crash the host. A bound task with
        # an invalid ledger returns ERROR from hook() and blocks a bounded Stop.
        print(json.dumps({"systemMessage": "Agent Company OS hook error: " + str(exc)}))
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
