#!/usr/bin/env python3
"""Fail closed on ambiguous skill discovery, ownership or dependency routing."""
from collections import Counter
import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
CORE = {
    "orchestrator-intake": "0", "business-analyst": "1",
    "solution-architect": "2", "ui-ux-design": "3",
    "security-engineer": "4", "developer": "5", "code-review": "5b",
    "integration-engineer": "6", "qa-tester": "7", "release-devops": "8",
}
GATE_ORDER = {gate: i for i, gate in enumerate(CORE.values())}
TOOL_GATES = {
    "speckit-constitution": "0", "speckit-specify": "0",
    "speckit-clarify": "0", "speckit-checklist": "0",
    "speckit-plan": "2", "speckit-tasks": "2", "speckit-analyze": "4",
    "speckit-implement": "5", "speckit-converge": "7",
}
TOOL_OWNERS = {
    "speckit-plan": "solution-architect", "speckit-tasks": "solution-architect",
    "speckit-implement": "developer", "speckit-converge": "qa-tester",
}
RETIRED_ALIASES = {
    "business-analyst": "business-analyst",
    "solution-architect": "solution-architect",
    "integration-engineer": "integration-engineer",
    "code-reviewer": "code-review", "dev-orchestrator": "orchestrator-intake",
    "qa-engineer": "qa-tester", "security-reviewer": "security-engineer",
    "ui-ux-designer": "ui-ux-design", "docs-release-engineer": "release-devops",
}
REQUIRED_EDGES = {
    "scientific-method-reviewer": {"scientific-literature-researcher"},
    "scientific-algorithm-engineer": {"scientific-method-reviewer"},
    "scientific-model-validator": {"scientific-algorithm-engineer"},
    "speckit-specify": {"speckit-constitution"},
    "speckit-clarify": {"speckit-specify"},
    "speckit-checklist": {"speckit-specify"},
    "speckit-plan": {"speckit-clarify"},
    "speckit-tasks": {"speckit-plan"},
    "speckit-analyze": {"speckit-tasks"},
    "speckit-implement": {"speckit-analyze"},
    "speckit-converge": {"speckit-implement"},
}
EXCLUDED = {".git", "__pycache__", "node_modules", ".venv", "dist", ".worktrees"}


def metadata(path):
    raw = path.read_text(encoding="utf-8-sig")
    if not raw.startswith("---\n") or "\n---" not in raw[4:]:
        raise ValueError("missing frontmatter")
    fm = raw[4:].split("\n---", 1)[0]
    fields = {}
    for key in ("name", "description"):
        matches = re.findall(r"^" + key + r":\s*(.+)$", fm, re.M)
        if len(matches) != 1 or not matches[0].strip().strip('"\''):
            raise ValueError("missing or ambiguous " + key)
        fields[key] = matches[0].strip().strip('"\'')
    return fields


def discover(root):
    return {
        p.relative_to(root).as_posix()
        for p in root.rglob("SKILL.md")
        if not EXCLUDED.intersection(p.relative_to(root).parts)
        and p.is_file()
    }


