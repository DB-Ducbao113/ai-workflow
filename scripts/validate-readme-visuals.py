#!/usr/bin/env python3
"""Fail closed on README table inconsistencies and unreviewed arrow artwork."""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
HEADERS = {
    "main": [
        (["**Capability**", "**What it delivers**"], [":---", ":---"]),
        (["**Pack**", "**Focus**", "**Skills**", "**Install**"], [":---", ":---", "---:", ":---"]),
        (["**Gate**", "**Core role**", "**Primary responsibility**"], [":---", ":---", ":---"]),
        (["**Work type**", "**Evidence required before PASS**"], [":---", ":---"]),
    ],
    "pack": [
        (["**Capability**", "**Contribution**"], [":---", ":---"]),
        (["**Use case**", "**Recommended skill**"], [":---", ":---"]),
        (["**Specialist**", "**Focus**", "**Primary gate**"], [":---", ":---", ":---"]),
    ],
}
IMAGE_ARROWS = {
    "main": 5, "3d": 0, "ai-research": 0, "backend-data": 1,
    "cloud": 4, "design-media": 3, "dev": 4, "hackathon": 3,
    "mobile": 0, "security": 0, "web": 0,
}


def row_cells(line: str) -> list[str]:
    if not line.startswith("| ") or not line.endswith(" |"):
        raise ValueError(f"noncanonical Markdown row: {line!r}")
    return [c.strip() for c in line[1:-1].split("|")]


def tables(text: str) -> list[tuple[list[str], list[str], list[list[str]]]]:
    lines = text.splitlines()
    found = []
    i = 0
    fenced = False
    fence = chr(96) * 3
    while i < len(lines):
        if lines[i].startswith(fence):
            fenced = not fenced
            i += 1
            continue
        if fenced or not lines[i].startswith("| ") or i + 1 >= len(lines):
            i += 1
            continue
        # The first column is left-aligned on every table.
        if not re.match(r"^\| :--- \|", lines[i + 1]):
            i += 1
            continue
        header = row_cells(lines[i])
        alignment = row_cells(lines[i + 1])
        i += 2
        body = []
        if i >= len(lines) or not lines[i].startswith("| "):
            raise ValueError("empty/broken GFM table after the header separator")
        while i < len(lines) and lines[i].startswith("| "):
            body.append(row_cells(lines[i]))
            i += 1
        if len(alignment) != len(header) or any(len(x) != len(header) for x in body):
            raise ValueError("table column count disagrees with header/alignment")
        if any(not value for data in body for value in data):
            raise ValueError("table has blank cells")
        if any(not (r[0].startswith("**") and r[0].endswith("**")) for r in body):
            raise ValueError("table primary column must be bold")
        found.append((header, alignment, body))
    if fenced:
        raise ValueError("unclosed fenced code block")
    return found


