#!/usr/bin/env python3
"""validate-repo.py — structural validation of this repository.

Usage:  python3 scripts/validate-repo.py   (run from anywhere; repo root is
        resolved from this script's location)

Checks (all mechanical, all must pass):
  1. Every skills/<name>/SKILL.md: frontmatter `name` equals the folder name;
     `description` is present and <= 1024 characters; `license` present;
     `metadata.version` equals the marketplace version; body < 500 lines;
     at least 8 gate test-case rows (TC-).
  2. .claude-plugin/marketplace.json parses and its version equals the
     latest CHANGELOG.md entry version.
  3. workflow/gate-checklists.json parses and has an entry for every skill.
  4. No Vietnamese normative prose in canonical OS files or imported skill
     packages. Verbatim task intake records, one quoted UI label, and three
     pinned vi-VN audition data examples are scoped exceptions.

Exit codes: 0 = valid · 1 = violations · 2 = usage error.
Pure standard library; run by CI (.github/workflows/ci.yml) on every push.
"""
import json
import hashlib
import importlib.util
import os
import re
import sys
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VN = re.compile(r"[\u0102\u0103\u0110\u0111\u01a0\u01a1\u01af\u01b0\u1ea0-\u1ef9]")

# These exact source files contain vi-VN audition example data. Changes to
# their contents invalidate this exemption; other skill files stay English-only.
LOCALE_DATA_HASHES = {
    "skills-it/skills/voice-casting-direction/SKILL.md":
        "84f2f80778258067621b70fcd3978bc26a4fab9d4de12e80a75bd15e0b855072",
    "skills-it/skills/voice-casting-direction/references/VOICE-AUDITION.md":
        "1b1b7030bdee218443ba76e14e129d53d59c96c75ec21837c9fb460f2b3e810d",
    "skills-it/skills/voice-casting-direction/scripts/voice_cast.py":
        "53f89865f3332c3238bdac3179ff2d53563a72fd6fdbd1481fa7a1e81fe6d912",
}


def reviewed_locale_data(relative_path: str, contents: bytes) -> bool:
    return hashlib.sha256(contents).hexdigest() == LOCALE_DATA_HASHES.get(relative_path)


def is_verbatim_task_idea_record(relative_path: str) -> bool:
    parts = Path(relative_path).parts
    return len(parts) == 3 and parts[0] == "tasks" and parts[2] == "00-idea.md"


def frontmatter(text):
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    fm = {}
    for ln in text[3:end].splitlines():
        m = re.match(r"^([A-Za-z_-]+):\s*(.*)$", ln)
        if m:
            fm[m.group(1)] = m.group(2).strip().strip('"')
    return fm


