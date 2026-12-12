#!/usr/bin/env python3
"""Build and verify auditable voice auditions, NOT an automated voice-quality judge.

Python 3.10+ standard library. No voice synthesis, network, copying copyrighted
audio, secrets, or implied commercial rights. Candidate samples stay private.
"""

from __future__ import annotations

import argparse
from array import array
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import wave

WEIGHTS = {
    "tone_accuracy": .30,
    "naturalness": .25,
    "scene_fit": .20,
    "pacing": .15,
    "consistency": .10,
}
CATALOG = Path(__file__).resolve().parents[1] / "references" / "voice-catalog.json"
SUPPORTED = {"vi-VN", "en-US"}


def catalog():
    result = json.loads(CATALOG.read_text(encoding="utf-8"))
    voices = result.get("voices", [])
    if not isinstance(voices, list) or len(voices) < 8:
        raise ValueError("voice provider catalog is empty or corrupt")
    index = {}
    for voice in voices:
        key = (voice["provider"], voice["voice_id"])
        if key in index:
            raise ValueError(f"duplicate voice catalog ID: {key}")
        index[key] = voice
    return index


def original_project() -> dict:
    return {
        "schema": "aco-voice-cast/v1",
        "project_id": "original-voice-audition",
        "release_use": "commercial-video",
        "roles": [
            {
                "id": "narrator",
                "description": "Clear warm Vietnamese technical video narrator",
                "locale": "vi-VN",
                "requested_accent": "southern",
                "performance_brief": "Natural patient explanatory voice; clear technical terms",
                "script": (
                    "Hôm nay, chúng ta tìm hiểu vì sao mạng Wi-Fi đôi khi bị chậm. "
                    "Bộ định tuyến, hay router, gửi dữ liệu đến thiết bị qua những bước nào? "
                    "Hãy thử kiểm tra DHCP, VLAN và GPS, rồi dừng lại một nhịp."
                ),
            },
            {
                "id": "character",
                "description": "Friendly supporting character with clear educational delivery",
                "locale": "vi-VN",
                "requested_accent": "unspecified",
                "performance_brief": "Curious, concerned for one beat, then optimistic",
                "script": (
                    "Đèn tín hiệu vừa tắt. Cậu ấy nhìn quanh, dừng lại một nhịp... "
                    "rồi quyết định thử lại. Khi đã hiểu hệ thống, mình sẽ biết phải làm gì."
                ),
            },
        ],
        "candidates": [
            {"id": "VO1", "role_id": "narrator", "provider": "fpt",
             "voice_id": "lannhi", "model": "v5", "voice_origin": "prebuilt",
             "rights": {"status": "UNVERIFIED", "scope": "", "evidence_file": ""}},
            {"id": "VO2", "role_id": "narrator", "provider": "fpt",
             "voice_id": "banmai", "model": "v5", "voice_origin": "prebuilt",
             "rights": {"status": "UNVERIFIED", "scope": "", "evidence_file": ""}},
            {"id": "VO3", "role_id": "character", "provider": "fpt",
             "voice_id": "leminh", "model": "v5", "voice_origin": "prebuilt",
             "rights": {"status": "UNVERIFIED", "scope": "", "evidence_file": ""}},
            {"id": "VO4", "role_id": "character", "provider": "azure",
             "voice_id": "vi-VN-NamMinhNeural", "model": "azure-standard",
             "voice_origin": "prebuilt",
             "rights": {"status": "UNVERIFIED", "scope": "", "evidence_file": ""}},
        ],
        "auditions": [],
        "selections": [],
        "pronunciation_glossary": [
            {"term": "Wi-Fi", "spoken_form": "verify by hearing; do not assume"},
            {"term": "DHCP", "spoken_form": "verify by hearing; do not assume"},
            {"term": "VLAN", "spoken_form": "verify by hearing; do not assume"},
        ],
    }


