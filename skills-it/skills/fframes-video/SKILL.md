---
name: fframes-video
description: Build and verify code-driven videos using fframes (Rust scenes, SVG animation, audio, real footage and FFmpeg exports). Use when a scoped video, motion graphic, visual explainer, title sequence or YouTube clip needs programmable timing, 2D photographic assets, precise frame-to-audio sync and inspectable render evidence; supplement the Direct Video specialist without replacing creative direction or independent QA.
---

> Agent Company OS: this is a specialist owned by `ui-ux-design` (Gate 3). It complements, but never overrides, `direct-video`, core [AGENTS.md](../../../AGENTS.md) and [UNIFIED-SKILLS.md](../../../workflow/UNIFIED-SKILLS.md). The Orchestrator owns routing and closure; this specialist does not grant release permission or bypass a required gate.

# fframes — programmable video production

This is an Agent Company OS adaptation of the official [fframes-video skill](https://github.com/dmtrKovalenko/fframes/tree/main/skills/fframes-video), not a fork of the rendering engine. The upstream code and reference documents are MIT-licensed; read [source and licensing](references/SOURCE.md). The full upstream references are preserved within this pack: [design](references/design.md), [API](references/api.md), [audio](references/audio.md), [captions](references/captions.md) and [3D](references/3d.md). Use the upstream descriptions as technical source material; where they differ from the core OS policy, core requirements win.

## Scope and route

- First load `direct-video` for approved script, storyboard, shot list, character/prop continuity, real-image sourcing, and the voice/audio plan. Route fframes specifically for creating or modifying code-based video frames and exports. Use image-based 2D motion when requested; **never replace required real device or location photography with generic 3D mockups**. Only invoke 3D when the user specifically requests 3D.
- Before implementation, pin format/aspect ratio, rational FPS, duration, key frames, audio sources, subtitle wording and export target. Use authentic source files for identifiable hardware, footage and logos; do not fabricate objects or claim images depict real products without evidence. Respect rights, attribution and privacy before bundling the media.
- When music or voice is supplied, annotate scene boundaries and animation cues against timecode and actual samples, not guessed frame counts. Establish sync tolerances in the task's spec; do not hide or invent a soundtrack. Define a shot list with expected media, speaking intervals, transitions, foley/SFX and viewer-visible states.

## Implementation

1. Confirm local prerequisites before trying to compile: Rust/Cargo, supported FFmpeg binaries/libraries, rendering backend and any project-specific fonts, assets and license permissions. The upstream skill describes platform packages but its unpinned `curl | bash`, automatic reinstall/update, `sudo` and global modifications are **not permitted without separate authorization and review**. Prefer a reviewed, pinned framework release and a project-local reproducible Cargo lockfile. Do not install arbitrary downloaded code merely by reading this skill.
2. Implement native Rust scene modules using `fframes` and its `svgr!` scene graph, with semantic names for sequences and assets. See [API](references/api.md) and [design](references/design.md). The video source is the Rust project plus its `media/` assets. Reuse actual 2D photos, drawings or clips where required. Prefer keyframed transforms and masks over abrupt position switches; transitions and effects must be motivated by the subject.
3. Build a timed `AudioMap` for voice, music and sound effects. Align spoken nouns/verbs to corresponding visual appearances, physical actions to SFX events, and captions to actual speech. Review measured levels, true peak and silent spans; see [audio](references/audio.md) and [captions](references/captions.md). Avoid a slide show with static images or repetitive zoom/fade presets.
4. Produce intermediate evidence using the generated CLI commands described in upstream documentation: `timeline`, `inspect`, `frame`, `strip`, and `onion` as applicable. Inspect representative frames **and both sides of cuts**, not only a contact sheet. For a user-requested final video, render the MP4/WebM, run `ffprobe` and verify file presence, codec, dimensions, FPS, stream durations and audio.

## Required acceptance evidence

- Match the approved story and sourced imagery, voice timing, motion direction, typography, responsive framing and intended platform. Every key factual visual (for example, a router) must be the correct authentic asset or explicitly labeled an illustration.
- Confirm no missing/blank frames, cropped labels, missing fonts, broken media links, unintended hard cuts or audio discontinuities. Inspect first/last frames of each shot and take additional samples around the fastest action or transition.
- Preserve tests and independent quality review required by the **core QA gate**, even if an upstream instruction says to avoid tests. Video-specific `inspect`, native preview and frame checks are valuable but do not replace applicable tests, manual viewing or actual audio review. A render check without listening is not a sound-quality PASS.
- Record exact framework revision, Cargo lockfile or pinned dependencies, assets/provenance, commands/results, screenshots or strips, audio measurements, final artifact hash, and known limitations. A missing Rust/FFmpeg runtime means `NOT_RUN` or `BLOCKED`, never PASS.

## Handoff

Return the editable Rust project, media rights inventory, timecoded storyboard, per-shot evidence, reproducible render command, final export and independent review notes to the canonical `direct-video`/QA owners. Never publish or upload a video without the user's publication authorization.
