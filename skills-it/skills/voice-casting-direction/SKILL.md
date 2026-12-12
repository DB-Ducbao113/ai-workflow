---
name: voice-casting-direction
description: Cast and direct appropriate Vietnamese or English narration, characters and voice-over for filmmaking and animation. Research verified TTS voices, compare regional accent and emotional delivery through actual auditions, control pronunciation and pacing, document usage rights and cloning consent, and block release until voice approval and audio QA.
---

> Agent Company OS: this is a specialist owned by `ui-ux-design` (Gate 3). This skill supplements direct-video, director-performance, storyboard-animatic, video-production-pipeline and postproduction, not the Orchestrator or release authority.

# Voice casting and direction — decide by audition, not model names

A good voice is **role-specific, language-correct, understandable, expressive and permitted for the actual distribution**. Source catalog IDs and gender/accent labels are not evidence that a voice *sounds* natural or fits the character. Read [provider catalog and research](references/SOURCE.md), [audition rubric](references/VOICE-AUDITION.md) and the data-only [catalog](references/voice-catalog.json) before any selection.

## The mandatory casting sequence

1. **Lock voice roles and language:** classify narrator, character, diegetic system voice, antagonist, childlike mascot, call-to-action, VO or dialogue. Define audience, locale `vi-VN` / `en-US` as applicable, requested Bắc/Trung/Nam accent (or unspecified), perceived age/timbre *without stereotyping*, delivery energy, breath/pauses and relationship to the scene. Preserve existing character/voice approval; do not assign another voice without a casting change request.
2. **Source candidates:** for Vietnamese, start with verified FPT IDs such as `lannhi` (female Southern), `banmai` (female Northern), `leminh` (male Northern), `myan` (female Central), and Azure `vi-VN-HoaiMyNeural` / `vi-VN-NamMinhNeural`. Also consider current Viettel, Google and ElevenLabs catalogs. For English, consider OpenAI `marin` / `cedar` *on a supported model*. Do not claim any one is "best" without its audio audition. Cross-reference current official voice names and usage rights at the time of each production; catalogs change.
3. **Casting script:** prepare the same 20–40-second *script excerpt* for each candidate in a role, including Vietnamese tones, natural emotional emphasis, a deliberate pause, technical terms/names (e.g. Wi-Fi, router, VLAN, GPS, DHCP) and a full scene-to-scene transition. Write a project-specific pronunciation dictionary. Fix the source text before comparing voices; use exact text and comparable speaking rates.
4. **Generate and compare actual takes:** record provider, model version, immutable voice ID, generation settings, language/accent, source line ID, output checksum and duration; save permitted comparison audio privately. Review by **listening**, not solely waveform, tone pitch statistics, provider marketing or TTS response success. Compare pronunciation, accent fidelity, breath/pause placement, naturalness, character consistency, conversational energy and how the voice sits under actual music. Re-record failing phrases, not just shift pitch for entire narration.
5. **Safety/rights:** verify the provider's actual commercial license for this project/plan and record evidence. The possession of a free preview does not prove paid advertising or redistribution rights. No cloning, mimicry or unauthorized voice conversion of any real person's identifiable voice. Require valid explicit speaker consent and provider-authorized workflow for permitted custom voices; provider-specific restrictions can be stricter (e.g. ElevenLabs does not allow cloning other people's voices directly through personal cloning even with consent).
6. **Choose only after review:** use the scorecard from [VOICE-AUDITION.md](references/VOICE-AUDITION.md). A candidate can be *shortlisted without audio*, but is **NOT_RUN** for performance. Actual casting PASS requires audition WAV, reviewer notes, scores, usage authorization, user approval and source continuity notes, then a properly mixed and synced line in the final edit. Re-do timing/captions/lip-sync when changing the locked voice or script.

## Reproducible local evidence gate

The source-only Python standard-library tool [scripts/voice_cast.py](scripts/voice_cast.py) generates a casting project and rejects invalid audio, unsupported role/voice IDs, unverifiable usage rights, a missing real review, low ratings and false approval claims:

    python3 scripts/voice_cast.py init --out /absolute/new/casting-dir
    python3 scripts/voice_cast.py lint --project /absolute/new/casting-dir/voice-casting.json
    python3 scripts/voice_cast.py verify --project /absolute/new/casting-dir/voice-casting.json

The initial template intentionally **fails final verification**: there are no generated samples or license approvals. Enter WAV samples, file hashes and factual review in the project file only after genuine audition. The verifier checks evidence **structure**; it cannot prove that a reviewer listened, that a third-party license text is legally sufficient, or that the emotional reading suits a particular movie. Gate 3/7 still require independent listening and the film owner's actual choice.

## Handoff

Deliver a voice bible per role (voice ID, accent, performance direction, pacing, tempo, breath/pauses, terminology/pronunciation, line-to-shot IDs), a comparable audition matrix, approved usage/consent record, source/stem files, actual subtitle timings, and a PASS/FAIL/BLOCKED/NOT_RUN matrix. Do not claim "voice done" merely because the MP4 has an AAC stream.