def main():
    problems, oks = [], []
    boundary_spec = importlib.util.spec_from_file_location(
        "repository_boundaries", Path(__file__).with_name("validate-skill-registry.py"),
    )
    boundaries = importlib.util.module_from_spec(boundary_spec)
    boundary_spec.loader.exec_module(boundaries)
    try:
        registry = json.loads((Path(ROOT) / "skills-index/SKILL-REGISTRY.json").read_text(encoding="utf-8"))
        registered = [row["path"] for row in registry["skills"] + registry.get("retired", [])]
        external_roots = boundaries.external_workspace_roots(Path(ROOT), registered)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"ERROR: invalid repository boundaries: {exc}")
        return 1

    mp_path = os.path.join(ROOT, ".claude-plugin", "marketplace.json")
    try:
        mp_version = json.load(open(mp_path, encoding="utf-8"))["metadata"]["version"]
    except Exception as e:
        print(f"ERROR: cannot read marketplace version: {e}")
        return 2

    changelog = open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8").read()
    m = re.search(r"^## \[(\d+\.\d+\.\d+)\]", changelog, re.M)
    if not m:
        problems.append("CHANGELOG.md: no '## [x.y.z]' release heading found.")
    elif m.group(1) != mp_version:
        problems.append(f"Version drift: CHANGELOG latest is {m.group(1)}, marketplace is {mp_version}.")

    skills_dir = os.path.join(ROOT, "skills")
    skill_names = sorted(d for d in os.listdir(skills_dir) if os.path.isdir(os.path.join(skills_dir, d)))
    for name in skill_names:
        p = os.path.join(skills_dir, name, "SKILL.md")
        t = open(p, encoding="utf-8").read()
        fm = frontmatter(t)
        if fm.get("name") != name:
            problems.append(f"{name}: frontmatter name '{fm.get('name')}' != folder name.")
        desc = fm.get("description", "")
        if not desc:
            problems.append(f"{name}: description missing.")
        elif len(desc) > 1024:
            problems.append(f"{name}: description is {len(desc)} chars (> 1024).")
        if "license" not in fm:
            problems.append(f"{name}: license missing from frontmatter.")
        if f'version: "{mp_version}"' not in t:
            problems.append(f"{name}: metadata version != marketplace version {mp_version}.")
        lines = t.count("\n") + 1
        if lines >= 500:
            problems.append(f"{name}: body is {lines} lines (>= 500).")
        tcs = len(re.findall(r"\| TC-\d", t))
        if tcs < 8:
            problems.append(f"{name}: only {tcs} gate test-case rows (< 8).")
    if not problems:
        oks.append(f"{len(skill_names)} skills valid at version {mp_version}.")

    cl_path = os.path.join(ROOT, "workflow", "gate-checklists.json")
    try:
        gates = json.load(open(cl_path, encoding="utf-8")).get("gates", {})
        for name in skill_names:
            if name not in gates:
                problems.append(f"gate-checklists.json: no entry for skill '{name}'.")
            elif not gates[name].get("required"):
                problems.append(f"gate-checklists.json: '{name}' has no required items.")
        if not problems:
            oks.append("gate-checklists.json covers every skill.")
    except Exception as e:
        problems.append(f"gate-checklists.json does not parse: {e}")

    for r, directories, files in os.walk(ROOT):
        directories[:] = [name for name in directories
                          if not boundaries.in_external_workspace(
                              (Path(r) / name).relative_to(ROOT), external_roots)]
        if ".git" in r or "dist" in r.split(os.sep):
            directories.clear()
            continue
        for f in files:
            if f.endswith((".md", ".json", ".py")):
                p = os.path.join(r, f)
                rel = os.path.relpath(p, ROOT)
                original_request_records = {
                    os.path.join("tasks", "2026-03-16-skills-it-integration", "00-idea.md"),
                    os.path.join("tasks", "2026-03-16-skills-it-integration", "00-spec-and-routing.md"),
                }
                # Preserve source-language content in verbatim task intake records.
                if rel in original_request_records or rel == os.path.join("chat", "CHATGPT-SETUP.md"):
                    continue
                if is_verbatim_task_idea_record(rel):
                    continue
                parts = Path(rel).parts
                if parts[0] in ("skills-it", "workspace-import"):
                    # Imported project records retain their source language; skills do not.
                    imported_skill = len(parts) >= 2 and parts[1] == "skills"
                    if not imported_skill:
                        continue
                contents = Path(p).read_bytes()
                if reviewed_locale_data(rel, contents):
                    continue
                if VN.search(contents.decode("utf-8", errors="ignore")):
                    problems.append(f"Vietnamese text found in {rel} (repo is English-only).")
    if not problems:
        oks.append("English policy satisfied for canonical OS and all imported skill packages.")

    for o in oks:
        print(f"  OK   {o}")
    for p in problems:
        print(f"  FAIL {p}")
    if problems:
        print(f"VALIDATE-REPO: FAIL — {len(problems)} violation(s).")
        return 1
    print("VALIDATE-REPO: PASS — structure, versions, checklists and language all consistent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
