---
name: storyboard-animatic
description: Turn a timed shot list into visible storyboard frames, a shot contact sheet and an animatic plan or MP4 for director/editor review; audit shot order, cut timing, safe areas, text readability and sound intents before final production.
---

> Agent Company OS: this is a specialist owned by `ui-ux-design` (Gate 3). It supplements `direct-video` and `fframes-video`; the core creative/QA gates govern approvals. A schematic animatic is never represented as a final film.

# Storyboard and animatic — approve the inexpensive edit first

Adapted from the MIT-licensed [ANVEAI/motion-pack storyboard module](https://github.com/ANVEAI/motion-pack/tree/main/storyboard) at commit `33f36b3f1a3c69a12352cf2a55e29b446cfeb991`. Review [original guide](references/upstream-storyboard.md) and [source/licensing](references/SOURCE.md). This pack **does not vendor the complete 168-MB-scale production suite, audio libraries or templates**. Use the separate pinned upstream source only when a compatible local runtime is needed.

## Deliverables

1. Convert approved beats/shot list into explicit `shotlist.json` with ID, purpose, duration/FPS, framing, direction, title/voice text, source image and transition/cut cue. Do not imply a panel is a real composition when only a diagram was generated. Preserve continuity and original asset rights.
2. Use the pinned ANVEAI `storyboard/board.py` against the current project's compatible `story-script` and `frame-design` inputs, or the inspected source examples. In a project-local checkout with Python Pillow, NumPy, SoundFile, SciPy, Numba, Node.js and the upstream `music/` and `sfx/` modules (required even for `--no-animatic` because the CLI builds an audio plan), plus FFmpeg for actual MP4 export:

   ```sh
   python3 storyboard/board.py skills/story-script/assets/shotlist.example.json \
     --design skills/frame-design/assets/design.example.json \
     --out storyboard-out --no-animatic --no-pdf
   ```

   First render and inspect actual panels, `storyboard.png`, `storyboard.html` and `report.json`. The script may require upstream font assets and its shot-list linter; don't replace failure with an unreported `--allow-lint`. See [original guide](references/upstream-storyboard.md).
3. For an animatic, provision the upstream music/mixer and SFX modules and FFmpeg explicitly, then render `animatic.mp4` and `animatic.plan.json`. No automatically downloaded or invented sound: missing SFX inputs must be documented as intent-only. Validate exact shot boundaries, track duration and presence of actual audio with `ffprobe` and an audio playback review. Do not claim that a source-only skill install means the audio runtime is ready.
4. View every storyboard panel and cut in order. Check text readability, subtitles/safe zones, props and poses, camera continuity, blank frames, eye lines, editing rhythm and whether sound actually reinforces the beat. Maintain approved/rejected/revised shot states. Screenshot/contact-sheet checks do not prove motion without an exported video.

**Required handoff:** approved shot IDs and image sources, storyboard sheet, animatic if rendered, timecoded cut list, file hashes, visual/audio review notes, unresolved defects and a `PASS / FAIL / BLOCKED / NOT_RUN` matrix. Do not gate-approve content from schematic previews alone.