def safe_file(root: Path, value: object, label: str) -> Path:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label}: missing relative evidence path")
    rel = Path(value)
    if rel.is_absolute() or ".." in rel.parts:
        raise ValueError(f"{label}: paths must stay inside the casting project")
    full = root / rel
    if full.is_symlink() or not full.is_file() or not full.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"{label}: missing or symlinked evidence file")
    if not 0 < full.stat().st_size <= 32 * 1024 * 1024:
        raise ValueError(f"{label}: evidence empty or oversized")
    return full


def wav_stats(path: Path) -> dict:
    try:
        with wave.open(str(path), "rb") as snd:
            channels, width, rate, frames = (
                snd.getnchannels(), snd.getsampwidth(),
                snd.getframerate(), snd.getnframes()
            )
            if channels not in (1, 2) or width != 2 or not 16000 <= rate <= 96000:
                raise ValueError("audition WAV must be PCM16 mono/stereo 16–96 kHz")
            duration = frames / rate
            if not 1.0 <= duration <= 120.0:
                raise ValueError(f"audition duration {duration:.1f}s outside 1–120 seconds")
            chunks = 0
            squares = 0
            clipped = 0
            peak = 0
            while True:
                buf = snd.readframes(16384)
                if not buf:
                    break
                values = array("h")
                values.frombytes(buf)
                for sample in values:
                    peak = max(peak, abs(sample))
                    squares += sample * sample
                    clipped += abs(sample) >= 32765
                chunks += len(values)
    except (EOFError, wave.Error) as exc:
        raise ValueError(f"invalid RIFF/WAV audio: {exc}") from exc
    if chunks < 1000:
        raise ValueError("audition has too few samples")
    rms = math.sqrt(squares / chunks) / 32768
    if rms < .002:
        raise ValueError("audition is nearly silent; sample cannot prove a spoken voice")
    if clipped / chunks > .005:
        raise ValueError("audition PCM contains excessive clipping")
    return {
        "duration_seconds": round(duration, 3), "rate": rate,
        "channels": channels, "peak_pcm": peak,
        "rms_normalized": round(rms, 5), "clipping_fraction": round(clipped / chunks, 6),
    }


