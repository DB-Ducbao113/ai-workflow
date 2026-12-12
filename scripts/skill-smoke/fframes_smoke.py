#!/usr/bin/env python3
"""Prepare and verify a real native fframes audiovisual smoke test.

This script never installs tools. The isolated CI job supplies an official
version-pinned cargo-fframes project, Rust, FFmpeg and ffprobe.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import struct
import subprocess
import sys
import wave


def prepare(project: Path) -> None:
    source = project / "src/lib.rs"
    media = project / "media"
    if not source.is_file() or not media.is_dir():
        raise RuntimeError("Expected a freshly scaffolded fframes CPU project")
    text = source.read_text()
    duration = "Duration::Seconds(6.0)"
    needle = "AudioMap::none()"
    if text.count(duration) != 1 or text.count(needle) != 1:
        raise RuntimeError("Template API changed: do not modify unidentified source")
    text = text.replace(duration, "Duration::Seconds(1.5)")
    text = text.replace(
        needle,
        """AudioMap::from([
            fframes::AudioTrack::new(
                "cue.wav",
                fframes::AudioTimestamp::Second(0.25)..fframes::AudioTimestamp::Eof,
            ).gain_db(-9.),
        ])""",
    )
    source.write_text(text)
    sound = media / "cue.wav"
    if sound.exists():
        raise RuntimeError("Refusing to overwrite an existing sound asset")
    rate = 44_100
    count = rate
    with wave.open(str(sound), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        samples = b"".join(
            struct.pack("<h", int(11000 * math.sin(2 * math.pi * 440 * i / rate)))
            for i in range(count)
        )
        wav.writeframes(samples)
    print("PREPARE PASS: 1.5s / 15fps visual sequence + 440Hz audio at 0.25s")


def verify(video: Path, frames: Path) -> None:
    if not video.is_file() or video.stat().st_size < 1024:
        raise RuntimeError("Missing or empty rendered MP4")
    pngs = list(frames.rglob("*.png"))
    if len(pngs) < 2 or any(f.stat().st_size < 100 for f in pngs):
        raise RuntimeError("Expected at least two non-empty native frame PNGs")

    result = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate",
            "-of", "json", str(video),
        ],
        check=True, capture_output=True, text=True,
    )
    info = json.loads(result.stdout)
    streams = info["streams"]
    visual = [x for x in streams if x.get("codec_type") == "video"]
    audio = [x for x in streams if x.get("codec_type") == "audio"]
    if len(visual) != 1 or len(audio) != 1:
        raise RuntimeError(f"Expected video and audio tracks; got {streams}")
    v = visual[0]
    if v["width"] != v["height"] or v["width"] not in (540, 1080):
        raise RuntimeError(f"Expected 540x540 draft or 1080x1080: {v}")
    if v["r_frame_rate"] != "15/1":
        raise RuntimeError(f"Expected 15fps: {v}")
    duration = float(info["format"]["duration"])
    if not 1.4 <= duration <= 1.7:
        raise RuntimeError(f"Expected ~1.5 seconds; got {duration}")

    # Verify samples are actually non-silent, not merely a declared empty track.
    samples = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(video), "-vn",
         "-f", "s16le", "-ac", "1", "-ar", "8000", "-"],
        check=True, capture_output=True,
    ).stdout
    if len(samples) < 16000:
        raise RuntimeError("Insufficient decoded audio samples")
    vals = struct.iter_unpack("<h", samples)
    peak = max(abs(v[0]) for v in vals)
    if peak < 200:
        raise RuntimeError("Audio track is effectively silent")
    print(
        f"FFRAMES SMOKE PASS: {len(pngs)} PNGs, "
        f"{v['width']}x{v['height']} at {v['r_frame_rate']}fps, "
        f"{duration:.3f}s, audio codec {audio[0]['codec_name']}, "
        f"decoded audio peak {peak}"
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--project", type=Path, required=True)
    v = sub.add_parser("verify")
    v.add_argument("--video", type=Path, required=True)
    v.add_argument("--frames", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.action == "prepare":
            prepare(args.project)
        else:
            verify(args.video, args.frames)
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"FFRAMES SMOKE FAIL: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
