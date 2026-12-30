#!/usr/bin/env python3
"""Capture emitted sources and first answers without exposing the evaluation rubric.

No provider is called. Emission records do not authenticate host identity or
prove comprehension. Use serialized commands and independent host observations.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import importlib.util
import json
import os
from pathlib import Path
import sys


SPEC = importlib.util.spec_from_file_location("capture_evals", Path(__file__).with_name("skill-evals.py"))
evals = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(evals)
require = evals.require


def now():
    return datetime.now(timezone.utc).isoformat()


def write_state(path, state):
    temporary = path.with_suffix(".tmp")
    evals.save(temporary, state)
    os.replace(temporary, path)


def initialize(run_dir, evaluator):
    """Parent-only preparation; the index deliberately contains no expectations."""
    run = Path(run_dir).absolute()
    require(isinstance(evaluator, str) and evaluator.strip(), "Missing observed evaluator")
    plan = evals.load(run / "plan.json")
    require(not evals.validate_plan(run, plan), "Stale evaluation plan")
    sources = {s["skill"]: s for s in plan["sources"]}
    cases = []
    for case in plan["cases"]:
        data = evals.load(evals.safe_path(run, case["input"]))
        source = sources[case["key"].split("/")[0]]
        skill = Path(source["path"])
        allowed = {str(evals.safe_path(skill, rel)): digest
                   for rel, digest in source["sha256"].items()
                   if rel == "SKILL.md" or rel.startswith(("references/", "scripts/"))
                   or rel in data["files"]}
        require(str(skill / "evals/evals.json") not in allowed, "Rubric cannot be a source")
        cases.append({"key": case["key"], "input": case["input"],
                      "input_sha256": case["input_sha256"], "response": case["response"],
                      "mandatory": str(skill / "SKILL.md"), "allowed": allowed})
    folder = evals.safe_path(run, "capture")
    folder.mkdir(exist_ok=False)
    index = {"schema_version": 1, "run_id": plan["run_id"],
             "evaluator": evaluator, "cases": cases,
             "tools": {str(Path(__file__).absolute()): evals.digest(Path(__file__)),
                       str(Path(evals.__file__).absolute()): evals.digest(Path(evals.__file__))}}
    evals.save(folder / "index.json", index)
    evals.save(folder / "state.json", {"index_sha256": evals.digest(folder / "index.json"),
               "started_at": now(), "active": None, "completed": []})
    return {"run_id": plan["run_id"], "cases": len(cases), "status": "initialized"}


class Capture:
    def __init__(self, run_dir, output=None):
        self.run = Path(run_dir).absolute()
        self.output = sys.stdout if output is None else output
        self.index_path = evals.safe_path(self.run, "capture/index.json")
        self.state_path = evals.safe_path(self.run, "capture/state.json")
        self.index = evals.load(self.index_path)
        self.state = evals.load(self.state_path)
        require(evals.digest(self.index_path) == self.state["index_sha256"], "Capture index changed")
        for path, digest in self.index["tools"].items():
            self.checked_bytes(Path(path), digest)
        self.cases = {c["key"]: c for c in self.index["cases"]}

    @staticmethod
    def checked_bytes(path, expected):
        require(not any(p.is_symlink() for p in (path, *path.parents)), "Symlink source/artifact forbidden")
        raw = path.read_bytes()
        import hashlib
        require(hashlib.sha256(raw).hexdigest() == expected, f"Source/artifact hash mismatch: {path}")
        return raw

    def flush(self):
        self.state["updated_at"] = now()
        write_state(self.state_path, self.state)

    def emit(self, path, raw, digest, kind):
        self.output.write(f"\n{kind.upper()} {path}\n" + raw.decode("utf-8") + "\n")
        self.output.flush()
        return {"kind": kind, "path": str(path), "sha256": digest, "emitted_at": now()}

    def begin(self, key):
        require(key in self.cases, "Unknown case")
        require(self.state["active"] is None, "Previous case still active")
        require(not any(c["key"] == key for c in self.state["completed"]), "Case already completed")
        case = self.cases[key]
        target = evals.safe_path(self.run, case["response"])
        require(not target.exists(), "First response already exists")
        path = evals.safe_path(self.run, case["input"])
        raw = self.checked_bytes(path, case["input_sha256"])
        skill = Path(case["mandatory"])
        skill_raw = self.checked_bytes(skill, case["allowed"][str(skill)])
        emissions = [self.emit(path, raw, case["input_sha256"], "input"),
                     self.emit(skill, skill_raw, case["allowed"][str(skill)], "source")]
        self.state["active"] = {"key": key, "started_at": now(), "emissions": emissions}
        self.flush()

    def sources(self, names):
        active = self.state["active"]
        require(active is not None, "No active case")
        case = self.cases[active["key"]]
        pending = []
        for name in names:
            path = Path(name).absolute()
            require(str(path) in case["allowed"], "Source not allowed for current case")
            digest = case["allowed"][str(path)]
            pending.append((path, self.checked_bytes(path, digest), digest))
        for path, raw, digest in pending:
            active["emissions"].append(self.emit(path, raw, digest, "source"))
        self.flush()

    def check_emissions(self, record):
        key = record["key"]
        require(key in self.cases, "Unknown recorded case")
        case = self.cases[key]
        input_path = evals.safe_path(self.run, case["input"])
        self.checked_bytes(input_path, case["input_sha256"])
        emissions = record.get("emissions", [])
        require(any(e.get("kind") == "input" and e.get("path") == str(input_path)
                    and e.get("sha256") == case["input_sha256"] for e in emissions),
                "Missing mandatory input emission")
        require(any(e.get("kind") == "source" and e.get("path") == case["mandatory"]
                    for e in emissions), "Missing mandatory skill emission")
        for event in emissions:
            require(isinstance(event.get("emitted_at"), str) and event["emitted_at"], "Missing emission time")
            if event["kind"] == "input":
                expected = case["input_sha256"] if event["path"] == str(input_path) else None
            else:
                require(event["kind"] == "source", "Unknown emission kind")
                expected = case["allowed"].get(event["path"])
            require(expected and event["sha256"] == expected, "Invalid emission source/hash")
            self.checked_bytes(Path(event["path"]), expected)

    def save(self, request):
        require(isinstance(request, dict) and set(request) == {"key", "answer", "execution_id"},
                "Save fields must be key, answer and execution_id only")
        active = self.state["active"]
        require(active is not None and active["key"] == request["key"], "No matching active case")
        require(isinstance(request["answer"], str) and request["answer"].strip(), "Empty answer")
        require(isinstance(request["execution_id"], str) and request["execution_id"].strip(),
                "Missing actual execution ID")
        self.check_emissions(active)
        case = self.cases[active["key"]]
        target = evals.safe_path(self.run, case["response"])
        with target.open("x", encoding="utf-8") as stream:
            stream.write(request["answer"])
        completed = dict(active, execution_id=request["execution_id"], finished_at=now(),
                         response_sha256=evals.digest(target))
        self.state["completed"].append(completed)
        self.state["active"] = None
        self.flush()
        return {"saved": case["key"], "completed": len(self.state["completed"])}

    def verify(self):
        seen = set()
        for record in self.state["completed"]:
            require(record["key"] not in seen, "Duplicate completed case")
            seen.add(record["key"])
            self.check_emissions(record)
            require(isinstance(record.get("execution_id"), str) and record["execution_id"].strip(),
                    "Missing actual execution ID")
            self.checked_bytes(evals.safe_path(self.run, self.cases[record["key"]]["response"]),
                               record["response_sha256"])
        if self.state["active"] is not None:
            self.check_emissions(self.state["active"])
        remaining = sorted(set(self.cases) - seen)
        result = {"status": "complete" if not remaining and self.state["active"] is None else "in_progress",
                  "run_id": self.index["run_id"], "evaluator": self.index["evaluator"],
                  "completed": len(seen), "remaining": remaining,
                  "limit": "Emitted bytes and supplied IDs require independent host and semantic review."}
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["init", "begin", "sources", "save", "verify"])
    parser.add_argument("run", type=Path)
    parser.add_argument("values", nargs="*")
    parser.add_argument("--evaluator")
    args = parser.parse_args()
    try:
        if args.action == "init":
            result = initialize(args.run, args.evaluator)
        else:
            session = Capture(args.run)
            if args.action == "begin":
                require(len(args.values) == 1, "begin needs one case key")
                session.begin(args.values[0])
                return 0
            if args.action == "sources":
                require(args.values, "sources needs paths")
                session.sources(args.values)
                return 0
            if args.action == "save":
                result = session.save(json.load(sys.stdin))
            else:
                result = session.verify()
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1 if result.get("status") == "in_progress" else 0
    except (ValueError, KeyError, TypeError, OSError) as error:
        print(json.dumps({"status": "INVALID", "error": str(error)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