def lint(project: dict) -> None:
    if not isinstance(project, dict) or project.get("schema") != "aco-voice-cast/v1":
        raise ValueError("unsupported voice casting schema")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,60}", str(project.get("project_id", ""))):
        raise ValueError("invalid project ID")
    if project.get("release_use") not in ("commercial-video", "personal-video", "internal-preview"):
        raise ValueError("release_use must state the exact intended distribution class")
    roles = project.get("roles")
    if not isinstance(roles, list) or not roles:
        raise ValueError("casting must declare at least one role")
    role_ids = set()
    for role in roles:
        if not isinstance(role, dict):
            raise ValueError("role must be an object")
        rid = role.get("id")
        if not isinstance(rid, str) or not re.fullmatch(r"[a-z][a-z0-9-]{2,40}", rid) or rid in role_ids:
            raise ValueError("duplicate or invalid voice role ID")
        role_ids.add(rid)
        if role.get("locale") not in SUPPORTED:
            raise ValueError(f"{rid}: unsupported / unspecified locale")
        for k in ("description", "performance_brief", "script", "requested_accent"):
            if not isinstance(role.get(k), str) or len(role[k].strip()) < 8:
                raise ValueError(f"{rid}: missing meaningful {k}")
        if len(role["script"]) < 70:
            raise ValueError(f"{rid}: fixed comparison script is too short")
    items = project.get("candidates")
    if not isinstance(items, list) or not items:
        raise ValueError("no voice audition candidates")
    known = catalog()
    candidate_ids = set()
    role_candidates = {x: 0 for x in role_ids}
    for candidate in items:
        if not isinstance(candidate, dict):
            raise ValueError("candidate must be an object")
        cid = candidate.get("id")
        if not isinstance(cid, str) or not re.fullmatch(r"VO\d{1,3}", cid) or cid in candidate_ids:
            raise ValueError("duplicate or invalid audition candidate ID")
        candidate_ids.add(cid)
        rid = candidate.get("role_id")
        if rid not in role_ids:
            raise ValueError(f"{cid}: unknown role")
        role_candidates[rid] += 1
        if (candidate.get("provider"), candidate.get("voice_id")) not in known:
            raise ValueError(f"{cid}: voice not in documented catalog; add verified source metadata first")
        target_locale = next(x["locale"] for x in roles if x["id"] == rid)
        if known[candidate["provider"], candidate["voice_id"]]["locale"] != target_locale:
            raise ValueError(f"{cid}: candidate language does not match role")
        if not isinstance(candidate.get("model"), str) or not candidate["model"].strip():
            raise ValueError(f"{cid}: model version is missing")
        if candidate.get("voice_origin") not in ("prebuilt", "custom-consented"):
            raise ValueError(f"{cid}: voice_origin must be explicitly prebuilt/custom-consented")
        if candidate["voice_origin"] != "prebuilt":
            raise ValueError(f"{cid}: custom cloned voices require separate provider-authorized consent workflow")
        rights = candidate.get("rights")
        if not isinstance(rights, dict) or rights.get("status") not in ("UNVERIFIED", "VERIFIED", "NOT_PERMITTED"):
            raise ValueError(f"{cid}: invalid rights review state")
    if any(count < 2 for count in role_candidates.values()):
        raise ValueError("each voice role needs at least two comparable candidates")
    auditions, selections = project.get("auditions"), project.get("selections")
    if not isinstance(auditions, list) or not isinstance(selections, list):
        raise ValueError("auditions and selections must be explicit arrays")
    audition_ids = [a.get("candidate_id") for a in auditions if isinstance(a, dict)]
    if len(audition_ids) != len(auditions) or len(set(audition_ids)) != len(audition_ids):
        raise ValueError("duplicate or invalid audition entries")
    if any(cid not in candidate_ids for cid in audition_ids):
        raise ValueError("audition for unknown candidate")
    selected_roles = [s.get("role_id") for s in selections if isinstance(s, dict)]
    if len(selected_roles) != len(selections) or len(set(selected_roles)) != len(selected_roles):
        raise ValueError("duplicate or invalid selected roles")
    if any(r not in role_ids for r in selected_roles):
        raise ValueError("selection for unknown role")


