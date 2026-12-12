---
name: shot-director
description: Convert a film brief into camera-executable shot design with framing, lens, blocking, screen direction, sealed motion, rhythm and editor-ready shot lists; critique generated takes shot-by-shot. Use after story intent is approved and before 3D previs, video prompting or animation.
---

> Agent Company OS: this is a specialist owned by `ui-ux-design` (Gate 3). Canonical `direct-video`, approved creative intent, root `AGENTS.md`, and independent QA retain authority. This does not introduce a separate film orchestrator.

# Shot Director — camera language and shot intent

Adapted from [AustinZ21/cinematic-skills](https://github.com/AustinZ21/cinematic-skills) `shot-director`, pinned to commit `0e5b3fe575740cd022d9ffdec7b7568684c885a5` and MIT licensed. See [provenance](references/SOURCE.md), the [original skill](references/upstream-SKILL.md) and [camera moves](references/moves.md).

1. Read approved treatment and story beats; establish aspect ratio, total runtime, soundtrack BPM if supplied, continuity axes and the main emotion or fact per beat. Do not invent new product requirements, characters or plot when the user has locked them.
2. Produce one row per shot: ID, timecode, narrative purpose, subject and action, shot size, camera position/height, focal length, focus, screen direction, movement with start/end/speed/hold, duration, sound/cut cue and asset source. Use [shot foundations](references/foundations.md) and [time and space](references/time-and-space.md).
3. Choose motivated movement using the [22-move vocabulary](references/moves.md), [decision table](references/cheat-sheets.md), [execution syntax](references/instructions.md), and [templates](references/templates.md). Confirm pan versus truck, zoom versus dolly, optical versus physical parallax. Prefer static framing when movement does not communicate an action or change.
4. Preserve the 180-degree line, screen direction, character geography, lens intent and shot-to-shot readability. Avoid mismatched camera movements or contradictory directions when translating the same plan to Blender, a video generator or fframes.
5. Review candidate takes using [shot review](references/review.md): compare actual frames to camera specs, test source and end positions, identify jump cuts and disconnected subject movement, record fix notes with shot IDs and exact timecodes. For depth-based 2.5D motion also consult [depth-renderer](references/depth-renderer.md).

**Acceptance:** every beat appears exactly once in the approved sequence, each camera move states observable start/end behavior and a reason, total planned timing fits the budget, and all shots have a verifiable source/asset and handoff. A complete text shot list is **not** a rendered video or proof of motion quality; pass it to `blender-previs-storyboard` or `storyboard-animatic` and inspect actual renders before claiming production readiness.
