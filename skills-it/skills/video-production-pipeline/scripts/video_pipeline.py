#!/usr/bin/env python3
"""Original six-second video reference: validated shots -> frames/audio -> MP4 -> QA.

Runtime: Python 3.10+, Pillow, ffmpeg with libx264/AAC, ffprobe. No downloads,
network, AI inference, external media, unsafe shell execution or user files
overwritten. Film studio approval and speech caption checks are NOT automated.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import wave

STYLES = ("orbit", "path", "reveal")
SCHEMA = "aco-video/v1"


def sample_project() -> dict:
    shots = [
        ("SH010", "A signal appears", "orbit", "THE SIGNAL",
         "Camera dollies toward the orbiting light and holds",
         "A star travels around a newly visible signal", "Original synthesizer begins"),
        ("SH020", "A path forms", "path", "TRACE THE PATH",
         "Camera tracks right along a growing arc",
         "A glowing path grows toward the far checkpoint", "New melodic tone"),
        ("SH030", "The destination reveals", "reveal", "MOVE FORWARD",
         "Camera pushes forward and settles on the goal",
         "A beacon rises and expands above the horizon", "Final synthesized accent"),
    ]
    return {
        "schema": SCHEMA, "project_id": "signal-lab",
        "brief": {
            "purpose": "Demonstrate an original three-beat moving video with music",
            "audience": "Internal video production and quality-control reference",
            "approval": "demo-only-no-client-approval",
            "logline": "A signal becomes a route, then a destination",
        },
        "delivery": {"width": 768, "height": 432, "fps": 24,
                     "audio_sample_rate": 48000, "target": "web-sdr-reference"},
        "assets": [
            {"id": "drawn", "origin": "original procedural",
             "rights": "owned for demo"},
            {"id": "score", "origin": "original synthetic",
             "rights": "owned for demo"},
        ],
        "shots": [
            {"id": sid, "beat": beat, "start_frame": i * 48, "frames": 48,
             "style": style, "title": title, "camera": camera,
             "subject_action": action, "sound_cue": sound}
            for i, (sid, beat, style, title, camera, action, sound)
            in enumerate(shots)
        ],
    }


def validate(project: dict) -> int:
    if not isinstance(project, dict) or project.get("schema") != SCHEMA:
        raise ValueError("unknown project schema; expected aco-video/v1")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,60}", str(project.get("project_id", ""))):
        raise ValueError("invalid project ID")
    brief = project.get("brief")
    if not isinstance(brief, dict) or any(
        not isinstance(brief.get(k), str) or len(brief[k]) < 12
        for k in ("purpose", "audience", "approval", "logline")
    ):
        raise ValueError("missing meaningful purpose, audience, approval or logline")
    deliver = project.get("delivery")
    if not isinstance(deliver, dict):
        raise ValueError("delivery profile missing")
    w, h, fps, sr = (deliver.get(k) for k in
                     ("width", "height", "fps", "audio_sample_rate"))
    if any(type(x) is not int for x in (w, h, fps, sr)):
        raise ValueError("raster, FPS and sample rate must be exact integers")
    if (w, h) != (768, 432) or fps != 24 or sr != 48000:
        raise ValueError("reference renderer supports exactly 768x432/24fps/48kHz; production engines can implement other locked profiles")
    if deliver.get("target") != "web-sdr-reference":
        raise ValueError("unsupported reference delivery target")
    assets = project.get("assets")
    if (not isinstance(assets, list) or
            any(not isinstance(a, dict) for a in assets) or
            len(assets) != 2 or
            {a.get("id") for a in assets} != {"drawn", "score"}):
        raise ValueError("source inventory missing or unexpected")
    if any(
        not isinstance(a.get("origin"), str) or len(a["origin"].strip()) < 6 or
        not isinstance(a.get("rights"), str) or len(a["rights"].strip()) < 6 or
        a["rights"].lower().strip() in {"unknown", "unlicensed", "tbd", "none"}
        for a in assets
    ):
        raise ValueError("asset provenance and rights cannot be empty")
    shots = project.get("shots")
    if not isinstance(shots, list) or len(shots) != 3:
        raise ValueError("reference must have exactly three explicitly planned shots")
    cursor, seen, styles = 0, set(), []
    for shot in shots:
        if not isinstance(shot, dict):
            raise ValueError("shot must be an object")
        sid = shot.get("id")
        if not isinstance(sid, str) or not re.fullmatch(r"SH\d{3}", sid) or sid in seen:
            raise ValueError(f"invalid or duplicated shot ID: {sid}")
        seen.add(sid)
        frames = shot.get("frames")
        start = shot.get("start_frame")
        if (type(frames) is not int or frames < 24 or
                type(start) is not int or start != cursor):
            raise ValueError(f"{sid}: frames must be positive integers and shots contiguous without gaps/overlaps")
        cursor += frames
        if shot.get("style") not in STYLES:
            raise ValueError(f"{sid}: unknown procedural frame style")
        styles.append(shot["style"])
        for key in ("beat", "title", "camera", "subject_action", "sound_cue"):
            if not isinstance(shot.get(key), str) or len(shot[key].strip()) < 5:
                raise ValueError(f"{sid}: missing {key} intention")
    if styles != list(STYLES):
        raise ValueError("reference story must progress orbit -> path -> reveal")
    if cursor != 144:
        raise ValueError("reference runtime must be 144 frames / 6 seconds")
    return cursor


def load(path: Path) -> dict:
    obj = json.loads(path.read_text(encoding="utf-8"))
    validate(obj)
    return obj


def font(size: int):
    from PIL import ImageFont
    choices = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    ]
    for candidate in choices:
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size)
    try:
        return ImageFont.truetype("DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default()


def draw_frame(shot: dict, local_frame: int, w: int, h: int) -> Image.Image:
    """Animate geometry deliberately; titles alone cannot qualify as motion."""
    from PIL import Image, ImageDraw
    u = local_frame / max(1, shot["frames"] - 1)
    eased = u * u * (3 - 2 * u)
    theme = {"orbit": (11, 18, 40), "path": (16, 35, 48),
             "reveal": (35, 24, 49)}[shot["style"]]
    img = Image.new("RGB", (w, h), theme)
    d = ImageDraw.Draw(img)
    accent = {"orbit": (103, 226, 247), "path": (132, 252, 188),
              "reveal": (248, 186, 121)}[shot["style"]]
    for j in range(20):
        x = int((j * 137 + 79 + 22 * u * (j % 3 - 1)) % w)
        y = int((j * 91 + 31 + 9 * math.sin(u * 6 + j)) % h)
        d.ellipse((x, y, x + 2, y + 2), fill=(83, 95, 124))
    for x in range(0, w, 60):
        d.line((x + (local_frame % 12), 0, x + (local_frame % 12), h),
               fill=tuple(min(255, t + 11) for t in theme), width=1)
    for y in range(20, h, 60):
        d.line((0, y, w, y),
               fill=tuple(min(255, t + 8) for t in theme), width=1)
    cx, cy = int(w * 0.68), int(h * 0.51)
    if shot["style"] == "orbit":
        for r in (43, 84, 121):
            radius = int(r + 11 * eased)
            d.ellipse((cx - radius, cy - radius, cx + radius, cy + radius),
                      outline=accent if r == 84 else (59, 105, 132), width=3 if r == 84 else 1)
        angle = 2 * math.pi * (u * 0.72 - 0.22)
        x, y = cx + int(94 * math.cos(angle)), cy + int(94 * math.sin(angle))
        for radius in (16, 8, 3):
            d.ellipse((x - radius, y - radius, x + radius, y + radius),
                      fill=accent if radius < 8 else (49, 135, 158))
        d.line((cx - 65, cy, cx + 65, cy), fill=(84, 156, 179), width=1)
    elif shot["style"] == "path":
        nodes = [
            (int(w * (0.16 + 0.73 * (i / 79))),
             int(h * (0.66 - 0.22 * math.sin(math.pi * i / 79)
                       + 0.028 * math.sin(i * 0.26))))
            for i in range(80)
        ]
        reached = max(2, int(u * 79))
        d.line(nodes[:reached], fill=(38, 117, 103), width=12, joint="curve")
        d.line(nodes[:reached], fill=accent, width=4, joint="curve")
        x, y = nodes[reached - 1]
        d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=accent)
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(11, 52, 45))
        d.ellipse((nodes[-1][0] - 14, nodes[-1][1] - 14,
                   nodes[-1][0] + 14, nodes[-1][1] + 14),
                  outline=(71, 155, 130), width=2)
    else:
        horizon = int(h * 0.64 + 13 * (1 - eased))
        d.line((0, horizon, w, horizon), fill=(151, 100, 106), width=3)
        x, y = int(w * 0.66), int(h * (0.71 - 0.28 * eased))
        radius = int(34 + 40 * eased)
        for offset in (0, 23, 47):
            r = radius + offset
            d.ellipse((x - r, y - r, x + r, y + r),
                      outline=accent if offset == 0 else (117, 82, 94), width=3 if offset == 0 else 1)
        d.polygon([(x, y - radius * 0.68), (x + 13, y + 14),
                   (x, y + radius * 0.43), (x - 13, y + 14)], fill=accent)
        d.line((x, y, x, horizon), fill=(204, 148, 111), width=2)
    d.text((39, 28), "AGENT COMPANY OS  /  MOTION STUDY 01",
           font=font(13), fill=(146, 159, 179))
    d.text((40, 120), shot["title"], font=font(36), fill=(237, 242, 251))
    d.line((40, 181, 110 + int(45 * eased), 181), fill=accent, width=3)
    d.text((41, 203), shot["id"] + "  /  " + shot["beat"].upper(),
           font=font(13), fill=(194, 211, 226))
    d.text((42, h - 40), "ORIGINAL MOTION + ORIGINAL SYNTH SCORE",
           font=font(11), fill=(139, 158, 174))
    return img


def make_score(path: Path, frames: int, fps: int, sample_rate: int) -> None:
    """Compose original soft layered sine tones with short beats and fades."""
    count = frames * sample_rate // fps
    block = bytearray()
    frequencies = (196., 246.94, 293.66)
    for i in range(count):
        t = i / sample_rate
        si = min(2, int(t // 2))
        freq = frequencies[si]
        fade = min(1.0, t / 0.12, (count - i) / (sample_rate * 0.24))
        beat = t % 0.5
        click = 0.065 * math.sin(2 * math.pi * 690 * beat) * math.exp(-31 * beat)
        base = (0.14 * math.sin(2 * math.pi * freq * t) +
                0.065 * math.sin(2 * math.pi * freq * 1.5 * t) +
                click) * max(0, fade)
        left = int(max(-0.95, min(0.95, base)) * 32767)
        right = int(max(-0.95, min(0.95, base * 0.94)) * 32767)
        block.extend(struct.pack("<hh", left, right))
    with wave.open(str(path), "wb") as audio:
        audio.setnchannels(2)
        audio.setsampwidth(2)
        audio.setframerate(sample_rate)
        audio.writeframes(block)


def fmt_time(frame: int, fps: int) -> str:
    ms = int(round(frame * 1000 / fps))
    seconds, rem = divmod(ms, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{rem:03}"


def captions(project: dict) -> str:
    fps = project["delivery"]["fps"]
    lines = []
    for i, shot in enumerate(project["shots"], 1):
        start, end = shot["start_frame"], shot["start_frame"] + shot["frames"]
        lines.extend([str(i), fmt_time(start, fps) + " --> " + fmt_time(end, fps),
                      "[Original synthesized score]  " + shot["title"], ""])
    return "\n".join(lines)


def run(argv: list[str]) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(argv, check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"tool failed ({exc.returncode}): {argv[0]}: {exc.stderr[-1800:]}") from exc


def create_demo(target: Path) -> None:
    if target.exists():
        raise ValueError("demo folder exists; refusing overwrite")
    target.mkdir(parents=True)
    project = sample_project()
    validate(project)
    (target / "project.json").write_text(json.dumps(project, indent=2) + "\n", encoding="utf-8")
    print("VIDEO DEMO PLAN PASS: 3 locked shots, 144 frames, owned source and score")


def render(project_path: Path, out: Path) -> None:
    project = load(project_path)
    if out.exists():
        raise ValueError("render destination exists; refusing overwrite")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("missing ffmpeg CLI (libx264/AAC); cannot claim a video render")
    out.mkdir(parents=True)
    frame_dir = out / "frames"
    frame_dir.mkdir()
    d = project["delivery"]
    for shot in project["shots"]:
        for local in range(shot["frames"]):
            number = shot["start_frame"] + local
            img = draw_frame(shot, local, d["width"], d["height"])
            img.save(frame_dir / f"{number:05}.png")
    make_score(out / "original-score.wav", 144, d["fps"], d["audio_sample_rate"])
    (out / "captions.srt").write_text(captions(project), encoding="utf-8")
    duration = 144 / d["fps"]
    cmd = [ffmpeg, "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
           "-framerate", str(d["fps"]), "-start_number", "0",
           "-i", str(frame_dir / "%05d.png"), "-i", str(out / "original-score.wav"),
           "-map", "0:v:0", "-map", "1:a:0", "-t", str(duration),
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
           "-pix_fmt", "yuv420p", "-r", str(d["fps"]), "-color_primaries", "bt709",
           "-color_trc", "bt709", "-colorspace", "bt709",
           "-c:a", "aac", "-b:a", "192k", "-ar", str(d["audio_sample_rate"]),
           "-ac", "2", "-af", "loudnorm=I=-18:LRA=7:TP=-1.5",
           "-movflags", "+faststart", str(out / "review.mp4")]
    run(cmd)
    print(f"VIDEO RENDER PASS: {out / 'review.mp4'}; 144 original moving frames, stereo score and SRT")


def video_info(video: Path) -> dict:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise RuntimeError("ffprobe unavailable; cannot inspect the actual encoded file")
    result = run([ffprobe, "-v", "error", "-count_frames",
                  "-show_entries", "stream=codec_type,codec_name,profile,width,height,pix_fmt,avg_frame_rate,nb_read_frames,sample_rate,channels,duration,color_space,color_primaries,color_transfer:format=duration",
                  "-of", "json", str(video)])
    return json.loads(result.stdout)


def read_frame(video: Path, frame: int, file: Path) -> None:
    """Decode a specific actual encoded frame, not the original PNG source."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg unavailable for decoded visual QA")
    run([ffmpeg, "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
         "-i", str(video), "-vf", f"select=eq(n\\,{frame})",
         "-frames:v", "1", str(file)])
    if not file.exists() or file.stat().st_size < 600:
        raise RuntimeError(f"missing decoded frame {frame}")