def validate(root, registry, marketplace):
    errors = []
    entries = registry.get("skills", [])
    retired = registry.get("retired", [])
    if type(registry.get("schema_version")) is not int or registry.get("schema_version") != 1:
        errors.append("unknown registry schema")
    if registry.get("orchestrator") != "orchestrator-intake":
        errors.append("exactly one canonical Orchestrator is required")
    for field, expected in (
        ("workflow", "workflow/MASTER-WORKFLOW.md"),
        ("policy", "workflow/UNIFIED-SKILLS.md"),
    ):
        if registry.get(field) != expected or not (root / expected).is_file():
            errors.append(f"invalid canonical {field}")
    if not isinstance(entries, list) or not all(isinstance(x, dict) for x in entries):
        return errors + ["invalid skill entries"]
    if not isinstance(retired, list) or not all(isinstance(x, dict) for x in retired):
        return errors + ["invalid retired entries"]
    required = {"id", "path", "kind", "owner", "gate", "requires", "trigger"}
    if any(not required <= set(x) or
           not all(isinstance(x[k], str) and x[k] for k in required - {"requires"}) or
           not isinstance(x["requires"], list) or
           not all(isinstance(y, str) for y in x["requires"])
           for x in entries):
        return errors + ["malformed skill entry"]
    ids = Counter(x["id"] for x in entries)
    paths = Counter(x["path"] for x in entries)
    errors.extend(f"duplicate skill ID: {x}" for x, n in ids.items() if n != 1)
    errors.extend(f"duplicate skill path: {x}" for x, n in paths.items() if n != 1)
    actual = discover(root)
    errors.extend(f"unregistered skill: {p}" for p in sorted(actual - paths.keys()))
    errors.extend(f"missing skill path: {p}" for p in sorted(paths.keys() - actual))
    by_id = {x["id"]: x for x in entries}
    for name, dependencies in REQUIRED_EDGES.items():
        if name not in by_id:
            # Domain packs are installed on demand. The scientific group is
            # optional, but the nine built-in Spec Kit commands remain core.
            if name.startswith("speckit-"):
                errors.append(f"missing mandatory capability: {name}")
        elif not dependencies.issubset(by_id[name]["requires"]):
            errors.append(f"missing mandatory dependency: {name}")
    if {x["id"] for x in entries if x["kind"] == "core"} != set(CORE):
        errors.append("canonical core roles differ from the gate chain")

    for x in entries:
        name, path, kind, owner, gate = (x[k] for k in ("id", "path", "kind", "owner", "gate"))
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
            errors.append(f"invalid skill ID: {name}")
        if path in actual:
            p = root / path
            try:
                p.resolve().relative_to(root.resolve())
                fm = metadata(p)
                if fm["name"] != name or p.parent.name != name:
                    errors.append(f"skill identity mismatch: {path}")
                if fm["description"] != x["trigger"]:
                    errors.append(f"stale trigger metadata: {name}")
                if kind in {"specialist", "tool"}:
                    header = f"this is a {kind} owned by `{owner}` (Gate {gate})"
                    if header not in p.read_text(encoding="utf-8-sig"):
                        errors.append(f"skill authority header differs from registry: {name}")
            except (ValueError, OSError) as exc:
                errors.append(f"invalid skill metadata: {path}: {exc}")
        if kind not in {"core", "specialist", "tool"}:
            errors.append(f"unknown skill kind: {name}")
        if owner not in CORE or gate not in GATE_ORDER:
            errors.append(f"invalid gate or owner: {name}")
        elif kind == "core":
            if name != owner or CORE[owner] != gate or path != f"skills/{name}/SKILL.md":
                errors.append(f"invalid canonical core assignment: {name}")
            if x["requires"]:
                errors.append(f"core dependencies must be routed, not hardcoded: {name}")
        elif kind == "specialist":
            if CORE[owner] != gate:
                errors.append(f"specialist gate differs from owner: {name}")
        elif kind == "tool":
            if owner != TOOL_OWNERS.get(name, "orchestrator-intake") or TOOL_GATES.get(name) != gate:
                errors.append(f"tool has invalid authority: {name}")
        if name in TOOL_GATES and kind != "tool":
            errors.append(f"Spec Kit command must remain a tool: {name}")
        if len(set(x["requires"])) != len(x["requires"]):
            errors.append(f"duplicate prerequisites: {name}")
        for dep in x["requires"]:
            if dep not in by_id:
                errors.append(f"unknown dependency: {name} -> {dep}")
            elif dep == name:
                errors.append(f"self dependency: {name}")
            elif gate in GATE_ORDER and by_id[dep]["gate"] in GATE_ORDER and (
                GATE_ORDER[by_id[dep]["gate"]] > GATE_ORDER[gate]
            ):
                errors.append(f"dependency belongs to later gate: {name} -> {dep}")

    visiting, done = set(), set()
    def visit(name):
        if name in visiting:
            errors.append(f"dependency cycle: {name}")
            return
        if name in done or name not in by_id:
            return
        visiting.add(name)
        for dep in by_id[name]["requires"]:
            visit(dep)
        visiting.remove(name)
        done.add(name)
    for name in by_id:
        visit(name)

    aliases, retired_paths = {}, set()
    for entry in retired:
        path, former, owner = (entry.get(k) for k in ("path", "former_id", "owner"))
        if not all(isinstance(v, str) and v for v in (path, former, owner)):
            errors.append("malformed retired role")
            continue
        p = root / path
        try:
            p.resolve().relative_to(root.resolve())
            if p.name != "ROLE-REFERENCE.md" or not p.is_file() or p.with_name("SKILL.md").exists():
                raise ValueError("retired role missing or still active")
            if metadata(p)["name"] != former:
                raise ValueError("former role identity mismatch")
        except (ValueError, OSError) as exc:
            errors.append(f"invalid retired role: {path}: {exc}")
        if path in retired_paths:
            errors.append(f"duplicate retired path: {path}")
        retired_paths.add(path)
        if owner != RETIRED_ALIASES.get(former) or (former in by_id and former != owner):
            errors.append(f"invalid retired owner: {former}")
        if former in aliases and aliases[former] != owner:
            errors.append(f"ambiguous retired alias: {former}")
        aliases[former] = owner
    observed_retired = {
        p.relative_to(root).as_posix()
        for p in root.rglob("ROLE-REFERENCE.md")
        if not EXCLUDED.intersection(p.relative_to(root).parts)
    }
    if retired_paths != observed_retired:
        errors.append("retired role inventory differs from registry")

    if marketplace.get("name") != "ai-workflow":
        errors.append("marketplace identity must be ai-workflow")
    plugins = marketplace.get("plugins", [])
    if len(plugins) != 1 or plugins[0].get("name") != "ai-workflow":
        errors.append("marketplace must expose one unified plugin")
    else:
        registered = plugins[0].get("skills", [])
        expected = {"./" + p.removesuffix("/SKILL.md") for p in paths}
        if len(registered) != len(set(registered)) or set(registered) != expected:
            errors.append("marketplace registration differs from active registry")
    return errors


