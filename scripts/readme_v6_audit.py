#!/usr/bin/env python3
"""Record source-backed image geometry and checksums for the unified V6 design."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets/readme"
RENDER_MANIFEST = ASSETS / "v6-render-manifest.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def export_audits() -> None:
    manifest = json.loads(RENDER_MANIFEST.read_text())
    from readme_v6_render import REF

    names = list(REF.TEMPLATES)
    expected = set(names)
    assert set(manifest["banners"]) == set(manifest["architecture"]) == expected

    banners = {}
    desktop = {}
    mobile = {}
    for name in names:
        banner_geom = manifest["banners"][name]["layout"]
        desktop_geom = manifest["architecture"][name]["layout"]
        from readme_v6_mobile import render

        mobile_path, mobile_geom = render(name)
        assert banner_geom["canvas"] == [1600, 540]
        assert desktop_geom["canvas"] == [1920, 960]
        assert mobile_geom["canvas"] == [900, 1920]
        assert len(desktop_geom["stages"]) == len(mobile_geom["cards"]) == 4
        assert len(desktop_geom["layers"]) == len(mobile_geom["layers"]) == 3

        banners[name] = {
            "sha256": digest(ASSETS / (name + ".png")),
            "width": 1600,
            "height": 540,
            "motif_optical_error": banner_geom["art"]["optical_error"],
            "source": "V6 unified paper-layer layout",
        }
        desktop[name] = {
            "sha256": digest(ASSETS / "architecture" / (name + ".png")),
            "width": 1920,
            "height": 960,
            "stages": 4,
            "control_layers": 3,
            "stage_cards": desktop_geom["cards"],
            "arrows": desktop_geom["arrows"],
            "motif_optical_error": desktop_geom["art"]["optical_error"],
            "stage_icon_errors": [s["icon"]["optical_error"] for s in desktop_geom["stages"]],
        }
        mobile[name] = {
            "sha256": digest(mobile_path),
            "width": 900,
            "height": 1920,
            "stages": 4,
            "control_layers": 3,
            "stage_cards": [s["rect"] for s in mobile_geom["cards"]],
            "arrows": mobile_geom["arrows"],
            "stage_icon_errors": [s["icon"]["optical_error"] for s in mobile_geom["cards"]],
        }

    (ASSETS / "visual-audit.json").write_text(json.dumps({
        "schema": "ai-workflow-readme-v6/v1",
        "review": f"V6 unified graphic system: foreground optical centers, {len(banners)} categories, authored source retained",
        "assets": banners,
    }, indent=2) + "\n")
    (ASSETS / "architecture-audit.json").write_text(json.dumps({
        "schema": "ai-workflow-architecture/v2",
        "title": "AI Workflow V6 desktop and mobile architecture diagrams",
        "images": desktop,
        "mobile_images": mobile,
    }, indent=2) + "\n")
    RENDER_MANIFEST.unlink()
    print(f"V6 AUDIT: {len(banners)} banners, {len(desktop)} desktop and {len(mobile)} mobile diagrams")


if __name__ == "__main__":
    export_audits()
