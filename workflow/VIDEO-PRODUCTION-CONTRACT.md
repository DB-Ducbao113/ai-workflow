# Video production contract across canonical gates

Video creation is Deep Work when it contains multi-shot creative decisions,
animation, a soundtrack, an approval cycle or iterative visual QA. The role
chain and [DEEP-WORK-PROTOCOL.md](DEEP-WORK-PROTOCOL.md) remain authoritative.
The optional video-production-pipeline specialist lives in the pinned
packs/design-media branch. Install it before asking an agent to execute its
scripts; source-pack registration is not an FFmpeg installation.

## Required order and acceptance evidence

| Handoff | Canonical owner | Required outcome |
| --- | --- | --- |
| Brief, rights, target | Intake / Business Analyst | Purpose, audience, platform aspect/FPS, runtime, production format, budget, original/license rights and approval authority. |
| Story and design | UI/UX creative | User-approved script/beat map, character/look/voice bible and a first visible design demo; no silently invented assets. |
| Voice casting / auditions (when spoken audio exists) | UI/UX / voice-casting-direction | Identical script snippets per role, regional/language pronunciation and expressivity comparisons, actual voice WAV previews, verified commercial/other usage scope and consent for lawful custom voices, listened scorecard, user-approved voice ID/model/settings. Missing voice approval BLOCKS publication. |
| Camera, shot list, boards | UI/UX, shot-director | Every beat covered by stable shot IDs, lens/action/camera/eyelines, frame durations, safe zones and a real viewed storyboard contact sheet. |
| Timed animatic | UI/UX, storyboard-animatic | Actual timeline video and rough sound if within scope; all cuts, label times and motion reviewed, user-approved creative direction. |
| Assets and shot production | Developer / selected specialists | Original or licensed assets, shot-by-shot versions, generated/filmed/3D media actually rendered and playback-checked. |
| Picture editing and lock | UI/UX, integration | Selected take IDs, no missing/gapped frame IDs, stable editorial timing, reference cut and recorded picture-lock revision. |
| Sound, captions, color | Specialists + QA | Approved voice takes/stems actually decoded and listened to (not just waveforms), matched shot color from declared source transform, verified subtitles/transcript (and audio description if required), appropriate delivery-level loudness and peak checks. |
| Delivery and independent QA | QA / Release | Watch exact final export at normal playback with sound, verify frame counts and ffprobe stream metadata, inspect starts/ends/cut boundaries, rights, accessibility and target platform settings. |
| Archive and closeout | Orchestrator | Approved delivery SHA, project sources, shot/edit records, QA and resumable checkpoint, four-part final report. |

**Approval is not transitive.** A storyboard accepted for framing does not
approve motion, sound, acting or the finished video. Reopening a picture-locked
edit or changing an approved voice/VO script invalidates affected timing,
lip/gesture cues, grade where shot references moved, sound cues and captions,
requiring targeted reconform and re-review.

## Measurable video smoke

The optional [video-production-pipeline pack](../packs/CATALOG.json)
ships an original short video demonstration. It validates a 144-frame timeline,
rights metadata, real generated motion, synthetic stereo sound, H.264/AAC,
48-kHz, timecoded SRT and the decoded MP4 against the planned frame positions.
The CI job runs on a disposable Linux runner with its own FFmpeg.

The smoke proves technical handoffs, not narrative quality, actor performance,
subtitle transcription, professional mixing or final user approval. Required
but unexecuted production checks remain BLOCKED/NOT_RUN in the final report;
their absence never becomes a general video PASS.

The optional voice-casting-direction specialist adds a distinct **human-audition**
gate. A system TTS sample may pass WAV integrity checks yet fail emotional
delivery or project licensing. For a film with speech, never apply a green
film reference smoke result as evidence that real narrator/character voices
are properly cast, consented and fully approved.
