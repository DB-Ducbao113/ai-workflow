#!/usr/bin/env python3
"""Build a file:// compatible snapshot from the existing canonical color library.

No HTTP server or vendor CDN is required to open the studio. The generated JS
file is reproducible and is checked for drift in regression tests.
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / "references/color-palette-library.json"
DEST = ROOT / "presets.js"


def render():
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    records = data.get("palettes", [])
    if len(records) < 1:
        raise ValueError("No source palette data")
    return ("/* GENERATED from references/color-palette-library.json; do not hand-edit. */\n"
            "globalThis.ColorStudioPresets = " + json.dumps(
                records, indent=2, ensure_ascii=False
            ) + ";\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = render()
    if args.check:
        if not DEST.is_file() or DEST.read_text() != result:
            raise SystemExit("PRESET_SNAPSHOT_OUT_OF_SYNC")
        print("PRESET_SNAPSHOT: PASS")
    else:
        DEST.write_text(result)
        print("PRESET_SNAPSHOT: GENERATED", len(result), "characters")


if __name__ == "__main__":
    main()