def resolve(registry, requested):
    """Resolve selected IDs/legacy aliases and their declared prerequisites.

    This is a structural route proposal, not authorization, a free-text
    classifier, an applicability decision, or a gate verdict.
    """
    by_id = {x["id"]: x for x in registry["skills"]}
    aliases = {x["former_id"]: x["owner"] for x in registry["retired"]}
    selected, sequence = set(), []

    def add(name):
        name = aliases.get(name, name)
        if name not in by_id:
            raise ValueError(f"unknown skill ID: {name}")
        if name in selected:
            return
        item = by_id[name]
        if item["owner"] != name:
            add(item["owner"])
        for dep in item["requires"]:
            add(dep)
        selected.add(name)
        sequence.append(item)

    add(registry["orchestrator"])
    for name in requested:
        add(name)
    return sorted(sequence, key=lambda item: GATE_ORDER[item["gate"]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resolve", nargs="+", metavar="SKILL_ID",
                        help="resolve selected IDs/aliases and prerequisite candidates")
    args = parser.parse_args()
    try:
        registry = json.loads((ROOT / "skills-index/SKILL-REGISTRY.json").read_text())
        marketplace = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        errors = validate(ROOT, registry, marketplace)
        if not errors and args.resolve:
            for item in resolve(registry, args.resolve):
                print(f"{item['gate']:>2} {item['id']} [{item['owner']}] {item['path']}")
            print("ROUTE CANDIDATES ONLY: apply routing, scope, evidence and gate checks.")
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        print(f"REGISTRY: FAIL — {exc}")
        return 1
    for err in errors:
        print("FAIL", err)
    counts = Counter(x["kind"] for x in registry["skills"])
    print("REGISTRY:", "FAIL" if errors else "PASS", dict(counts),
          f"retired={len(registry['retired'])}", f"errors={len(errors)}")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
