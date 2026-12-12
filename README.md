# agent-skills-design-media — source-only skill branch

**Purpose:** Video scripts, shot direction, storyboards, frame-based code animation, real 2D imagery, sound and edit review.

## Included skills

- [`direct-video`](skills-it/skills/direct-video/SKILL.md) — owner `ui-ux-design`, Gate 3
- [`fframes-video`](skills-it/skills/fframes-video/SKILL.md) — owner `ui-ux-design`, Gate 3: programmable Rust/SVG video and audio production

Start with `direct-video` for narrative and shot approval; route to `fframes-video` only when the project needs frame-accurate code-rendered video. Fframes requires a separately installed Rust/Cargo and FFmpeg toolchain; the pack provides verified source guidance and five MIT-licensed upstream references, not the complete runtime. See [source provenance](skills-it/skills/fframes-video/references/SOURCE.md). Core test cases and release gates are mandatory despite differing upstream shortcuts.

These are source snapshots for Agent Company OS, not a separate
Orchestrator or a QA-approved release. Publishing a Git branch does
not establish production readiness.

Import into a compatible core checkout, preserving original skill
IDs, owners and Gates. Verify the assembled registry, policy links,
scripts and tests. Relative links to core AGENTS.md / workflow can
be unresolved here by design. `pack.json` pins each exported file's
SHA-256 hash. The core remains the only workflow authority. A Git
branch is not an automatically loaded skill module.

## Film production direction pack

- [Shot Director](skills-it/skills/shot-director/SKILL.md): executable camera, shot and lens grammar; licensed AustinZ21 references.
- [Storyboard / Animatic](skills-it/skills/storyboard-animatic/SKILL.md): screenplay-to-board panels and timed edit checks based on pinned ANVEAI instructions; the large external renderer is NOT bundled automatically.
- [Director Performance](skills-it/skills/director-performance/SKILL.md): implemented DenisHumen scene breakdown and performance notes for actors, animation and voice-over.
- [Film Postproduction](skills-it/skills/film-postproduction/SKILL.md): editing, sound, grading and export review contract. The upstream DenisHumen editing/audio/color material is marked PLANNED, not presented as already operational software.

Each specialist remains governed by the canonical `direct-video` and Gate 3, with independent QA for any delivered video. Review storyboard contact sheets and real animatics before approval.

## Reproducible full video production

Install [Video Production Pipeline](skills-it/skills/video-production-pipeline/SKILL.md) for a complete direct-to-delivery production contract: approved script/shot list, real storyboard and animatic, scene source and rights, camera/actor/motion review, picture lock, audio/color/captions, export metadata, independent QA and archive.

The bundled [reference CLI](skills-it/skills/video-production-pipeline/scripts/video_pipeline.py) creates and verifies an original six-second motion video with actual animated frames, synthetic stereo score and SRT. It needs Python/Pillow and an available FFmpeg with libx264/AAC plus ffprobe for rendering/verification. This small technical reference is not a substitute for a camera shoot, human acting, character rig, graded master or user acceptance of a film.

## Voice casting and voice-over quality

- [Voice Casting Direction](skills-it/skills/voice-casting-direction/SKILL.md) — research-driven voice shortlist for Vietnamese/English roles and local accents, a fixed audition script, sample WAV/sha256 validation, pronunciation and emotional-performance scoring, permission/consent verification and a mandatory owner approval record. The source catalog includes official FPT, Azure, Google and OpenAI voice IDs; Viettel/ElevenLabs are provider lookups whose dynamic IDs must not be guessed.
- The [voice casting verifier](skills-it/skills/voice-casting-direction/scripts/voice_cast.py) **intentionally fails** final casting approval when no audio has been listened to and licensed. A system TTS voice or unit-test sine tone does not establish creative quality, commercial use rights or a person's consent.
