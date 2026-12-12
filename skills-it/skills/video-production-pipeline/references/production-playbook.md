# End-to-end video: ownership, deliverables, and gate checks

An **ordered handoff** with explicit proof is more useful than a list of unrelated AI tools. Keep a persistent project ID and immutable version per handoff. Never mark creative approval without the user's actual feedback.

| Phase | Owner expertise (optional specialist) | Artifact and acceptance evidence |
| --- | --- | --- |
| P0 Brief | Orchestrator, BA, Creative Director | Audience, platform, aspect, format/FPS, proposed duration, copyright/licensing, creative objective, acceptance checklist and budget; user-approved scope. |
| P1 Story | director-performance, direct-video | Approved script/treatment, character/voice/look bible, beat map, pronunciation/research proof and continuity notes. |
| P1b Voice casting | voice-casting-direction, director-performance | Identical audition script per candidate, actual recorded/played voice samples, correct language and local tones, fit/pauses scorecard, licensed usage/consent, approved voice ID and settings, voice glossary and scene timing. Do not select voices by catalog label alone. |
| P2 Shots | shot-director | Stable shot IDs, purpose, timecode/frame count, lens and camera move start/stop, blocking, eyelines, source and sound cue per beat. |
| P3 Boards | storyboard-animatic | Contact sheet, every shot panel, safe-zone and label timing; independently viewed images and scene-level feedback, user-approved direction. |
| P4 Timed animatic | storyboard-animatic, film editor | Watchable rough video plus music/VO temp track if required, timecode and frame-perfect cut list, audible cues, notes and explicit approval. |
| P5 Asset prep | 3D environment/character, illustrators, capture | Signed-off model sheets/assets, rights, format, source checksum, render/camera paths, versions, no unapproved third-party media. |
| P6 Shot execution | Blender/fframes/filming/video models | Individual timed clips, handles, reproducible render settings, versions, identity, valid subject motion and in-shot continuity checked on playback. |
| P7 Assembly | film-postproduction, editor | Assembly, selects, editorial decision list, approved reference cut, match-on-action, cut pacing and continuity notes. |
| P8 Picture lock | Director and user | Locked cut version and timing; changes invalidate downstream references and require reconform and re-review. |
| P9 Finish | Colorist, sound engineer, captioner | Mixed audio track/stems, source-space color conform, graphics/safe-zone check, timed captions, transcript/description where required. |
| P10 Export/QC | QA, release owner | Master and delivery MP4, actual frame count, codecs, sample rate, integrated LUFS and TP, full viewed playback, spot checks before/after each cut, QA + license ledger. |
| P11 Delivery/archive | Orchestrator/release | Approval of exact output checksum, project reproducibility, decision log, change list, delivery link and preservation/cleanup policy. |

## Four separate gates of approval

1. **Creative direction:** demo boards/look/character design, not the final motion.
2. **Animatic/edit:** shot order, cut rhythm, approximate soundtrack; not the final texture or performance.
3. **Picture lock:** exact cut map and duration. Reopened edit invalidates music, subtitles and grade-by-shot checks.
4. **Final master:** the export must be shown, heard and approved **in the delivered codec** with rights and publication controls.

Instruct the orchestrator to stop and checkpoint when a required user decision is unavailable; continue all preparatory work already authorized. Never publish/merge based only on a technical smoke.

## Objective QC matrix

- Structural: every script beat covered; shot IDs unique; no overlaps/gaps; FPS/raster/channel/sample spec; hashes and source provenance.
- Motion: physically visible changes within the frames of each moving shot; jitter, cuts, camera continuity, typography clipping and frame glitches.
- Narrative: readable subject/action, cause/effect, facial and prop continuity, screen direction, hold times, scene-to-scene emotional rhythm.
- Audio: decode, SFX sync, speech intelligibility, actual music playback, clicks/pops, stems balance, ducking, integrated loudness, true peak.
- Color: source-space transform, output metadata, black/white range, shot matching, hue/skin consistency, highlight clipping, unexpected banding.
- Captions: accurate words and language tags, timing, line length, safe zones and accessible delivery mechanism; no transcript guessed from audio metadata.
- Delivery: verify in a player, platform aspect/color, captions, correct thumbnail, target resolution/FPS and rights; store exact delivered checksum.

Use FAIL for a failed measured result, BLOCKED for a missing dependency, NOT_RUN when deliberately outside verified scope and PASS only for run evidence. Keep a concrete restart point per stage in STATUS.md.
