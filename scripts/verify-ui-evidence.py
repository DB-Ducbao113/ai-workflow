#!/usr/bin/env python3
"""Validate a real web/mobile UI evidence bundle for Gate 3/5/7.

Usage: python3 scripts/verify-ui-evidence.py <manifest.json> --surface web|mobile
Structural checks cannot replace the required visual review of actual screenshots.
Missing host/browser/simulator evidence is BLOCKED, never treated as PASS.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import sys
import zlib

REQUIRED_STOPS = {0, 25, 50, 75, 100}
COMMIT_RE = re.compile(r"^[0-9a-fA-F]{7,40}$")


def local_file(root: Path, value: object, errors: list[str], label: str) -> Path | None:
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{label}: missing relative file path")
        return None
    candidate = Path(value)
    if candidate.is_absolute() or ".." in candidate.parts:
        errors.append(f"{label}: path must stay inside the evidence bundle")
        return None
    path = root / candidate
    if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(root.resolve()):
        errors.append(f"{label}: missing, symlinked, or outside evidence bundle: {value}")
        return None
    if path.stat().st_size == 0:
        errors.append(f"{label}: evidence file is empty: {value}")
        return None
    return path


def png_dimensions(path: Path) -> tuple[int, int]:
    """Read and CRC-check PNG chunks without introducing a nonstandard dependency."""
    data = path.read_bytes()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("not a PNG image")
    offset = 8
    dimensions = None
    seen_idat = seen_end = False
    while offset + 12 <= len(data):
        size = struct.unpack_from(">I", data, offset)[0]
        if size > 64 * 1024 * 1024:
            raise ValueError("oversized PNG chunk")
        end = offset + 12 + size
        if end > len(data):
            raise ValueError("truncated PNG chunk")
        name = data[offset + 4:offset + 8]
        payload = data[offset + 8:offset + 8 + size]
        crc = struct.unpack_from(">I", data, offset + 8 + size)[0]
        if zlib.crc32(name + payload) & 0xFFFFFFFF != crc:
            raise ValueError("invalid PNG chunk checksum")
        if name == b"IHDR":
            if dimensions is not None or size != 13:
                raise ValueError("bad PNG IHDR")
            dimensions = struct.unpack_from(">II", payload, 0)
        elif name == b"IDAT":
            seen_idat = True
        elif name == b"IEND":
            seen_end = True
            if end != len(data):
                raise ValueError("trailing bytes after PNG end")
            break
        offset = end
    if not seen_end or not seen_idat or dimensions is None:
        raise ValueError("missing PNG IHDR/IDAT/IEND")
    return dimensions


def validate(manifest_path: Path, surface: str | None = None) -> list[str]:
    errors: list[str] = []
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError) as exc:
        return [f"UI evidence manifest unreadable: {exc}"]
    if not isinstance(data, dict):
        return ["UI evidence manifest must be a JSON object"]
    root = manifest_path.resolve().parent
    if data.get("schema_version") != 1 or type(data.get("schema_version")) is not int:
        errors.append("schema_version must be integer 1")
    current = data.get("surface")
    if current not in ("web", "mobile") or (surface and current != surface):
        errors.append(f"UI surface mismatch: expected {surface or 'web/mobile'}, got {current}")
        return errors
    if not COMMIT_RE.fullmatch(str(data.get("source_commit", ""))):
        errors.append("source_commit must be a real Git revision (7-40 hex characters)")
    runtime = data.get("runtime")
    if not isinstance(runtime, dict):
        return errors + ["runtime must record the actual executed command and log"]
    if not isinstance(runtime.get("command"), str) or len(runtime["command"].strip()) < 5:
        errors.append("runtime.command missing")
    if type(runtime.get("exit_code")) is not int or runtime["exit_code"] != 0:
        errors.append("runtime.exit_code must be numeric 0")
    local_file(root, runtime.get("log"), errors, "runtime.log")
    if current == "mobile":
        if runtime.get("device_kind") not in ("ios-simulator", "android-emulator"):
            errors.append("mobile requires a real iOS simulator or Android emulator")
        if not isinstance(runtime.get("device_id"), str) or not runtime["device_id"].strip():
            errors.append("mobile runtime.device_id missing")
    review = data.get("review")
    if not isinstance(review, dict):
        return errors + ["review with reviewer, PASS verdict, and review notes is required"]
    if not isinstance(review.get("reviewer"), str) or not review["reviewer"].strip():
        errors.append("review.reviewer missing")
    if review.get("status") != "PASS":
        errors.append("visual review status is not PASS")
    notes = local_file(root, review.get("notes"), errors, "review.notes")
    if notes:
        txt = notes.read_text(encoding="utf-8", errors="replace")
        if len(txt.strip()) < 40:
            errors.append("visual review notes are too short for a meaningful inspection")
        if current == "web" and not all(k in txt.lower() for k in ("desktop", "mobile")):
            errors.append("review notes must address desktop and mobile separately")

    captures = data.get("captures")
    if not isinstance(captures, list) or not captures:
        return errors + ["captures must list actual screenshot PNGs"]
    seen_names: set[str] = set()
    available: dict[str, set[int]] = {"desktop": set(), "mobile": set()}
    hashes: dict[str, set[str]] = {"desktop": set(), "mobile": set()}
    screens: set[str] = set()
    for i, cap in enumerate(captures):
        label = f"capture[{i}]"
        if not isinstance(cap, dict):
            errors.append(f"{label}: must be a JSON object")
            continue
        filename = cap.get("file")
        png = local_file(root, filename, errors, f"{label}.file")
        if isinstance(filename, str):
            if filename in seen_names:
                errors.append(f"{label}: screenshot reused at multiple checkpoints")
            seen_names.add(filename)
        if not png:
            continue
        try:
            width, height = png_dimensions(png)
        except (OSError, ValueError, struct.error) as exc:
            errors.append(f"{label}: invalid PNG screenshot ({exc})")
            continue
        if [width, height] != cap.get("pixels"):
            errors.append(f"{label}: declared pixels differ from actual PNG {width}x{height}")
        if width < 200 or height < 400:
            errors.append(f"{label}: screenshot is implausibly small ({width}x{height})")
        if current == "web":
            viewport = cap.get("viewport")
            stop = cap.get("checkpoint")
            if viewport not in available:
                errors.append(f"{label}: expected web viewport desktop or mobile")
                continue
            if viewport == "desktop" and (width < 1000 or height < 600):
                errors.append(f"{label}: desktop screenshot viewport is too small")
            if viewport == "mobile" and (width < 280 or width > 600 or height < 550):
                errors.append(f"{label}: web mobile screenshot must be phone-width")
            if type(stop) is not int or stop not in REQUIRED_STOPS:
                errors.append(f"{label}: unsupported scroll checkpoint {stop}")
            else:
                if stop in available[viewport]:
                    errors.append(f"{label}: duplicate {viewport} checkpoint {stop}")
                available[viewport].add(stop)
            hashes[viewport].add(hashlib.sha256(png.read_bytes()).hexdigest())
        else:
            screen = cap.get("screen")
            if not isinstance(screen, str) or not screen.strip():
                errors.append(f"{label}: mobile screen identifier missing")
            else:
                screens.add(screen)
            if width >= height:
                errors.append(f"{label}: native simulator screenshot must be portrait for this QA profile")
    if current == "web":
        for kind in ("desktop", "mobile"):
            required = REQUIRED_STOPS if data.get("scroll_effects") is True else {0}
            missing = required - available[kind]
            if missing:
                errors.append(f"missing {kind} screenshot checkpoints: {sorted(missing)}")
            if data.get("scroll_effects") is True and len(hashes[kind]) < 2:
                errors.append(f"{kind} scroll screenshots are identical; no visible scroll-state evidence")
    else:
        changed = data.get("changed_screens")
        if not isinstance(changed, list) or not changed or not all(isinstance(s, str) and s.strip() for s in changed):
            errors.append("mobile changed_screens must enumerate all affected screens")
        elif set(changed) - screens:
            errors.append(f"mobile screenshots missing changed screens: {sorted(set(changed) - screens)}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--surface", choices=("web", "mobile"), required=True)
    args = parser.parse_args()
    errors = validate(args.manifest, args.surface)
    if errors:
        for err in errors:
            print("UI-EVIDENCE FAIL:", err)
        return 1
    print(f"UI-EVIDENCE PASS: {args.surface} runtime, screenshots, and review files structurally validated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