def validate_markdown(text: str, name: str, manifest: dict | None = None) -> int:
    if "Agent Company OS" in text or "AGENT COMPANY OS" in text:
        raise ValueError(f"{name}: old product brand remains in README")
    if name == "main":
        path = 'src="assets/readme/architecture/main.png"'
    else:
        path = ('src="https://raw.githubusercontent.com/DB-Ducbao113/'
                f'ai-workflow/main/assets/readme/architecture/{name}.png"')
    if path not in text or '<summary><strong>Technical flow / Mermaid source</strong></summary>' not in text:
        raise ValueError(f"{name}: missing technology architecture preview or accessible Mermaid source")
    found = tables(text)
    schema = HEADERS["main" if name == "main" else "pack"]
    if len(found) != len(schema):
        raise ValueError(f"{name}: expected {len(schema)} tables, found {len(found)}")
    for i, ((headers, alignment, rows), (expected_h, expected_a)) in enumerate(zip(found, schema)):
        if headers != expected_h or alignment != expected_a:
            raise ValueError(f"{name}: table {i + 1} is not standardized")
        if i == 0 and len(rows) != 3:
            raise ValueError(f"{name}: capability table must have three real rows")
        if name == "main" and i == 1:
            if len(rows) != 10 or not all(re.fullmatch(r"\*\*[0-9]+\*\*", x[2]) for x in rows):
                raise ValueError("main pack index must have ten rows and bold numeric counts")
        if name == "main" and i == 2 and len(rows) != 10:
            raise ValueError("main canonical roles count mismatch")
        if name != "main" and i == 2:
            indexed = {s["id"]: s for s in manifest["skills"]}
            if len(indexed) != len(rows):
                raise ValueError(f"{name}: missing or excess specialist rows")
            seen = set()
            for r in rows:
                link = re.fullmatch(r"\*\*\[([a-z0-9-]+)\]\(skills-it/skills/([a-z0-9-]+)/SKILL\.md\)\*\*", r[0])
                if (not link or link.group(1) != link.group(2) or
                        link.group(1) not in indexed or link.group(1) in seen):
                    raise ValueError(f"{name}: incorrect skill link/gate: {r}")
                sid = link.group(1)
                expected_gate = f"**G{indexed[sid]['gate']}**"
                if not re.fullmatch(re.escape(expected_gate) + r" · [A-Za-z ]+", r[2]):
                    raise ValueError(f"{name}: incorrect skill link/gate: {r}")
                seen.add(sid)
            if seen != set(indexed):
                raise ValueError(f"{name}: missing specialist links")
    # GitHub renders Mermaid edges. Node declarations and edges stay separate.
    fence = chr(96) * 3
    fenced = re.findall(re.escape(fence) + r"mermaid\n(.*?)\n" + re.escape(fence), text, re.S)
    if len(fenced) != 1:
        raise ValueError(f"{name}: expected one directed Mermaid workflow")
    lines = [x.strip() for x in fenced[0].splitlines() if x.strip()]
    if name == "main":
        required = {"Task --> O", "O --> R", "R <--> S", "R --> I",
                    "I --> V", "V -->|No| F", "F --> R",
                    "V -->|Yes| D", "D --> C"}
        if lines[0] != "flowchart TD" or len(lines) != 19 or \
                {x for x in lines if "-->" in x} != required:
            raise ValueError("main flow lost its directional gate and loop semantics")
    else:
        required = {"A --> B", "B --> C", "C --> D"}
        nodes = [x for x in lines if re.match(r'^[A-D]\["', x)]
        if lines[0] != "flowchart LR" or len(lines) != 8 or \
                len(nodes) != 4 or set(x[0] for x in nodes) != set("ABCD") or \
                {x for x in lines if "-->" in x} != required:
            raise ValueError(f"{name}: four-step directed arrows do not conform")
    return len(found)


def source_at(commit: str, path: str) -> str:
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("invalid pinned Git SHA")
    p = subprocess.run(["git", "show", f"{commit}:{path}"], cwd=ROOT,
                       capture_output=True, text=True)
    if p.returncode:
        raise ValueError(f"unavailable pack source {commit[:12]}:{path}")
    return p.stdout


def validate_assets() -> int:
    obj = json.loads((ROOT / "assets/readme/visual-audit.json").read_text())
    if obj.get("schema") != "aco-readme-visuals/v1":
        raise ValueError("visual audit schema missing")
    images = obj["assets"]
    if set(images) != set(IMAGE_ARROWS):
        raise ValueError("not all eleven README artworks have review records")
    hashes = set()
    for name, expected in IMAGE_ARROWS.items():
        path = ROOT / "assets/readme" / (name + ".png")
        data = path.read_bytes()
        if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
            raise ValueError(f"{name}: invalid PNG file")
        width, height = struct.unpack(">II", data[16:24])
        if (width, height) != (1600, 540) or data[25] != 2:
            raise ValueError(f"{name}: wrong 1600x540 RGB export specification")
        digest = hashlib.sha256(data).hexdigest()
        if digest in hashes or digest != images[name]["sha256"]:
            raise ValueError(f"{name}: duplicate image or unreviewed binary change")
        hashes.add(digest)
        arrows = images[name]["arrows"]
        if len(arrows) != expected:
            raise ValueError(f"{name}: directed arrow inventory mismatch")
        for e in arrows:
            if set(e) != {"start", "tip", "head", "width"}:
                raise ValueError(f"{name}: incomplete arrow geometry record")
            x0, y0 = e["start"]
            x1, y1 = e["tip"]
            if not (0 < x0 < 1600 and 0 < x1 < 1600 and
                    0 < y0 < 540 and 0 < y1 < 540):
                raise ValueError(f"{name}: arrow geometry outside canvas")
            if e["head"] not in (6, 9, 10) or e["width"] not in (2, 3):
                raise ValueError(f"{name}: arrowhead/stroke style changed")
            if ((x1-x0)**2+(y1-y0)**2)**0.5 < e["head"] + 2:
                raise ValueError(f"{name}: arrow too short for the documented head")
    return len(images)


