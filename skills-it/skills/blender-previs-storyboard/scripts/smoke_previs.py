"""Two-shot native Blender smoke; run blender -b --python smoke_previs.py -- --out DIR.

Checks real cameras, story beats, stepped proxies, Workbench PNG output and
editable blend. It deliberately does not claim full animatic MP4 coverage.
"""

import argparse
import json
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).parent))
import bx_previs as P


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    params = parser.parse_args(args)
    out = Path(params.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    sc = P.setup_scene("Film Previs Smoke", res=(640, 360), fps=24, pct=100)
    hero = P.mannequin(sc, "Hero", 1.7, (0, 0, 0))
    beats = ["Hero enters the room", "Hero reacts to a letter"]
    shots = [
        {"id": "sh010", "beats": [1], "subjects": ["Hero"], "size": "wide",
         "lens": 35., "height": "eye", "azimuth": 0.,
         "dur": 1., "intent": "establish geography"},
        {"id": "sh020", "beats": [2], "subjects": ["Hero"], "size": "medium",
         "lens": 55., "height": "eye", "azimuth": 0.,
         "dur": 1., "intent": "isolate reaction"},
    ]
    table = P.shot_list(beats, shots)
    for item in table:
        sc.frame_set(item["frame"])
        P.key_block(P.movables(hero), item["frame"])
    P.make_stepped(P.movables(hero))
    cameras = P.build_shots(sc, table, {"Hero": hero})
    audit = P.audit(sc, table, {"Hero": hero})
    if audit.get("problems"):
        raise RuntimeError("Previs camera/continuity audit failed: " + str(audit["problems"]))
    frames = P.render_stills(sc, table, str(out / "stills"))
    if len(cameras) != 2 or len(frames) != 2:
        raise RuntimeError("Expected exactly two physical shot cameras and two PNGs")
    if any(not Path(p).is_file() or Path(p).stat().st_size < 1000 for p in frames.values()):
        raise RuntimeError("Shot render missing or implausibly small")
    assert len(sc.timeline_markers) == 2
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "previs-smoke.blend"))
    result = {
        "blender": bpy.app.version_string,
        "beats": len(beats),
        "shots": len(table),
        "camera_names": sorted(cam.name for cam in cameras.values()),
        "frames": {k: Path(v).name for k, v in frames.items()},
        "audit": {"problems": audit.get("problems", []), "warnings": audit.get("warnings", [])},
    }
    (out / "report.json").write_text(json.dumps(result, indent=2, default=str) + "\n")
    print("BLENDER PREVIS SMOKE PASS: 2 beats, 2 shot cameras, 2 PNG frames, .blend and clean audit")


if __name__ == "__main__":
    main()
