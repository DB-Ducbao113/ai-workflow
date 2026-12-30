#!/usr/bin/env python3
"""Prepare blinded skill prompts and check manually reviewed behavioral evidence.

No model/provider is called. A PASS records supplied independent review, not
identity authentication, product runtime verification or visual acceptance.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from uuid import uuid4


SCHEMA = 1
ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "skills-index/SKILL-REGISTRY.json"
SUPPLEMENT = ROOT / "evals/registered.json"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def safe_path(root, relative):
    require(isinstance(relative, str) and relative, "Missing relative artifact path")
    rel = Path(relative)
    require(not rel.is_absolute() and ".." not in rel.parts, "Artifact escapes run directory")
    path = root / rel
    require(not any(p.is_symlink() for p in (path, *path.parents)), "Symlink artifact forbidden")
    require(path.resolve().is_relative_to(root.resolve()), "Artifact escapes run directory")
    return path


def digest(path):
    require(path.is_file() and not path.is_symlink(), f"Missing regular file: {path}")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    require(not any(p.is_symlink() for p in (path, *path.parents)), "Symlink input forbidden")
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, data):
    with path.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def registered_skills():
    entries = load(REGISTRY)["skills"]
    paths = []
    for entry in entries:
        relative = Path(entry["path"])
        require(not relative.is_absolute() and ".." not in relative.parts
                and relative.name == "SKILL.md" and relative.parent.name == entry["id"],
                "Invalid registered skill path")
        paths.append(ROOT / relative.parent)
    require(paths and len(set(paths)) == len(paths), "Empty or duplicate skill registry")
    return paths


def source_snapshot(skill, fixture_paths, embedded=True):
    paths = {"SKILL.md", *fixture_paths}
    if embedded:
        paths.add("evals/evals.json")
    for folder in ("references", "scripts"):
        base = skill / folder
        if base.exists():
            require(not base.is_symlink(), "Symlink source directory forbidden")
            for path in base.rglob("*"):
                if "__pycache__" in path.parts or path.suffix == ".pyc":
                    continue
                require(not path.is_symlink(), "Symlink source forbidden")
                if path.is_file():
                    paths.add(path.relative_to(skill).as_posix())
    return {p: digest(safe_path(skill, p)) for p in sorted(paths)}


def collect(skill):
    skill = Path(skill).absolute()
    require(not any(p.is_symlink() for p in (skill, *skill.parents)), "Symlink skill forbidden")
    local = skill / "evals/evals.json"
    embedded = local.exists() or local.is_symlink()
    if embedded:
        data = load(local)
    else:
        require(skill in registered_skills(), f"No local evaluations for {skill}")
        cases = load(SUPPLEMENT).get(skill.name)
        require(cases, f"Missing evaluations for registered skill: {skill.name}")
        data = {"skill_name": skill.name, "evals": cases}
    name = data.get("skill_name")
    require(isinstance(name, str) and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name), "Invalid skill name")
    require(name == skill.name, "Skill directory and evaluation identity differ")
    cases = data.get("evals")
    require(isinstance(cases, list) and cases, "No evaluation cases")
    seen = set()
    fixtures = set()
    for case in cases:
        require(isinstance(case, dict), "Invalid evaluation case")
        key = str(case.get("id", ""))
        require(re.fullmatch(r"[A-Za-z0-9_-]+", key) and key not in seen, "Invalid or duplicate case ID")
        seen.add(key)
        require(isinstance(case.get("prompt"), str) and case["prompt"].strip(), "Missing prompt")
        expectations = case.get("expectations")
        require(isinstance(expectations, list) and expectations and all(isinstance(x, str) and x.strip() for x in expectations), "Missing expectations")
        files = case.get("files", [])
        require(isinstance(files, list), "Invalid fixture list")
        for file in files:
            digest(safe_path(skill, file))
            fixtures.add(file)
    snapshot = source_snapshot(skill, fixtures, embedded)
    if not embedded:
        snapshot["@registered"] = hashlib.sha256(
            json.dumps(cases, sort_keys=True).encode("utf-8")).hexdigest()
    return skill, name, cases, snapshot


def prepare(skills, output, selected, *, registered=False):
    if registered:
        skills = registered_skills()
    records = [collect(skill) for skill in skills]
    if registered:
        for _, name, cases, _ in records:
            prompts = {" ".join(c["prompt"].split()).casefold() for c in cases}
            require(len(prompts) >= 2, f"Need two distinct prompts for {name}")
    names = [r[1] for r in records]
    require(len(names) == len(set(names)), "Duplicate skill selection")
    available = {f"{name}/{case['id']}" for _, name, cases, _ in records for case in cases}
    require(not set(selected) - available, "Unknown selected case")
    output = Path(output).absolute()
    # Reject a symlinked final output (pre-created swap target) but allow benign
    # parent symlinks such as macOS /tmp -> /private/tmp and /var -> /private/var.
    require(not output.is_symlink(), "Symlink output forbidden")
    resolved = output.resolve(strict=False)
    benign = {"/tmp", "/private/tmp", "/var", "/private/var", "/var/folders", "/private/var/folders"}
    current = output
    while current != current.parent:
        if current.is_symlink() and os.path.normpath(str(current)) not in benign:
            raise ValueError("Symlink output forbidden")
        current = current.parent
    require(not resolved.is_symlink(), "Symlink output forbidden")
    output = resolved
    plan = {"schema_version": SCHEMA, "run_id": uuid4().hex, "sources": [], "cases": []}
    if registered:
        plan["registry_selection"] = sorted(set(selected))
    inputs = []
    for skill, name, cases, snapshot in records:
        plan["sources"].append({"skill": name, "path": str(skill), "sha256": snapshot})
        for case in cases:
            key = f"{name}/{case['id']}"
            if selected and key not in selected:
                continue
            stem = f"{name}--{case['id']}"
            data = {"key": key, "skill_dir": str(skill), "entrypoint": "SKILL.md", "prompt": case["prompt"], "files": case.get("files", []), "instructions": "Read the skill and relevant references, then answer the request using only allowed resources. Preserve the raw response; do not read the eval rubric or plan. State actual execution limits."}
            case_plan = {"key": key, "input": f"inputs/{stem}.json", "response": f"responses/{stem}.md", "expectations": case["expectations"], "input_sha256": hashlib.sha256((json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()).hexdigest()}
            plan["cases"].append(case_plan)
            inputs.append((case_plan["input"], data))
    require(plan["cases"], "No selected evaluation cases")
    output.mkdir(parents=True, exist_ok=False)
    (output / "inputs").mkdir()
    (output / "responses").mkdir()
    save(output / "plan.json", plan)
    for path, data in inputs:
        save(output / path, data)
    return plan


def validate_plan(run, plan):
    require(isinstance(plan, dict) and plan.get("schema_version") == SCHEMA, "Invalid plan schema")
    require(re.fullmatch(r"[a-f0-9]{32}", plan.get("run_id", "")), "Invalid run ID")
    require(isinstance(plan.get("sources"), list) and plan["sources"], "Missing sources")
    current = {}
    stale = []
    for source in plan["sources"]:
        skill, name, cases, snapshot = collect(Path(source["path"]))
        require(name == source["skill"] and name not in current, "Source identity mismatch")
        if snapshot != source["sha256"]:
            stale.append(name)
        current[name] = {f"{name}/{c['id']}": c for c in cases}
    require(isinstance(plan.get("cases"), list) and plan["cases"], "Empty plan")
    seen = set()
    for case in plan["cases"]:
        key = case["key"]
        require(isinstance(key, str) and key not in seen, "Duplicate plan case")
        seen.add(key)
        name = key.split("/")[0]
        require(name in current and key in current[name], "Unknown plan case")
        original = current[name][key]
        if case["expectations"] != original["expectations"]:
            stale.append(key)
        require(isinstance(case["expectations"], list) and case["expectations"], "Empty rubric")
        stem = key.replace("/", "--")
        require(case["input"] == f"inputs/{stem}.json" and case["response"] == f"responses/{stem}.md", "Unexpected artifact path")
        input_path = safe_path(run, case["input"])
        require(digest(input_path) == case["input_sha256"], "Evaluation input changed")
        data = load(input_path)
        require(data["key"] == key and data["prompt"] == original["prompt"] and data["files"] == original.get("files", []) and data["skill_dir"] == str(Path(next(s["path"] for s in plan["sources"] if s["skill"] == name)).absolute()), "Input/source mismatch")
    if "registry_selection" in plan:
        selected = plan["registry_selection"]
        require(isinstance(selected, list) and all(isinstance(k, str) for k in selected),
                "Malformed registry selection")
        paths = {str(p) for p in registered_skills()}
        require(paths == {s["path"] for s in plan["sources"]}, "Registry sources changed")
        expected = set(selected) or {key for group in current.values() for key in group}
        require(seen == expected, "Incomplete registered case coverage")
    return stale


def report(run_dir, review_path):
    run = Path(run_dir).absolute()
    try:
        plan = load(run / "plan.json")
        stale = validate_plan(run, plan)
        if stale:
            return {"status": "STALE", "details": stale}
        if not Path(review_path).exists():
            return {"status": "NOT_RUN", "details": ["No independent review receipt"]}
        reviews = load(Path(review_path))
        require(reviews.get("schema_version") == SCHEMA and reviews.get("run_id") == plan["run_id"], "Review belongs to another run")
        for field in ("evaluator", "reviewer"):
            require(isinstance(reviews.get(field), str) and reviews[field].strip(), f"Missing {field}")
        require(reviews["evaluator"].strip().casefold() != reviews["reviewer"].strip().casefold(), "Evaluator cannot review own response")
        rows = reviews.get("cases")
        require(isinstance(rows, list) and len(rows) == len(plan["cases"]), "Missing/extra case review")
        by_key = {row["key"]: row for row in rows}
        require(len(by_key) == len(rows) and set(by_key) == {c["key"] for c in plan["cases"]}, "Duplicate or unknown review cases")
        results = []
        for case in plan["cases"]:
            row = by_key[case["key"]]
            require(isinstance(row.get("execution_id"), str) and row["execution_id"].strip(), "Missing execution provenance")
            path = safe_path(run, case["response"])
            require(digest(path) == row.get("response_sha256"), "Response missing or changed")
            response = path.read_text(encoding="utf-8")
            require(len(response.strip()) >= 20, "Empty/trivial response")
            checks = row.get("checks")
            require(isinstance(checks, list) and len(checks) == len(case["expectations"]), "Incomplete criterion review")
            require(all(type(c.get("index")) is int for c in checks), "Invalid criterion index")
            require(sorted(c["index"] for c in checks) == list(range(len(checks))), "Duplicate/missing criterion index")
            for check in checks:
                require(check.get("status") in {"PASS", "FAIL", "NOT_RUN"}, "Unknown criterion result")
                evidence = check.get("evidence")
                require(isinstance(evidence, str) and len(evidence.strip()) >= 8, "Missing criterion evidence")
                if check["status"] == "PASS":
                    require(evidence in response, "PASS evidence must quote actual response")
            status = "FAIL" if any(c["status"] == "FAIL" for c in checks) else "NOT_RUN" if any(c["status"] == "NOT_RUN" for c in checks) else "PASS"
            results.append({"key": case["key"], "status": status, "criteria": len(checks)})
        status = "FAIL" if any(c["status"] == "FAIL" for c in results) else "NOT_RUN" if any(c["status"] == "NOT_RUN" for c in results) else "PASS"
        summary = {}
        for case in results:
            name = case["key"].split("/", 1)[0]
            counts = summary.setdefault(name, {"PASS": 0, "FAIL": 0, "NOT_RUN": 0})
            counts[case["status"]] += 1
        return {"status": status, "run_id": plan["run_id"], "skills": summary, "cases": results, "limits": "Supplied review evidence checked; identity/execution authenticity and semantic judgment require independent observation. Not product runtime or user acceptance."}
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        return {"status": "INVALID", "details": [str(error)]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    prep = sub.add_parser("prepare")
    selection = prep.add_mutually_exclusive_group(required=True)
    selection.add_argument("--skill", type=Path, action="append")
    selection.add_argument("--registered", action="store_true",
                           help="Prepare every skill in this checkout's registry")
    prep.add_argument("--case", action="append", default=[])
    prep.add_argument("--output", type=Path, required=True)
    check = sub.add_parser("report")
    check.add_argument("run", type=Path)
    check.add_argument("--reviews", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.action == "prepare":
            plan = prepare(args.skill, args.output, args.case, registered=args.registered)
            print(json.dumps({"status": "PREPARED_NOT_RUN", "run_id": plan["run_id"], "cases": len(plan["cases"])}, indent=2))
            return 0
        result = report(args.run, args.reviews)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["status"] == "PASS" else 1
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"EVAL ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
