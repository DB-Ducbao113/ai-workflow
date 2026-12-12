# Voice audition and casting scorecard

**Core rule:** the best voice is determined by the scene, a reviewed audio excerpt and explicit permission for the release. The provider's demographic label is descriptive metadata, not proof of performance quality.

## Shortlist by scene (hypotheses, not audio-verified recommendations)

| Role / genre | First Vietnamese voices to audition | Direction and quality questions |
| --- | --- | --- |
| Friendly technical education / chibi character | FPT `lannhi` (Southern female), `banmai` (Northern female), Azure `vi-VN-HoaiMyNeural` (female) | Warm, approachable but not unnaturally childish; clear Wi-Fi, router, DHCP, VLAN and sentence-end tones. |
| Explanatory documentary or serious technical narration | FPT `leminh` (Northern male), Azure `vi-VN-NamMinhNeural` (male), Azure `vi-VN-Grant:MAI-Voice-2.1` (narrator style advertised) | Trustworthy/clear without forced radio announcer delivery; check measured and natural pauses. |
| Regional/character contrast | FPT `myan` (Central female), `giahuy` (Central male), `linhsan` (Southern female), Viettel local options | Dialect is chosen by the character/brief, not used as comic shorthand; inspect Vietnamese tones. |
| Long-form expressive storytelling | Azure `vi-VN-Harper:MAI-Voice-2.1` (audiobook style advertised); ElevenLabs Vietnamese multilingual voices; a contracted voice actor | Emotional range, consistency between paragraphs and pronunciation; model/provider availability and exact voice IDs must be recorded. |
| English cinematic trailer or character | OpenAI `marin`/`cedar` on a compatible supported TTS model; English-specific alternatives | Listen in English; do not assume their English-optimized voices perform as naturally in Vietnamese. |

**Never infer** Southern/Northern accent for Azure/Google voices from `vi-VN` alone; their official catalog primarily publishes locale, gender and model types. Accents must be tested by audition if required.

## Fixed multi-part audition

Use the *same lines* for every voice within a role, no quiet substitutions:

1. Calm narration / phonetic accuracy: “Hôm nay, chúng ta tìm hiểu vì sao mạng Wi-Fi đôi khi bị chậm. Router gửi dữ liệu đến thiết bị qua những bước nào?”
2. Technical name and acronym stress: “GPS, DHCP, VLAN và API không phải lúc nào cũng được đọc theo cùng một cách. Người nghe cần hiểu đúng từng khái niệm.”
3. Emotional and performance test: “Đèn tín hiệu vừa tắt. Cậu ấy nhìn quanh, dừng lại một nhịp… rồi quyết định thử lại.”
4. Ending/call-to-action: “Khi đã hiểu hệ thống, chúng ta sẽ biết cần kiểm tra điều gì trước tiên.”

Record approved pronunciations or respellings in a project glossary; original terms must remain accurate in actual screen text/subtitles. Keep an identical output loudness target for fair listening comparisons, with no processing that masks provider differences.

## Scoring (0–5, from listened audio only)

| Criterion | Weight | Failure examples |
| --- | ---: | --- |
| Vietnamese/English lexical and tone accuracy | 30% | Wrong tone, unnatural acronym, changed word or sentence meaning. |
| Naturalness and articulation | 25% | Robotic pitch loop, robotic stress, distorted consonants. |
| Character / scene performance | 20% | Inappropriate warmth, flat emotional beat or mismatched age/energy. |
| Pauses, timing and rhythm | 15% | Overly fast, no clause pause, unusable subtitle alignment. |
| Consistency of voice across clips | 10% | Tone/timbre changes, unstable loudness, unnatural pronunciation drift. |

Acceptance: weighted score **at least 4.0/5** and **tone accuracy at least 4/5**. High numerical scores never override a **fatal** error (mispronunciation affecting meaning, impersonation, missing usage permission, user disapproval, clearly synthetic sound against the brief, or insufficient audio evidence).

## Stage acceptance

- **CATALOG_ONLY:** documented voice names/locale/accent from sources. No generated audio, no result about fit.
- **AUDITION_RECORDED:** audio file, SHA-256 and duration verified; recording may still be incomprehensible or unlicensed.
- **AUDITION_REVIEWED:** actual listening notes and scorecard, pronunciation and continuity checked. An automated test cannot independently prove the reviewer listened.
- **VOICE_APPROVED:** exact selected voice/engine/model/terms, recorded user choice and rights for the specific release.
- **CUT_AUDIO_APPROVED:** regenerated final VO/SFX/stems mixed and *listened to* in the real video; captions, camera/gesture/lip cues and final timing rechecked.

At every stage preserve negative findings and the reason for rejection. Creating a WAV file alone cannot satisfy VOICE_APPROVED or CUT_AUDIO_APPROVED.
