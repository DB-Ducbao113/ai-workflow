# Film iteration postflight: turn failures into skill checks and clean the workspace

## Why this gate exists

NOVA-07 V3–V7 had several technically valid MP4 files which the owner
rejected. A valid H.264 frame count or zero-sample audio offset did not
mean the illustrations were well animated or the narration sounded natural.
Some transitions temporarily replaced incoming scenes with opaque dark
plates, and a more recent animation version was punished by a simplistic
pixel-change metric merely because it stopped vibrating continuously.

V8 repaired the observed issues and was checked in QuickTime. The owner
then requested deletion of rejected versions and later of the remaining
intermediate render caches. This creates two separate obligations:
**learning must persist** in the reusable skill, and **disposable assets
must not persist** after they are no longer needed.

## Postflight obligations after a material revision

1. **Retain the actual feedback and version identity.** Record the
   rejected/accepted scope, original defect, affected scene, timecode,
   checksum and evidence. Do not infer global approval from a partial
   comment such as an acceptable transition or a satisfactory draft.
2. **Derive a reproducible root cause.** Distinguish compositing, anatomy,
   camera motion, story, network semantics, sound, subtitles and model
   limitations. Compare consecutive *actual compressed output* frames,
   not solely the source render or a sample image.
3. **Change the smallest suitable skill.** Add a concise principle and
   acceptance check to the owning skill/reference; update or add at least
   one failure-shaped evaluation where repeat incidents are plausible.
   Avoid duplicating a long project history in every skill.
4. **Prove the new guard catches the old defect.** Exercise a negative
   control where practical. Verify the original failing case cannot
   silently pass, then run registry/skill integrity checks. A changed
   threshold alone is not a quality improvement.
5. **Separate mechanical and artistic status.** Codecs, hashes, sample
   alignment and player compatibility can pass while acting, voice,
   taste or clarity remain pending. Record both independently.
6. **Prepare a self-contained release bundle.** Keep exact source art,
   original audio/license notes, timeline, editable script, renderer,
   required tooling, finished video, captions, QA summary and manifest.
   Before cleaning, reproduce representative frames from a clean path.
7. **Delete only authorized project-owned temporary material.** Make an
   explicit allowlist of render frames, silent/intermediate encodes,
   extracted/decoded sample frames, throwaway previews, unused test
   audio and rejected drafts. First verify the *surviving* output and
   source bundle SHA-256/ZIP CRC. Do not delete original art, approved
   deliverables, source dependencies or another task's uncommitted edits.
8. **Leave a minimal receipt.** Record paths removed, exact bytes or
   labeled estimates, retained artifact checksum, bundle checksum,
   validation performed and unresolved creative review. Finally run a
   smoke render with only retained files. Never claim storage savings
   from an unexecuted cleanup or a dry-run calculation.

For the read-only archive preflight run
`python3 skills-it/skills/direct-video/scripts/verify_postflight.py
--movie <final.mp4> --bundle <sources.zip> --qa <QA.json>
--require-member <suffix-to-required-art>`.
This validates the source archive CRC and movie SHA, but it must not
be mistaken for a full video decoder, rig/art audit or a cleanup action.

## Specific V3–V8 lessons to retain

| Defect | Tested transferable rule |
| --- | --- |
| Camera or particles move but mascot remains a still | Require separate actor/body/device motion and a frozen-actor negative test. |
| More changed pixels was treated as more skilled motion | Compare action beats with idle rests; check isolated head/hand controls and visual anatomy. |
| Router/server graphics mismatch narration | Match illustrated device silhouettes and depict the correct logical state: local Wi-Fi can work while upstream Internet fails. |
| Diagonal wipe and dark blank scene | Match narrative subjects/actions across cuts; inspect ±12 actual cut frames and use correct RGBA compositing. |
| Character covered by equipment overlays | Explicitly review actor/card layer order, face visibility and captions at all key poses. |
| Voice sounded unnatural despite perfect AAC alignment | Playback/listen to full spoken phrases, Vietnamese tone/prosody, English network terms and background music; never use sample sync as a voice-quality verdict. |
| Rejected V3–V7 drafts consumed gigabytes | Preserve originals plus one independent current source bundle, verify before deletion, then remove only enumerated rejected versions and disposable caches. |

## Compact closure template

Keep one project-local `POSTFLIGHT.md` or cleanup JSON with:
revision + SHA, defect, cause, skill change, guard/test outcome,
source bundle CRC, deleted paths, saved bytes and creative-approval
state. Link from the skill; do not preserve every rendered PNG simply
to support a historical claim when a reproducible manifest suffices.
