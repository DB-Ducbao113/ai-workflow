#!/usr/bin/env python3
"""Smoke-test the pinned Scrolltide screenshot helper using a local fixture site.

Real browser screenshots are produced by Playwright and validated here. This
checks tooling, not the aesthetic quality of a user's finished website.
"""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

VERIFY = Path(__file__).resolve().parents[1] / "verify-ui-evidence.py"
SPEC = importlib.util.spec_from_file_location("ui_evidence", VERIFY)
ui = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ui)

HTML = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Scrolltide checkpoint test</title>
<style>
html,body{margin:0;background:#101822;color:#fff;font-family:system-ui,sans-serif;overflow-x:hidden}
section{box-sizing:border-box;min-height:100vh;display:grid;place-items:center;padding:3rem}
h1,h2{font-size:clamp(2rem,7vw,6rem);max-width:12ch;margin:0;text-align:center}
.one{background:#122434}.two{background:#32304b}.three{background:#253b45}
.four{background:#3f2b38}.five{background:#183d31}
.path{width:min(75vw,700px);height:180px}
.path path{stroke:#e8b6a0;stroke-width:10;fill:none;stroke-linecap:round;stroke-dasharray:900;stroke-dashoffset:900}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;transition:none!important}.path path{stroke-dashoffset:0}}
</style></head><body>
<section class="one"><h1>Scroll checkpoint zero</h1></section>
<section class="two"><h2>Layered parallax</h2></section>
<section class="three"><div><h2>Drawing a path</h2><svg class="path" viewBox="0 0 800 180">
<path id="journey" d="M20 130 Q200 -90 400 100 T780 65"/></svg></div></section>
<section class="four"><h2>Horizontal reel</h2></section>
<section class="five"><h2>Verified bottom checkpoint</h2></section>
<script>
const line = document.getElementById('journey');
function syncPath(){const y=window.scrollY/(document.documentElement.scrollHeight-innerHeight);line.style.strokeDashoffset=String(900*(1-y))}
addEventListener('scroll',syncPath,{passive:true});syncPath();
</script></body></html>
'''


def create(destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=False)
    (destination / "index.html").write_text(HTML, encoding="utf-8")
    print(f"SCROLLTIDE FIXTURE PASS: {destination}/index.html")


def verify(shots: Path) -> None:
    report = json.loads((shots / "report.json").read_text())
    if not all(v in report.get("views", {}) for v in ("desktop", "mobile", "reduced")):
        raise ValueError("missing desktop/mobile/reduced-motion browser runs")
    for name in ("desktop", "mobile"):
        section = report["views"][name]
        for issue in ("pageErrors", "consoleErrors", "httpErrors", "failedRequests", "brokenImages"):
            if section.get(issue):
                raise ValueError(f"{name} has {issue}: {section[issue]}")
        if section["sideways"]["sideways"]:
            raise ValueError(f"{name}: horizontal overflow")
        found = {x.get("stop") for x in section["shots"] if x.get("reached", True)}
        if not {"0%", "25%", "50%", "75%", "100%"} <= found:
            raise ValueError(f"{name}: missing real scroll checkpoints ({found})")
        expected_width = 1440 if name == "desktop" else 390
        hashes = set()
        for shot in section["shots"]:
            file = Path(shot["file"])
            if not file.resolve().is_relative_to(shots.resolve()):
                raise ValueError("screenshot path escaped evidence folder")
            width, height = ui.png_dimensions(file)
            if width != expected_width or height != (900 if name == "desktop" else 844):
                raise ValueError(f"incorrect {name} screenshot: {width}x{height}")
            hashes.add(hashlib.sha256(file.read_bytes()).hexdigest())
        if len(hashes) < 2:
            raise ValueError(f"{name}: scroll screenshots all identical")
    print("SCROLLTIDE BROWSER PASS: desktop + phone, 5 real checkpoints each, reduced-motion capture, valid PNGs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("create").add_argument("--dest", type=Path, required=True)
    sub.add_parser("verify").add_argument("--shots", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.action == "create":
            create(args.dest)
        else:
            verify(args.shots)
    except (OSError, ValueError, KeyError) as exc:
        print(f"SCROLLTIDE BROWSER FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
