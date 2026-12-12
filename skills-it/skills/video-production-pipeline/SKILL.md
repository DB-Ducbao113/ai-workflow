---
name: video-production-pipeline
description: Run an end-to-end cinematic, animation, branded video or short-film production workflow with script and shot approvals, versioned assets, storyboard, timed animatic, source capture/animation, editorial, sound, color, captions, frame-accurate export and independent QA. Use when asked to make a complete video, build a reusable video pipeline, or audit why a film's output is unfinished.
---

> Agent Company OS: this is a specialist owned by `ui-ux-design` (Gate 3). Root Orchestrator, user approval, implementation and independent QA gates remain authoritative. This is a production recipe and a small runnable reference smoke, not an independent workflow controller, a video generation model or a substitute for filmmaking judgment.

# End-to-end video production

The master artifact is **the approved frame-counted shot/edit plan**, not a pile of separately generated clips. All downstream audio cues, camera shots, visuals, SRT captions and cut points derive from stable shot IDs and a declared FPS. Never approve final output based only on a finished MP4 container or a synthetic demonstration. See [process and quality gates](references/production-playbook.md), [project and evidence contract](references/project-contract.md), and [independent sources](references/research-sources.md).

## Production stages and gates

1. **Brief and rights** — objective, audience, format, runtime, source references, explicit asset/music/voice rights, distribution target, accessibility and intended approval owners. Save a versioned treatment with acceptance criteria; distinguish actual client approval from internally invented demo assumptions.
2. **Story architecture, writing and voice casting** — logline, beat sheet, screenplay/VO/dialogue, factual checks, scene arcs and character/style bible. For claims or dialogue, verify provenance, naming, tone, pronunciation and continuity. When VO/dialogue exists, invoke [voice-casting-direction](../voice-casting-direction/SKILL.md) early: audition actual candidate audio, select by character/scene fit, verify distribution rights and voice-owner consent where applicable, and get a recorded decision. A provider name or AAC stream is not voice approval.
3. **Direction and shot design** — use shot-director, director-performance and direct-video: screen direction, 180-degree rule, blocking, lens, motivated camera movement, framing, fps and shot runtime. Every beat has at least one explicit shot and sound intent.
4. **Storyboard and cheap animatic** — create one *visible* board per shot with shot ID; assemble to a timed animatic, first with placeholders, then rough sound. Review cuts, legibility, action feasibility, rhythm and shot continuity. **Creative approval gate:** the user sees a concrete sample; record approved or rejected aspects before costly production.
5. **Previs and assets** — for 3D use blender-previs-storyboard/3d-cinematic-production; for 2D use fframes or motion software; for live footage schedule capture; for generated video lock prompts/seeds/model permissions and review every take. Track source ownership, look/colorspace, versions and alt takes.
6. **Shot production** — render/capture shot-by-shot; check actual motion (not moving captions on static frames), action, hands/props, physics, eyelines, character identity, compositing layers and source resolution before accepting a take. Retain rejects and diagnosis.
7. **Assembly and picture edit** — assemble ordered selected shots at the approved timebase; establish pace, J/L cuts and transitions only when motivated; keep handles, picture-lock revision, cut points, EDL/OTIO export where supported. Do not mix incompatible framerates by relabeling timestamps.
8. **Sound editorial and mix** — recorded approved VO/dialogue (including locked speaker/voice ID, model/version, audition hash and glossary), room tone, Foley/SFX, music licenses, speech intelligibility, cue sheet and ducking. Listen to **actual decoded sound**; measure integrated loudness and true peak to the *target delivery contract*, not a universal default. EBU R128 broadcast -23 LUFS is not automatically a web target. A voice or script change triggers new duration, caption and lip/gesture synchronization checks.
9. **Color, graphics and accessibility** — source color management and look transform (Rec.709 for SDR when appropriate, ACES/OCIO when configured), grade shot matching, title/safe-zone checks, verified captions, transcripts and audio description if required.
10. **Master and independent QA** — export requested master and distribution encodes separately; ffprobe video/audio streams and exact frames/duration; inspect frames at start/end and around each cut; measure freeze/black frames and audio peaks; review actual video at normal speed with sound on representative devices. Record FAIL/BLOCKED/NOT_RUN honestly; all blocking issues need a rerender/review.
11. **Deliver, approve and archive** — approval of the *actual export*, source versions, project/timeline, associated captions, licenses, thumbnails, checksum, QA report and resumable project checkpoint. Do not merge or publish without existing release authority.

## Runnable reference demonstration

The source-only skill includes [scripts/video_pipeline.py](scripts/video_pipeline.py) (Python stdlib + Pillow + FFmpeg and ffprobe). It makes a **wholly original six-second 2D motion-graphics demonstration**, including real frame-by-frame motion, an original synthesized stereo WAV track, timed SRT, MP4 encode, stream checks, shot-specific motion comparisons, contact-sheet images and QA JSON:

    python3 scripts/video_pipeline.py demo --out /tmp/aco-film-demo
    python3 scripts/video_pipeline.py validate --project /tmp/aco-film-demo/project.json
    python3 scripts/video_pipeline.py render --project /tmp/aco-film-demo/project.json --out /tmp/aco-film-render
    python3 scripts/video_pipeline.py verify --project /tmp/aco-film-demo/project.json --video /tmp/aco-film-render/review.mp4 --out /tmp/aco-film-render/qa

The demo asserts **technical capabilities only**: a video and soundtrack genuinely rendered, stable frame counts/timeline, measurable animated frames, decoded audio, captions and export metadata. It has **no spoken dialogue**, no photoreal performance, no licensed music and no finished studio grade. For real production feed the same stable shot IDs through your NLE/fframes/Blender/AI footage sources and follow the full human QA gates.

## Reporting and fail-closed constraints

- Distinguish **script approval**, **look approval**, **voice casting approval**, **storyboard approval**, **picture lock**, **mix approval** and **final user acceptance**. A previous approval of composition does not approve later camera animation or sound. Without a real audition + consent/license + owner signoff, voiced video remains BLOCKED even if all technical streams decode.
- When requirements cannot be executed (no voice assets, no rights, no video renderer, no captions or no playback), report them as BLOCKED/NOT_RUN, not PASS. A final video task is not complete solely because a technical smoke succeeds.
- For every task, follow the core Task Closeout Contract: plan complete YES/NO, per-part statuses and evidence, exact stop reason, and the next owner/user action. Preserve a resumable checkpoint with selected sources, untested stages and the last validated cut.
