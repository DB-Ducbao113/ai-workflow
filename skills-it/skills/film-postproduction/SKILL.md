---
name: film-postproduction
description: Organize editorial, shot continuity, subtitles, sound delivery and color-matching review after a storyboard/animatic or rough cut. Use to define repeatable cut decisions, export checks, mix/grade targets and defects with timecoded evidence; distinguish planning checklists from running render tools.
---

> Agent Company OS: this is a specialist owned by `ui-ux-design` (Gate 3). It supplements `direct-video` and `fframes-video`; release and QA decisions remain at the canonical gates.

# Film postproduction — inspect and finish the cut

An Agent Company OS workflow synthesized from existing `direct-video` quality rules and **planned topic checklists** in [DenisHumen/cinema-skills](https://github.com/DenisHumen/cinema-skills) at `cb163e2e4f806b8fd64faad5229dc71a7c08a6e1`. The upstream `editing/`, `color-grading/`, and `sound-and-voice/` directories currently contain README roadmaps headed **Planned skills**, not working engines. They are preserved as [editing roadmap](references/editing-roadmap.md), [color roadmap](references/color-roadmap.md) and [sound roadmap](references/sound-roadmap.md); attribution is in [SOURCE.md](references/SOURCE.md). Do **not** claim those planned commands or modules can be run.

1. Assemble the approved selection list, shot versions and editorial decision list with shot ID, in/out SMPTE timecodes, handles, transition and reason. Produce a reference cut using an available, reviewed NLE or FFmpeg workflow. Ensure the selected take and original media rights are documented.
2. Play the complete cut with sound at normal speed. Examine narrative clarity, pacing, jumps, match on action, screen direction, continuity, caption safe areas, white/black frames and excessive effects. Record each defect with exact frame or second, before/after comparison and priority.
3. Review audio as **actual decoded audio**: voice clarity, enunciation, room tone, intended SFX, music/VO ducking, missing cues, clipping, stereo balance, silence and target loudness if specified. Measure using a suitable true-peak/loudness tool and listen; metrics alone are not a performance review.
4. Review grading against a user-approved reference image/color workflow: source color spaces, exposure, white balance, shot-to-shot matching, skin tone, shadow/highlight clipping, banding and intended display transform. Never apply a broad LUT without source color management or claim a grade works solely from metadata.
5. Export a review and final file separately; check each with `ffprobe` for codec, size, frame rate, stream duration and audio. Compare sample frames on both sides of each cut and inspect the full exported playback before marking PASS.

**Acceptance:** complete timecoded editor notes and video/audio evidence, all blocking defects resolved, final export specs met, licenses/provenance recorded, and a truthful test matrix. If no NLE/FFmpeg or actual exported cut was available, the corresponding functional test is **BLOCKED/NOT_RUN**, never PASS. This skill is guidance with testable acceptance conditions, not a finished upstream edit/color/audio implementation.