def review(project: dict, root: Path) -> dict:
    lint(project)
    results = {}
    auditions_by_id = {a["candidate_id"]: a for a in project["auditions"]}
    roles = {x["id"]: x for x in project["roles"]}
    candidates = {x["id"]: x for x in project["candidates"]}
    for sid, cand in candidates.items():
        aud = auditions_by_id.get(sid)
        if aud is None:
            results[sid] = {"status": "NOT_RUN", "reason": "no voice WAV audition or listening notes"}
            continue
        try:
            file = safe_file(root, aud.get("audio_file"), f"{sid}.audio_file")
            digest = hashlib.sha256(file.read_bytes()).hexdigest()
            if digest != aud.get("sha256"):
                raise ValueError("audition audio SHA-256 mismatch")
            stats = wav_stats(file)
            if aud.get("listened") is not True:
                raise ValueError("audio cannot be approved without actual listening")
            if not isinstance(aud.get("reviewer"), str) or len(aud["reviewer"]) < 4:
                raise ValueError("listening review has no identified reviewer")
            if not isinstance(aud.get("notes"), str) or len(aud["notes"]) < 40:
                raise ValueError("review notes must discuss pronunciation and delivery")
            scores = aud.get("scores")
            if not isinstance(scores, dict) or set(scores) != set(WEIGHTS):
                raise ValueError("all five listening criteria required")
            if any(type(v) is not int or not 0 <= v <= 5 for v in scores.values()):
                raise ValueError("voice scores must be integers 0–5")
            weighted = sum(scores[k] * w for k, w in WEIGHTS.items())
            if scores["tone_accuracy"] < 4 or weighted < 4.0:
                raise ValueError(f"audition did not meet language/tone/fit threshold ({weighted:.2f}/5)")
            if aud.get("script_text") != roles[cand["role_id"]]["script"]:
                raise ValueError("audition input script does not match role's locked comparison text")
            results[sid] = {
                "status": "AUDITION_REVIEWED", "score": round(weighted, 3),
                "duration_seconds": stats["duration_seconds"], "sha256": digest,
                "audio": stats,
                "limitations": "Listening claim and license remain independently reviewable.",
            }
        except (ValueError, OSError) as exc:
            results[sid] = {"status": "FAIL", "reason": str(exc)}
    approved = {}
    for selection in project["selections"]:
        rid, cid = selection.get("role_id"), selection.get("candidate_id")
        if cid not in candidates or candidates[cid]["role_id"] != rid:
            approved[rid] = {"status": "FAIL", "reason": "selected voice does not match known role"}
            continue
        if results[cid]["status"] != "AUDITION_REVIEWED":
            approved[rid] = {"status": "BLOCKED", "reason": "selected voice lacks accepted audio review"}
            continue
        try:
            c = candidates[cid]
            license_info = c["rights"]
            if license_info["status"] != "VERIFIED" or license_info.get("scope") != project["release_use"]:
                raise ValueError("provider rights not verified for exact release use")
            rights = safe_file(root, license_info.get("evidence_file"), "license evidence")
            if len(rights.read_text(encoding="utf-8")) < 50:
                raise ValueError("license evidence must describe actual reviewed rights/terms")
            if selection.get("user_approved") is not True:
                raise ValueError("user has not approved exact voice")
            approval = safe_file(root, selection.get("approval_evidence_file"), "user approval evidence")
            if len(approval.read_text(encoding="utf-8")) < 30:
                raise ValueError("user approval evidence is insufficient")
            approved[rid] = {"status": "VOICE_APPROVED", "candidate_id": cid}
        except (OSError, ValueError, UnicodeError) as exc:
            approved[rid] = {"status": "BLOCKED", "reason": str(exc)}
    for rid in roles:
        if rid not in approved:
            approved[rid] = {"status": "BLOCKED", "reason": "no selected and licensed voice for role"}
    return {
        "schema_version": 1,
        "project_id": project["project_id"],
        "release_use": project["release_use"],
        "auditions": results,
        "selections": approved,
        "casting_pass": all(x["status"] == "VOICE_APPROVED" for x in approved.values())
        and all(any(
            a["candidate_id"] == cid and a.get("listened") is True
            for a in project["auditions"]
        ) for cid in (s["candidate_id"] for s in approved.values())),
        "scope": "WAV integrity, manually recorded audition scores and rights/approval evidence structure; not actual acoustic quality or legal sufficiency",
    }


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init").add_argument("--out", type=Path, required=True)
    for cmd in ("lint", "verify"):
        p = sub.add_parser(cmd)
        p.add_argument("--project", type=Path, required=True)
        if cmd == "verify":
            p.add_argument("--report", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            if args.out.exists():
                raise ValueError("casting folder exists; refusing overwrite")
            args.out.mkdir(parents=True)
            (args.out / "voice-casting.json").write_text(
                json.dumps(original_project(), ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            print("VOICE CAST PLAN PASS: 2 role auditions, 4 documented candidates; no audio approval yet")
        else:
            project = json.loads(args.project.read_text(encoding="utf-8"))
            lint(project)
            if args.command == "lint":
                print("VOICE CAST LINT PASS: catalog IDs, role locales, comparison scripts and evidence states")
            else:
                verdict = review(project, args.project.parent)
                if args.report:
                    if args.report.exists():
                        raise ValueError("QA output exists; refusing overwrite")
                    args.report.parent.mkdir(parents=True, exist_ok=True)
                    args.report.write_text(json.dumps(verdict, ensure_ascii=False, indent=2) + "\n")
                print("VOICE CAST", "PASS" if verdict["casting_pass"] else "BLOCKED",
                      "roles", verdict["selections"], "auditions", verdict["auditions"])
                return 0 if verdict["casting_pass"] else 1
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print("VOICE CAST FAIL:", exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
