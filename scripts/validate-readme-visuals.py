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
IMAGE_NAMES = (
    "main", "3d", "ai-research", "backend-data", "cloud",
    "design-media", "dev", "game", "hackathon", "mobile", "security", "web",
)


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
        responsive = 'srcset="assets/readme/architecture-mobile/main.png"'
        if responsive not in text:
            raise ValueError("main: responsive V6 mobile architecture missing")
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
            if len(rows) != len(IMAGE_NAMES) - 1 or not all(re.fullmatch(r"\*\*[0-9]+\*\*", x[2]) for x in rows):
                raise ValueError("main pack index must match the pack visuals and bold numeric counts")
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


def image_digest(path: Path, dims: tuple[int, int]) -> str:
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise ValueError(f"invalid PNG: {path}")
    if struct.unpack(">II", data[16:24]) != dims or data[25] != 2:
        raise ValueError(f"wrong V6 image dimensions or RGB mode: {path}")
    return hashlib.sha256(data).hexdigest()


def optical_center(errors: list[float], limit: float) -> None:
    if len(errors) != 2 or any(not isinstance(x, (int, float)) or abs(x) > limit for x in errors):
        raise ValueError("V6 subject or stage glyph exceeds optical alignment tolerance")


def validate_assets() -> int:
    audit = json.loads((ROOT / "assets/readme/visual-audit.json").read_text())
    if audit.get("schema") != "ai-workflow-readme-v6/v1":
        raise ValueError("V6 banner audit schema missing")
    images = audit["assets"]
    if set(images) != set(IMAGE_NAMES):
        raise ValueError("not all canonical V6 banner artworks are audited")
    seen = set()
    for name, meta in images.items():
        sha = image_digest(ROOT / "assets/readme" / (name + ".png"), (1600, 540))
        if sha != meta.get("sha256") or sha in seen:
            raise ValueError(f"{name}: unreviewed or duplicated V6 banner image")
        if (meta.get("width"), meta.get("height")) != (1600, 540):
            raise ValueError(f"{name}: banner metadata dimensions incorrect")
        optical_center(meta["motif_optical_error"], 2)
        seen.add(sha)
    return len(seen)


def verify_arrow(arrow: dict, cards: list, index: int, direction: str, dims: tuple[int, int]) -> None:
    if (arrow.get("from"), arrow.get("to"), arrow.get("direction")) != (index, index + 1, direction):
        raise ValueError("V6 arrow breaks the stage order or semantic direction")
    if (arrow.get("stroke"), arrow.get("head")) not in {(13, 21), (9, 17)}:
        raise ValueError("V6 arrow width or head does not match the reviewed system")
    points = [arrow[k] for k in ("start", "c1", "c2", "tip")]
    if any(len(x) != 2 or not (0 < x[0] < dims[0] and 0 < x[1] < dims[1]) for x in points):
        raise ValueError("V6 arrow or control point extends beyond image")
    a, b, c, d = points
    for step in range(61):
        t = step / 60
        u = 1 - t
        x = u**3*a[0] + 3*u*u*t*b[0] + 3*u*t*t*c[0] + t**3*d[0]
        y = u**3*a[1] + 3*u*u*t*b[1] + 3*u*t*t*c[1] + t**3*d[1]
        if any(rect[0]-5 <= x <= rect[2]+5 and rect[1]-5 <= y <= rect[3]+5 for rect in cards):
            raise ValueError("V6 arrow collides with an architecture card")
    if direction == "right" and d[0] <= a[0]:
        raise ValueError("V6 right arrow points backwards")
    if direction == "left" and d[0] >= a[0]:
        raise ValueError("V6 left arrow points backwards")
    if direction == "down" and d[1] <= a[1]:
        raise ValueError("V6 down arrow points backwards")


def validate_architecture_assets() -> int:
    """Validate V6 desktop and mobile schematics against source geometry and checksums."""
    audit = json.loads((ROOT / "assets/readme/architecture-audit.json").read_text())
    if audit.get("schema") != "ai-workflow-architecture/v2":
        raise ValueError("architecture audit missing")
    if set(audit.get("images", {})) != set(IMAGE_NAMES) or set(audit.get("mobile_images", {})) != set(IMAGE_NAMES):
        raise ValueError("expected canonical V6 desktop and mobile architecture images")
    tree = ast.parse((ROOT / "scripts/render-readme-architecture.py").read_text())
    definitions = [node.value for node in tree.body
                   if isinstance(node, ast.Assign) and
                   any(isinstance(t, ast.Name) and t.id == "TEMPLATES" for t in node.targets)]
    if len(definitions) != 1:
        raise ValueError("architecture templates not reproducibly declared")
    templates = ast.literal_eval(definitions[0])
    if set(templates) != set(IMAGE_NAMES):
        raise ValueError("renderer and architecture inventory disagree")
    hashes = set()
    for mode, folder, dims, directions in (
        ("images", "architecture", (1920, 960), ("right", "down", "left")),
        ("mobile_images", "architecture-mobile", (900, 1920), ("down", "down", "down")),
    ):
        for name, meta in audit[mode].items():
            sha = image_digest(ROOT / "assets/readme" / folder / (name + ".png"), dims)
            if sha != meta.get("sha256") or sha in hashes:
                raise ValueError(f"{name}: unreviewed or duplicated V6 {folder} artwork")
            hashes.add(sha)
            if ((meta.get("width"), meta.get("height")) != dims or
                    (meta.get("stages"), meta.get("control_layers")) != (4, 3) or
                    len(meta.get("stage_cards", [])) != 4 or
                    len(meta.get("arrows", [])) != 3 or
                    len(meta.get("stage_icon_errors", [])) != 4):
                raise ValueError(f"{name}: V6 {folder} structural metadata mismatch")
            title, accent, subtitle, stages, controls = templates[name]
            if (not title or not accent or not subtitle or len(stages) != 4 or len(controls) != 3 or
                    not all(all(isinstance(field, str) and field for field in row) for row in stages + controls)):
                raise ValueError(f"{name}: architecture content incomplete")
            for error in meta["stage_icon_errors"]:
                optical_center(error, 1.5)
            if mode == "images":
                optical_center(meta["motif_optical_error"], 2)
            cards = meta["stage_cards"]
            for i, direction in enumerate(directions, 1):
                verify_arrow(meta["arrows"][i-1], cards, i, direction, dims)
    return len(audit["images"])


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pack-source", type=Path,
                   help="pre-publication folder with <pack>/README.md and pack.json")
    args = p.parse_args()
    try:
        catalog = json.loads((ROOT / "packs/CATALOG.json").read_text())
        if len(catalog["packs"]) != len(IMAGE_NAMES) - 1:
            raise ValueError("pack count does not match audited README artwork")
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
        if (n_tables, n_skills, n_images, n_architecture) != (
            4 + 3 * len(catalog["packs"]), expected_skills, len(IMAGE_NAMES), len(IMAGE_NAMES)
        ):
            raise ValueError("incomplete tables / skills / images / architecture coverage")
        if f"SPECIALISTS-{expected_skills}-" not in (ROOT / "README.md").read_text():
            raise ValueError("main README specialist count badge differs from catalog")
        print(f"README VISUALS: PASS — {n_tables} tables, {1 + len(catalog['packs'])} directed diagrams, "
              f"{n_skills} skill links, {n_images} V6 banners, {n_architecture} desktop diagrams "
              f"and {n_architecture} mobile diagrams")
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as exc:
        print("README VISUALS: FAIL —", exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