def validate_architecture_assets() -> int:
    """Validate eleven source-backed architecture schematics without Pillow."""
    audit = json.loads((ROOT / "assets/readme/architecture-audit.json").read_text())
    if audit.get("schema") != "ai-workflow-architecture/v1":
        raise ValueError("architecture audit missing")
    images = audit.get("images", {})
    if set(images) != set(IMAGE_ARROWS):
        raise ValueError("expected eleven architecture diagram images")
    tree = ast.parse((ROOT / "scripts/render-readme-architecture.py").read_text())
    definitions = [node.value for node in tree.body
                   if isinstance(node, ast.Assign) and
                   any(isinstance(t, ast.Name) and t.id == "TEMPLATES" for t in node.targets)]
    if len(definitions) != 1:
        raise ValueError("architecture templates not reproducibly declared")
    templates = ast.literal_eval(definitions[0])
    if set(templates) != set(images):
        raise ValueError("renderer and architecture inventory disagree")
    hashes = set()
    for name, meta in images.items():
        data = (ROOT / "assets/readme/architecture" / (name + ".png")).read_bytes()
        if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
            raise ValueError(f"{name}: invalid architecture PNG")
        width, height = struct.unpack(">II", data[16:24])
        if (width, height) != (1920, 960) or data[25] != 2:
            raise ValueError(f"{name}: wrong architecture image dimensions/color")
        digest = hashlib.sha256(data).hexdigest()
        if digest != meta.get("sha256") or digest in hashes:
            raise ValueError(f"{name}: unreviewed or duplicate architecture artwork")
        hashes.add(digest)
        title, accent, subtitle, stages, controls = templates[name]
        if len(stages) != 4 or len(controls) != 3 or \
                meta.get("stages") != 4 or meta.get("control_layers") != 3:
            raise ValueError(f"{name}: architecture dashboard layout mismatch")
        if not title or not accent or not subtitle or \
                not all(all(isinstance(field, str) and field for field in item)
                        for item in stages + controls):
            raise ValueError(f"{name}: architecture content incomplete")
    return len(images)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pack-source", type=Path,
                   help="pre-publication folder with <pack>/README.md and pack.json")
    args = p.parse_args()
    try:
        catalog = json.loads((ROOT / "packs/CATALOG.json").read_text())
        if len(catalog["packs"]) != 10:
            raise ValueError("expected exactly ten canonical packs")
        n_tables = validate_markdown((ROOT / "README.md").read_text(), "main")
        n_skills = 0
        for item in catalog["packs"]:
            if args.pack_source:
                location = args.pack_source / item["name"]
                content = (location / "README.md").read_text()
                meta = json.loads((location / "pack.json").read_text())
            else:
                content = source_at(item["commit"], "README.md")
                meta = json.loads(source_at(item["commit"], "pack.json"))
            if [s["id"] for s in meta["skills"]] != item["skills"]:
                raise ValueError(f"{item['name']}: catalog/manifest skill mismatch")
            n_tables += validate_markdown(content, item["name"], meta)
            n_skills += len(meta["skills"])
        n_images = validate_assets()
        n_architecture = validate_architecture_assets()
        expected_skills = sum(len(p["skills"]) for p in catalog["packs"])
        if (n_tables, n_skills, n_images, n_architecture) != (34, expected_skills, 11, 11):
            raise ValueError("incomplete tables / skills / images / architecture coverage")
        if f"SPECIALISTS-{expected_skills}-" not in (ROOT / "README.md").read_text():
            raise ValueError("main README specialist count badge differs from catalog")
        print("README VISUALS: PASS — 34 tables, 11 directed diagrams, "
              f"{n_skills} skill links, 11 branded banners and 11 reviewed architecture dashboards")
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as exc:
        print("README VISUALS: FAIL —", exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
