# Editing, reviewing, and delivering video

## Inspect the correct place in the film

1. Create a new review export. Record timeline version, shot/take IDs or files, in/out points, and defect markers. Compare user screenshots with frames from the exact version sent to them. If editing changes offsets, confirm old and new markers.
2. Compare full frames before, during, and after the defect, including adjacent shots. Check poses, props, screen direction, motion phase, mask traces, and lighting. For take replacement, compare identifiable frames inside the replacement to confirm the new take actually reached the timeline.
3. Play through both joins at normal speed with sound. Listen to complete lines, breaths, synchronized effects, ambience, and cuts. Check mono where useful for phase or missing dialogue. Transcripts locate lines; review audio by listening when available.
4. Inspect the exported file. Record source/delivery resolution, aspect ratio, frame rate, duration, and audio tracks. For upscaling disclose both resolutions. Report observed behavior, measurements, and user approval separately.
5. For an illustrated film, compare at least one frame per scene containing a character, real-world object, environmental prop or background against the same approved style reference. Reject photographic insertions into a chibi film unless a mixed-media treatment was explicitly approved. Check the original technical device's silhouette and function (for example router antennas/LAN ports versus server rack bays).
6. For synthetic narration, sample and review full lines at the beginning, middle and ending for natural pace, Vietnamese tone marks, numbers, English technical terms (Wi-Fi, router, DNS, Internet), prosody, clipped words and intelligibility above music. Do not infer voice quality from successful TTS API responses or zero-millisecond AAC alignment. If the replacement voice fails or cannot be listened to, mark speech quality unverified and do not approve publication.
7. For animated explainers, inspect early/middle/late keyframes **and play each full shot** with sound. Verify at least one meaningful motion aligned with the spoken concept in each shot: a device reacting, a Wi-Fi wave being transmitted, data following a correct network path, a fault indicator, a step completed, or the character performing. A progress bar, static cards, sparkles or a generic camera zoom do not alone pass motion quality. Inspect transitions and Foley trigger frames with a 0.25-second neighborhood, and ensure visual effects do not obscure labels, faces or Vietnamese captions. Follow [motion and soundtrack acceptance](motion-sound-acceptance.md).
8. **Required cut inspection:** inspect at least twelve frames before and after every scene boundary in the actual render, and replay those edits with sound. Detect blank/opaque incoming scenes, unrelated diagonal wipes, duplicate titles, cropped subjects or stutter. Use observed professional editing reference examples and the story's moving subject as acceptance evidence. Read [transition direction and cut inspection](transition-direction-and-cut-review.md).
9. **Postflight is part of delivery.** After significant owner feedback, record the defect, reusable skill rule and new negative/evaluation test. Before clearing scratch clips or deprecated versions, verify the finished MP4 hash and independent source bundle, save compact QA/receipt, then remove only explicit allowlisted temporary files. See [iteration learning and asset cleanup](iteration-learning-and-asset-cleanup.md). Treat a rejected movie differently from approved original character art.

## EP01 examples

- **Continuation.** An old archive and a user-approved 35-second edit existed. Locate the exact approved ID/file and inspect its locked final frame before continuing. A historical "approved version" label alone does not identify the current file.
- **Windmill repair at 2:28.** The reported defect was S04-B. One export changed blades at the F-G join while leaving 2:28 unchanged. The reusable check is to lock the source version/timecode, confirm the replacement region in the edit, then play across both joins. Read wide-framing requirements together with visual feedback.

## Extracting frames from local files

From the skill directory, run Python with FFmpeg/ffprobe on PATH:

```powershell
python scripts/review_frames.py review.mp4 --at 02:28.000 --context 2 --out review-0228
python scripts/review_frames.py review.mp4 --frame 3552 --context 2 --out review-frame-3552
python scripts/review_frames.py review.mp4 --span 02:27.500 02:29.000 --out review-lien-khung
```

`--at` selects the displayed frame by decoded timestamp relative to the first video frame. `--frame` uses a zero-based index in the first video stream, excluding cover art. Both flags may repeat. The tool saves full-frame PNGs and a manifest with SHA-256, frame index, original PTS, and relative timestamp. Convert timeline timecodes to file time where exports use offsets/custom timecode. Sequential decoding preserves correct indices/timestamps and suits clips or review exports.

`--span START END` extracts every displayed frame in the half-open interval `[START, END)`, including the frame displayed at START when it lies between timestamps. Enclose complete actions such as gripping, changing hands, moving a bag around the hip, touching a table, and releasing. Multiple spans and `--context` may add neighboring frames. PNGs support frame inspection; judge dialogue and smoothness through playback of the exported video with sound.

References: [ffprobe](https://ffmpeg.org/ffprobe.html) and [ffmpeg](https://ffmpeg.org/ffmpeg.html).
