#!/usr/bin/env python3
"""Persist and evaluate an Orchestrator work queue; never dispatch host actions."""
import argparse
from datetime import datetime, timezone
from functools import wraps
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = {"RESERVED", "RUNNING", "SUBMITTED"}
READY = {"PENDING", "REWORK", "STALE", "REPLACE_READY"}
HELD = {"BLOCKED", "WAITING_USER"}
CANONICAL_GATES = {
    "gate-0": "orchestrator-intake", "gate-1": "business-analyst",
    "gate-2": "solution-architect", "gate-3": "ui-ux-design",
    "gate-4": "security-engineer", "gate-5": "developer",
    "gate-5b": "code-review", "gate-6": "integration-engineer",
    "gate-7": "qa-tester", "gate-8": "release-devops",
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, data):
    # Single prime is the only writer. Atomic replacement protects interruption.
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                     delete=False) as stream:
        tmp = Path(stream.name)
        try:
            json.dump(data, stream, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def serialized(operation):
    """Serialize task-local read/modify/write transactions across processes."""
    @wraps(operation)
    def wrapped(task, *args, **kwargs):
        # SQLite provides a cross-platform OS-backed lock, released on process death.
        # The JSON ledger remains authoritative; never delete the lock DB mid-run.
        require(task.is_dir(), "task directory does not exist")
        connection = sqlite3.connect(task / ".loop-lock.sqlite3", timeout=10)
        try:
            connection.execute("BEGIN IMMEDIATE")
            require(not (task / ".qa-cleanup-transaction.json").exists(),
                    "task is frozen by active QA cleanup transaction; finish or reconcile it first")
            require(not (task / "CLEANUP-RECEIPT.md").exists(),
                    "task was already accepted and its QA evidence cleaned; do not mutate old ledger")
            result = operation(task, *args, **kwargs)
            connection.commit()
            return result
        finally:
            connection.close()
    return wrapped


def graph(task):
    route = load(task / "dispatch-plan.json")
    plan = load(task / "loop-plan.json")
    rows = plan["nodes"]
    require(isinstance(rows, list) and rows, "empty loop plan")
    require(all(isinstance(r, dict) and isinstance(r.get("id"), str) and r["id"]
                and r.get("kind") in {"worker", "check"} and isinstance(r.get("depends_on"), list)
                and all(isinstance(d, str) for d in r["depends_on"]) for r in rows), "invalid node")
    nodes = {r["id"]: r for r in rows}
    require(len(nodes) == len(rows), "duplicate node")
    workers = {r["id"] for r in rows if r["kind"] == "worker"}
    require(workers == set(route["selected"]), "worker nodes must match selected skills")
    for row in route["assignments"]:
        require(set(row["depends_on"]) <= set(nodes[row["skill"]]["depends_on"]),
                "missing routed dependency: " + row["skill"])
    for name, row in nodes.items():
        deps = row["depends_on"]
        require(len(deps) == len(set(deps)) and set(deps) <= nodes.keys(),
                "invalid dependencies: " + name)
    require("closure" in nodes and nodes["closure"]["kind"] == "check", "missing closure check")
    visiting, done = set(), set()

    def visit(name):
        require(name not in visiting, "dependency cycle: " + name)
        if name in done:
            return
        visiting.add(name)
        for dep in nodes[name]["depends_on"]:
            visit(dep)
        visiting.remove(name)
        done.add(name)

    visit("closure")
    require(done == nodes.keys(), "closure must transitively depend on every node")
    return nodes


def plan_hash(task):
    return {name: digest(task / name) for name in ("dispatch-plan.json", "loop-plan.json")}


def evidence(task, relative):
    path = (task / relative).resolve()
    require(path.is_relative_to(task.resolve()) and path.is_file(), "evidence must be a task-local file")
    require(path.stat().st_size > 0, "empty evidence")
    return {"path": relative, "sha256": digest(path)}


def gate_sources(task):
    """Track the policy and spec inputs used to grant a canonical gate verdict."""
    sources = {
        "spec": task / "00-spec-and-routing.md",
        "checklist": ROOT / "workflow/gate-checklists.json",
        "gate_verifier": ROOT / "scripts/verify-gate.py",
        "spec_verifier": ROOT / "scripts/verify-spec.py",
    }
    require(all(path.is_file() for path in sources.values()),
            "canonical gate verification sources are missing")
    return {name: digest(path) for name, path in sources.items()}


def verify_canonical_gate(task, name, submission):
    """Reject unverified Gate PASS; verify the submitted report itself."""
    if name not in CANONICAL_GATES:
        return None
    report = (task / submission["path"]).resolve()
    require(report.suffix.lower() == ".md", "canonical gate submission must be a Markdown report")
    sources = gate_sources(task)
    result = subprocess.run([
        sys.executable, str(ROOT / "scripts/verify-gate.py"), str(report),
        "--gate", CANONICAL_GATES[name], "--evidence-manifest",
    ], cwd=ROOT, capture_output=True, text=True)
    require(result.returncode == 0,
            f"{name} canonical gate verification failed (exit {result.returncode}): "
            + (result.stdout + result.stderr)[-2500:])
    manifest = json.loads(result.stdout)
    require(manifest.get("gate") == CANONICAL_GATES[name]
            and isinstance(manifest.get("evidence"), list)
            and manifest["evidence"], "canonical checker returned no evidence manifest")
    return {"gate": CANONICAL_GATES[name], "sources": sources,
            "evidence": manifest["evidence"]}


@serialized
def initialize(task):
    target = task / "loop-state.json"
    require(not target.exists(), "state already exists; resume, do not initialize again")
    nodes = graph(task)
    result = subprocess.run([sys.executable, str(ROOT / "scripts/validate-skill-registry.py"),
                             "--verify-dispatch-plan", str(task / "dispatch-plan.json")],
                            capture_output=True, text=True)
    require(result.returncode == 0, "dispatch plan rejected: " + result.stdout + result.stderr)
    state = {"schema": 1, "plans": plan_hash(task),
             "nodes": {name: {"state": "PENDING", "attempt": None, "worker": None}
                       for name in nodes}, "journal": []}
    save(target, state)
    return state


def current(task):
    state = load(task / "loop-state.json")
    require(state["schema"] == 1 and state["plans"] == plan_hash(task),
            "plan changed; reconcile scope and affected evidence before continuing")
    nodes = graph(task)
    require(set(state["nodes"]) == set(nodes), "state and plan disagree")
    return nodes, state


def ready(nodes, state, name):
    return all(state["nodes"][dep]["state"] == "PASS" for dep in nodes[name]["depends_on"])


def accepted_evidence_current(task, state):
    for name, row in state["nodes"].items():
        if row["state"] == "PASS":
            try:
                for key in ("submitted", "accepted"):
                    require(evidence(task, row[key]["path"]) == row[key], "changed evidence")
                if name in CANONICAL_GATES:
                    require(row.get("gate_verification") ==
                            verify_canonical_gate(task, name, row["submitted"]),
                            "gate verification or its inputs changed")
            except (OSError, ValueError, KeyError, TypeError):
                yield name


def next_actions(task):
    nodes, state = current(task)
    stale = list(accepted_evidence_current(task, state))
    if stale:
        return {"decision": "CONTINUE", "actions": [{"node": n, "action": "INVALIDATE"} for n in stale]}
    actions = []
    for name, row in state["nodes"].items():
        status = row["state"]
        if status == "RECOVERING":
            actions.append({"node": name, "action": "CANCEL_OR_ISOLATE",
                            "attempt": row["attempt"], "worker": row["worker"]})
        elif status == "SUBMITTED":
            actions.append({"node": name, "action": "VERIFY", "attempt": row["attempt"]})
        elif status in {"RUNNING", "RESERVED"}:
            actions.append({"node": name, "action": "RECONCILE", "attempt": row["attempt"]})
        elif status in READY and ready(nodes, state, name):
            action = "RUN_CHECK" if nodes[name]["kind"] == "check" else (
                "SPAWN_REPLACEMENT" if status == "REPLACE_READY" else
                "REUSE_OR_DISPATCH" if row["worker"] else "DISPATCH")
            actions.append({"node": name, "action": action, "worker": row["worker"]})
    if actions:
        return {"decision": "CONTINUE", "actions": actions}
    if all(row["state"] == "PASS" for row in state["nodes"].values()):
        return {"decision": "COMPLETE", "actions": []}
    held = [{"node": name, "state": row["state"], "reason": row.get("reason"),
             "next_action": row.get("next_action")}
            for name, row in state["nodes"].items() if row["state"] in HELD]
    require(held, "no runnable action and no recorded blocker; reconcile ledger")
    return {"decision": "CHECKPOINT", "actions": [], "held": held}


@serialized
def record(task, name, event, attempt, worker, proof, reason, next_action):
    nodes, state = current(task)
    if event not in {"INVALIDATE", "BLOCK", "QUARANTINE"}:
        require(not list(accepted_evidence_current(task, state)),
                "accepted evidence changed; invalidate before advancing")
    require(name in nodes, "unknown node")
    row = state["nodes"][name]
    old = row["state"]
    artifact = evidence(task, proof)
    require(isinstance(reason, str) and reason.strip(), "record a reason")
    # Bind receipts to the current dispatch; a late report cannot unlock work.
    if event in {"START", "SUBMIT", "ACCEPT", "REWORK"} and nodes[name]["kind"] == "worker":
        require(attempt and attempt == row["attempt"], "wrong or stale dispatch attempt")
    if event == "RESERVE":
        require(nodes[name]["kind"] == "worker" and old in READY and ready(nodes, state, name),
                "worker is not ready for reservation")
        require(attempt and not any(e["event"] == "RESERVE" and e["attempt"] == attempt
                                    for e in state["journal"]), "dispatch ID must be unique")
        row.update(state="RESERVED", attempt=attempt)
    elif event == "START":
        require(old == "RESERVED" and worker and ready(nodes, state, name),
                "start requires reservation, ready dependencies and actual worker ID")
        require(not any(n != name and r["worker"] == worker for n, r in state["nodes"].items()),
                "worker already owns a different skill slot")
        require(not any(worker in r.get("retired_workers", []) for r in state["nodes"].values()),
                "retired worker cannot be assigned again in this task")
        # A changed ID is allowed only after documented quarantine of the old worker.
        require(row["worker"] in (None, worker), "reconcile/quarantine old worker before replacement")
        row.update(state="RUNNING", worker=worker)
    elif event == "SUBMIT":
        if nodes[name]["kind"] == "worker":
            require(old == "RUNNING" and worker == row["worker"], "submission lacks matching active worker")
        else:
            require(old in READY and ready(nodes, state, name), "check prerequisites are incomplete")
        row.update(state="SUBMITTED", submitted=artifact)
    elif event == "ACCEPT":
        require(old == "SUBMITTED" and ready(nodes, state, name), "acceptance prerequisites incomplete")
        require(evidence(task, row["submitted"]["path"]) == row["submitted"], "submission changed")
        require(artifact["sha256"] != row["submitted"]["sha256"],
                "acceptance needs separate verification evidence")
        gate_verification = verify_canonical_gate(task, name, row["submitted"])
        row.update(state="PASS", accepted=artifact)
        if gate_verification is not None:
            row["gate_verification"] = gate_verification
    elif event == "REWORK":
        require(old == "SUBMITTED", "rework needs a rejected submission")
        row.update(state="REWORK")
    elif event == "WORKER_FAILED":
        require(nodes[name]["kind"] == "worker" and old in ACTIVE | {"REWORK"},
                "worker failure requires an outstanding worker assignment")
        require(attempt and attempt == row["attempt"],
                "worker failure requires matching attempt and worker")
        # A host may return an ID and then fail before a running observation.
        # Record that ID from the actual failure receipt without inventing START.
        if old == "RESERVED" and row["worker"] is None and worker:
            require(not any(worker == r["worker"] or worker in r.get("retired_workers", [])
                            for r in state["nodes"].values()), "failed worker identity already bound or retired")
            row["worker"] = worker
        require(worker == row["worker"], "worker failure requires matching attempt and worker")
        row.update(state="RECOVERING", reason=reason, failure_evidence=artifact,
                   next_action="Cancel or isolate failed attempt before replacing it")
    elif event in {"BLOCK", "WAIT_USER"}:
        require(old not in HELD | {"PASS"} and next_action, "record blocker and resume action")
        row.update(state="BLOCKED" if event == "BLOCK" else "WAITING_USER",
                   resume_state=old, reason=reason, next_action=next_action)
    elif event == "RESUME":
        require(old in HELD, "node is not held")
        require(not row.get("reconciliation_required"),
                "quarantine invalidated attempt before resuming")
        row["state"] = row.pop("resume_state")
    elif event == "QUARANTINE":
        require(nodes[name]["kind"] == "worker" and old in {"BLOCKED", "RECOVERING"}
                and attempt and attempt == row["attempt"]
                and worker == row["worker"],
                "quarantine requires matching blocked worker attempt")
        require(old == "RECOVERING" or row["worker"] or row.get("reconciliation_required")
                or row.get("resume_state") == "RESERVED",
                "unknown reservation requires actual reconciliation evidence")
        require(artifact["sha256"] != row.get("failure_evidence", {}).get("sha256"),
                "quarantine needs separate recovery evidence")
        replacing = old == "RECOVERING" or row.get("resume_state") == "RECOVERING"
        if worker:
            row.setdefault("retired_workers", []).append(worker)
        row.update(worker=None, resume_state="STALE", reconciliation_required=False)
        if replacing:
            row.update(state="REPLACE_READY", next_action="Spawn a fresh worker for the same skill and scope")
    elif event == "INVALIDATE":
        require(old == "PASS", "only accepted evidence can be invalidated")
        affected = {name}
        while True:
            expanded = affected | {n for n, r in nodes.items() if affected.intersection(r["depends_on"])}
            if expanded == affected:
                break
            affected = expanded
        for n in affected:
            item = state["nodes"][n]
            if item["state"] in ACTIVE | {"RECOVERING"}:
                item.update(state="BLOCKED", resume_state="STALE", reason="upstream evidence invalidated",
                            reconciliation_required=nodes[n]["kind"] == "worker",
                            next_action="Reconcile and quarantine prior attempt before resume")
            elif item["state"] == "PASS":
                item["state"] = "STALE"
    else:
        raise ValueError("unknown event")
    state["journal"].append({"time": datetime.now(timezone.utc).isoformat(), "node": name,
                             "event": event, "previous": old, "state": row["state"],
                             "attempt": attempt, "worker": worker, "evidence": artifact,
                             "reason": reason, "next_action": next_action})
    save(task / "loop-state.json", state)


def stop_hook(task, session_id, event):
    """Codex Stop hook; explicitly scoped to one prime session and task."""
    if event.get("session_id") != session_id or event.get("hook_event_name") != "Stop":
        return {}
    try:
        outcome = next_actions(task)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        return {"decision": "block", "reason": f"Agent Company OS ledger invalid: {exc}. Repair or record the real interruption; do not claim completion."}
    if outcome["decision"] == "COMPLETE":
        return {}
    if outcome["decision"] == "CHECKPOINT":
        # A legitimate interruption can end a turn but never complete the task.
        return {"systemMessage": "Agent Company OS: INCOMPLETE checkpoint. Resume the same task after the recorded blocker is resolved."}
    actions = ", ".join(f"{a['node']}: {a['action']}" for a in outcome["actions"])
    return {"decision": "block", "reason": (
        f"Agent Company OS task {task.resolve()} remains open. Reload STATUS.md and its ledger, then execute the next actions: {actions}. "
        "Continue authorized independent work, reconcile uncertain attempts without duplicate dispatch, "
        "and record real blockers only when recovery is exhausted. Run the canonical final audit and "
        "assert-complete before reporting success. A progress report is not closure.")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", type=Path)
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init")
    init.add_argument("--previous-task", type=Path,
                      help="Guarded post-acceptance QA cleanup of an explicitly identified previous task")
    init.add_argument("--cleanup-confirmed", action="store_true",
                      help="Operator attests actual user approval for the specific previous task")
    sub.add_parser("next")
    sub.add_parser("assert-complete", help="exit 0 only for structural COMPLETE; 2 if still open")
    hook = sub.add_parser("stop-hook", help="emit a session-scoped Codex Stop hook decision")
    hook.add_argument("--session-id", required=True)
    event = sub.add_parser("record")
    event.add_argument("node")
    event.add_argument("event", choices=["RESERVE", "START", "SUBMIT", "ACCEPT", "REWORK", "WORKER_FAILED",
                                         "BLOCK", "WAIT_USER", "RESUME", "QUARANTINE", "INVALIDATE"])
    event.add_argument("--attempt")
    event.add_argument("--worker")
    event.add_argument("--evidence", required=True)
    event.add_argument("--reason", required=True)
    event.add_argument("--next-action")
    args = parser.parse_args()
    previous_cleanup = None
    try:
        if args.command == "stop-hook":
            print(json.dumps(stop_hook(args.task, args.session_id, json.load(sys.stdin))))
            return 0
        if args.command == "init":
            initialize(args.task)
            if args.previous_task is not None:
                # The new task is already initialized. Cleanup is a separate
                # guarded post-acceptance action; failure never silently
                # discards evidence or blocks unrelated authorized new work.
                cleanup_command = [sys.executable, str(ROOT / "scripts/task-artifact-cleanup.py"),
                                   "transition" if args.cleanup_confirmed else "plan",
                                   str(args.previous_task), "--next-task", str(args.task)]
                if args.cleanup_confirmed:
                    cleanup_command += ["--apply", "--confirm-user-approval"]
                try:
                    cleanup = subprocess.run(cleanup_command, capture_output=True, text=True)
                except OSError as exc:
                    cleanup = subprocess.CompletedProcess(cleanup_command, 2,
                                                          stdout=json.dumps({"error": str(exc)}))
                try:
                    previous_cleanup = json.loads(cleanup.stdout)
                except ValueError:
                    previous_cleanup = {"error": cleanup.stdout or cleanup.stderr or "Cleanup unavailable"}
                if cleanup.returncode or not args.cleanup_confirmed:
                    previous_cleanup["status"] = ("PARTIAL_CLEANUP" if
                        previous_cleanup.get("action") == "PARTIAL_CLEANUP" else "CLEANUP_PENDING")
                    previous_cleanup["exit_code"] = cleanup.returncode
                elif previous_cleanup.get("action") == "CLEANED" and previous_cleanup.get("ready") is True:
                    previous_cleanup["status"] = "CLEANED"
                else:
                    previous_cleanup["status"] = "CLEANUP_PENDING"
                    previous_cleanup["error"] = "Cleanup returned success without a verified CLEANED receipt"
        elif args.command == "record":
            record(args.task, args.node, args.event, args.attempt, args.worker,
                   args.evidence, args.reason, args.next_action)
        outcome = next_actions(args.task)
        if previous_cleanup is not None:
            outcome["previous_task_cleanup"] = previous_cleanup
        print(json.dumps(outcome, indent=2))
        if args.command == "assert-complete" and outcome["decision"] != "COMPLETE":
            return 2
    except (OSError, ValueError, KeyError, TypeError, AttributeError, sqlite3.Error) as exc:
        print(json.dumps({"decision": "ERROR", "error": str(exc)}))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
