---
name: blender-previs-storyboard
description: Convert an approved film beat list and shot table into testable Blender 3D previsualization with mannequin blocking, pinned cameras, focal lengths, shot markers, contact sheets and editable animatic evidence. Use for practical storyboarding, camera blocking and inspecting cuts before high-quality 3D rendering.
---

> Agent Company OS: this is a specialist owned by `developer` (Gate 5). It receives locked story and camera direction from `direct-video` / `shot-director`; it never introduces a second Orchestrator or changes locked scripts without authorization.

# Blender previs — see before final rendering

Adapted from Scenario's MIT-licensed [scenario-blender-previs-storyboard](https://github.com/scenario-labs/skills/tree/main/skills/dcc/blender/scenario-blender-previs-storyboard) pinned to commit `a0dcdb3e8fddec61804d28351c930729b98ea398`. The complete standalone `scripts/bx_previs.py` helper and the upstream technical references are included under MIT. See [provenance](references/SOURCE.md) and [upstream specification](references/upstream-SKILL.md).

## Procedure

1. Accept an approved, numbered beat list, shot IDs, subjects and physical dimensions. Specify FPS, aspect, planned durations, screen direction, continuity axis, sound plan and the reason for each lens/camera move.
2. Load the pinned `scripts/bx_previs.py` in a compatible Blender Python process. The helper supports scene setup, real-scale proxies, numbered `shot_list`, keyed poses, shot-bound cameras/markers, audit and Workbench frame renders. See [procedures](references/procedures.md) for module API and failure traps; do **not** auto-install Scenario's sibling skill packs.
3. Create a cheap theater/blocking pass before the cinematic cuts. Use consistent scale, eye height, shot side and keyframe interpolation. Choose static storyboards unless motion itself carries the information. Generate frame-specific shot renders and a contact sheet.
4. Run `P.audit` on active cameras, subject visibility, line side, screen direction, beat coverage, moved keys and missing shot intent. Then **open the actual contact sheet and the shot PNGs**, checking position, headroom, occlusions and clear subject actions. Read the [review rubric](references/critique.md).
5. When licensed tools and FFmpeg are available, export the timed animatic and independently check stream duration, frame sequence and playback against the shot list. A successful Blender `.blend` save or Workbench still alone is **not** a completed video animation.

## Acceptance evidence

- Actual Blender version, add-on requirements and upstream helper checksum.
- Shot/beat table with no gaps; one marker/camera per shot with tested lens and position.
- Workbench render PNGs, reviewed contact sheet, editable `.blend`, `audit` JSON and measured camera/subject information.
- If requested: real animatic MP4/audio and independent frame/audio reviews. If no viable encoder, report the animatic step BLOCKED rather than claiming a full cinematic PASS.

Validated smoke targets: Blender 5.3 import, two distinct 3D shots, camera markers, a clean `P.audit`, two saved stills and editable `.blend`. Individual complex features, 3D camera moves and full VSE animatic output still require per-project verification.