def verify(project_path: Path, video: Path, out: Path) -> dict:
    from PIL import Image, ImageChops, ImageDraw, ImageStat
    project = load(project_path)
    if not video.is_file() or video.stat().st_size < 8000:
        raise RuntimeError("actual exported video is absent/empty")
    out.mkdir(parents=True, exist_ok=True)
    meta = video_info(video)
    streams = meta.get("streams", [])
    videos = [s for s in streams if s.get("codec_type") == "video"]
    audios = [s for s in streams if s.get("codec_type") == "audio"]
    if len(videos) != 1 or len(audios) != 1:
        raise RuntimeError("expected exactly one video and one audio stream")
    v, a = videos[0], audios[0]
    d = project["delivery"]
    tests = {
        "video_codec": v.get("codec_name") == "h264",
        "audio_codec": a.get("codec_name") == "aac",
        "raster": (v.get("width"), v.get("height")) == (d["width"], d["height"]),
        "fps": Fraction(v.get("avg_frame_rate", "0")) == Fraction(d["fps"]),
        "frames": int(v.get("nb_read_frames") or -1) == 144,
        "pixel_format": v.get("pix_fmt") == "yuv420p",
        "audio_48k_stereo": int(a.get("sample_rate") or 0) == 48000 and a.get("channels") == 2,
        "duration": abs(float(meta["format"]["duration"]) - 6.0) <= 0.08,
        "source_srt": (video.parent / "captions.srt").is_file() and
                      (video.parent / "captions.srt").read_text() == captions(project),
    }
    review = out / "decoded-frames"
    review.mkdir(exist_ok=True)
    preview = []
    for shot in project["shots"]:
        images = []
        for offset in (8, shot["frames"] - 8):
            index = shot["start_frame"] + offset
            file = review / f"{shot['id']}_{index:03}.png"
            read_frame(video, index, file)
            images.append(Image.open(file).convert("RGB"))
        diff = ImageStat.Stat(ImageChops.difference(*images)).mean
        change = sum(diff) / len(diff)
        if change < 0.9:
            tests[f"motion_{shot['id']}"] = False
        else:
            tests[f"motion_{shot['id']}"] = True
        if min(sum(ImageStat.Stat(i).mean) / 3 for i in images) <= 11:
            tests[f"not_black_{shot['id']}"] = False
        else:
            tests[f"not_black_{shot['id']}"] = True
        preview.append((shot["id"], images, round(change, 3)))
    thumb_w, thumb_h = 360, 203
    sheet = Image.new("RGB", (2 * thumb_w, len(preview) * (thumb_h + 20)), "#182033")
    dr = ImageDraw.Draw(sheet)
    for j, (sid, imgs, _) in enumerate(preview):
        for k, img in enumerate(imgs):
            sheet.paste(img.resize((thumb_w, thumb_h)), (k * thumb_w, j * (thumb_h + 20)))
        dr.text((10, j * (thumb_h + 20) + thumb_h), sid + " : decoded start/end", fill="white")
    sheet.save(out / "contact-sheet.png")
    try:
        meters = run([shutil.which("ffmpeg") or "ffmpeg", "-hide_banner", "-nostats",
                      "-i", str(video), "-vn", "-af", "volumedetect", "-f", "null", "-"])
        audio_log = meters.stderr
    except subprocess.CalledProcessError as exc:
        raise RuntimeError("cannot decode audio for listening-level check") from exc
    volume = re.findall(r"max_volume:\s*([-\d.]+)\s*dB", audio_log)
    peak = float(volume[-1]) if volume else None
    tests["sound_is_audible_not_clipped"] = peak is not None and -48 <= peak <= -0.05
    result = {
        "project_id": project["project_id"],
        "video": video.name,
        "sha256": hashlib.sha256(video.read_bytes()).hexdigest(),
        "frame_count_expected": 144,
        "reviewed_decoded_pairs": {sid: {"mean_abs_rgb_delta": change}
                                   for sid, _, change in preview},
        "sample_peak_dbfs": peak,
        "checks": tests,
        "technical_pass": all(tests.values()),
        "creative_review": "NOT_RUN: soundtrack listening, editorial/color/typography and actual client approval are separate",
        "production_scope": "synthetic 2D motion + synthetic score; not live action, speech, VFX, full NLE mix, color grading or user film approval",
    }
    (out / "report.json").write_text(json.dumps(result, indent=2) + "\n")
    if not result["technical_pass"]:
        raise RuntimeError("VIDEO QA FAIL: " + str([k for k, ok in tests.items() if not ok]))
    print("VIDEO QA PASS: 144 encoded frames, 3 independently moving shots, decoded stereo sound, frame-accurate SRT and contact sheet")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("demo").add_argument("--out", type=Path, required=True)
    sub.add_parser("validate").add_argument("--project", type=Path, required=True)
    p = sub.add_parser("render")
    p.add_argument("--project", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p = sub.add_parser("verify")
    p.add_argument("--project", type=Path, required=True)
    p.add_argument("--video", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.action == "demo":
            create_demo(args.out)
        elif args.action == "validate":
            frames = validate(load(args.project))
            print(f"VIDEO PLAN PASS: {frames} frames, no missing beats/gaps, source rights documented")
        elif args.action == "render":
            render(args.project, args.out)
        else:
            verify(args.project, args.video, args.out)
    except (ValueError, OSError, RuntimeError, subprocess.CalledProcessError,
            json.JSONDecodeError) as exc:
        print(f"VIDEO PIPELINE FAIL: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
