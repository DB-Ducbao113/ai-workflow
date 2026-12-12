# Source review — video production workflow (2026-12-12)

Original Agent Company OS synthesis. References are public production standards/documentation, not copied source code or installed software. Accessed and cross-checked 2026-12-12.

| Source | URL | Grounded use |
| --- | --- | --- |
| Adobe Video Production | https://www.adobe.com/creativecloud/video/production.html | Preproduction brief, script, storyboard/shotlist, production, editorial post. |
| Blender Studio — Storyboard | https://studio.blender.org/tools/pipeline-overview/pre-production/storyboard | Storyboards visualize director decisions and precede previs. |
| Blender Studio — Editorial | https://studio.blender.org/tools/pipeline-overview/pre-production/editorial | Story edit and animatic in VSE; edit timing and review H.264/AAC. |
| Blender Studio — Animation | https://studio.blender.org/tools/pipeline-overview/shot-production/animation | Shot-level animation relies on prepared rigs and approved shotfiles. |
| Blackmagic Design Resolve training | https://www.blackmagicdesign.com/products/davinciresolve/training | Project-based editorial, Fusion, Fairlight audio, color and delivery practices. |
| ASWF OpenTimelineIO | https://opentimelineio.readthedocs.io/en/latest/ | Timeline interchange for cuts, durations and metadata; OTIO does not store actual video media. |
| ASWF OpenColorIO | https://opencolorio.readthedocs.io/en/latest/ | Asset color management across render, edit, VFX and output; source-space transformations require explicit configuration. |
| FFmpeg filters | https://ffmpeg.org/ffmpeg-filters.html | Compositing, audio normalization, xfade/acrossfade, detection and processing filters. |
| FFprobe manual | https://ffmpeg.org/ffprobe.html | Machine-readable stream, codec, pixel format, frame rate and duration metadata. |
| EBU R128 | https://tech.ebu.ch/publications/r128 | **Broadcast-specific** loudness normalization recommendation -23 LUFS; not a blanket target for YouTube or client social content. |
| W3C WAI Captions | https://www.w3.org/WAI/media/av/captions/ | Accurate synchronized captions for accessible prerecorded video with audio. |
| W3C Planning AV | https://www.w3.org/WAI/media/av/planning/ | Plan captions, transcript and audio description *before* production. |
| YouTube Upload Recommendations | https://support.google.com/youtube/answer/1722171 | Platform-specific MP4/video and audio codec, native FPS, sample rate and SDR color recommendations. Check current requirements on actual delivery. |

## Findings and limitations

- **Workflow correctness** and **creative quality** are independent. Shot-count, clip duration, ffprobe compliance and a file on disk do not prove good acting, camera grammar, sound dynamics, story clarity, seamless edits or actual final-frame accuracy.
- Picture lock precedes the definitive mix, VFX and color conform but **is not necessarily irreversible**: any reopened cut invalidates downstream timing, captions, sound cue sync and some shot-color matching. Regenerate those artifacts and QA every affected boundary.
- Multiple delivery standards apply to different media: HDR/ACES requirements differ from simple SDR web H.264; a client-specific broadcast delivery specification outranks a generic social export preset. Preserve the original timebase, color transforms and production master; do not overwrite it with a compressed review MP4.
- **Asset provenance** is a hard dependency. Music licensing, voice consent, footage rights, characters, likeness and generated-content disclosure cannot be inferred from an AI prompt or successful codec conversion.
- Small executable reference: the bundled sample's original computer-drawn frames and synthesized music. Actual video shoots, character animation, diffusion model generation, DAW mastering, NLE color grading and caption correctness on real human speech all require separate toolchains/inputs and independent approval.
