# Cinematic scroll: story, implementation and verification

## When to load and who owns the work

Read for scroll storytelling, a pinned reveal, synchronized film/captions or a scroll-controlled scene. Ordinary forms, dashboards and text edits do not acquire cinematic effects. Identify audience, truthful subject, primary action, devices, stack and assets. Preserve project design, architecture and accessibility requirements. UI/UX owns the story/approved demo; Developer owns implementation; QA independently verifies it. This reference does not approve a demo, install an engine or certify a website.

## 1. Design the story before choosing effects

State a visual thesis and each scene's information. Select a useful reveal, process, journey or transformation; follow the brief and preserve the project's identity.

Hand off progress, subject/action, copy, focal point, text-safe area, media range, entry/hold/exit, mobile variant and fallback. Keep one idea per beat and practical detail in normal flow. End with a working action. Record missing facts instead of inventing testimonials, prices or successful submissions.

Illustrative story; timing is project-specific:

| Progress p | Story and media time | Text and layout decision |
| --- | --- | --- |
| 0–0.15 | Recognize the product; time 0 held | Product name in its real brand; clear subject silhouette |
| 0.15–0.35 | Move toward material detail; time 0→2 | Intro exits; reserve the next caption's safe region |
| 0.35–0.60 | Explain the material; time 2 held | One claim supported by evidence; readable hold |
| 0.60–0.85 | Show the finished use; time 2→4 | Transition toward the action; protect subject and copy |
| 0.85–1 | Resolve at time 4 | Visible, operable CTA; normal information follows |

For this table, piecewise linear knots are (0,0), (0.15,0), (0.35,2), (0.60,2), (0.85,4), (1,4). At p=0.45, media time is 2; at p=0.725 it is 3. Reversing to 0.45 restores time 2. Define text opacity/position as bounded functions of the same progress, with explicit entry, hold and exit intervals. Keep CTA visible at p=1. Test both sides of joins independently. Holds provide reading distance, not mandatory timed delays; tune against copy/viewport.

Use the existing demo checkpoint for the main scene/transition before detail production. Planning-only work delivers the table and checks with execution NOT_RUN.

## 2. Use one authoritative progress model

Define section start/end; clamp progress to [0,1]. For a sticky stage, a possible mapping is (scrollY − sectionTop)/(sectionHeight − stageHeight), with a safe zero-range result. Measure current geometry; identify scroll container and sticky containing block. Do not require a particular framework, single HTML file, fixed viewport height or smoothing constant.

Derive captions, camera, transforms and media target from that one progress. If smoothing is justified, use elapsed-time behavior, snap on initial/restored navigation and reduced-motion mode, and stop rendering when settled. Independent eased clocks must not drift apart. Jumps yield the correct scene; reverse restores it without accumulating side effects or replaying entry-only mutations.

Recompute after resize, orientation/DPR and font/media/layout changes; preserve logical scene/focus through reflow, restoration, anchors and browser navigation. Stop offscreen/background work where appropriate. On unmount, release listeners, observers, animation callbacks and owned renderer resources. Preserve native wheel/touch/keyboard scrolling.

## 3. Choose media from evidence and available resources

Compare static layers/SVG/CSS, ordinary or seeked video, a bounded image sequence, canvas and an existing live 3D scene. Choose against the approved visual target and measured constraints. A film is not editable real-time geometry. Video seeking remains a candidate: test codec, keyframe spacing, latency and devices rather than banning currentTime.

For custom decoding, detect APIs and test codec/configuration; VideoDecoder existence is insufficient. Check secure-context, worker/canvas, cross-origin and deployment-policy requirements. Do not introduce an unreviewed CDN dependency or silently bypass the project's policy. WebCodecs and workers do not guarantee smoothness.

Set budgets with the project owner for transfer, first useful frame, main-thread work, frame pacing, decoded frames/textures and memory on representative hardware. Compressed bytes do not bound decoded memory: width × height × 4 × retained RGBA frames is only a working estimate, before other buffers and renderer overhead. Bound concurrent preparation, pending requests and cache size; evict and close discarded frames/bitmaps, release textures, terminate owned workers and revoke object URLs. Loading every clip and retaining all frames requires an explicit feasible budget, never a default.

For asynchronous seeking/decoding, keep the latest requested target and a generation token. Coalesce obsolete requests; a late completion must not replace a newer scene. Until the required frame is ready, retain a valid frame/poster with honest progress. Define timeout, retry and error transitions; on codec/API/fetch/decode/context failure, present the agreed content-equivalent fallback. A permanent blank stage or spinner is a failure.

Keep an asset manifest: rights, continuity, aspect/crop/focal points, variants, poster and readiness. Define clip start/end compositions; inspect joins and intermediate frames. Preserve creative masters separately from delivery derivatives. Missing generation tools do not justify fabricated media: propose coherent coded/still scenes and a shot list, or mark essential unavailable assets BLOCKED. Do not claim final quality from placeholders.

## 4. Preserve the reading and action path

Use DOM headings, copy, links and controls; preserve reading order and normal-flow fallback when animation, JavaScript or media fails. Reduced motion must expose the same information and CTA without requiring spatial travel, long pinning or film playback; removing easing alone is insufficient. Test preference changes during use when supported.

Specify text-safe regions over actual frames for desktop and narrow layouts; change crop, focal point, composition or flow when shrinking causes overlap. Check zoom, large/localized text, safe areas and browser chrome. Never choose fixed screenshot sizes as the whole compatibility strategy. Keep keyboard navigation and touch actions usable. Invisible scene controls cannot remain focusable or intercept input; define what happens if the active control's scene changes without stealing focus on every scroll tick. Provide a skip-to-content/action path where long storytelling warrants it. Apply the existing frontend motion contract for focus, flashes and applicable playback controls.

## 5. Verify the actual experience

Derive cases from the beat table and AC before implementation. Follow [frontend quality](frontend-quality.md) and the [live UI contract](../../../workflow/UI-RUN-SCREENSHOT-CONTRACT.md); record build identity, browsers/devices, commands and expected/observed results.

| Case | Required observation |
| --- | --- |
| Scene joins and holds | Inspect every boundary just before/at/after, each reading hold and the terminal CTA; no missing subject, overlap or blank frame |
| Whole journey | Capture and inspect desktop and phone at 0/25/50/75/100%, plus scene checkpoints those percentages miss |
| Input and navigation | Scroll forward/backward, reverse rapidly, jump over scenes, use anchors, restore mid-story and resize while active; correct state and focus settle |
| Readiness and failure | Cold slow load; blocked/missing media; unsupported feature/codec; stale decode; render-context failure where applicable; usable fallback and recovery |
| Equivalent access | Keyboard, touch, reading order, zoom/locale and reduced motion retain essential content and primary action |
| Resource cost | Measure agreed startup, frame pacing, transfer and memory; repeat travel/unmount to expose retained resources |

Inspect real-speed/intermediate frames, console/network failures and final action. Screenshots cannot prove reversal, input or performance; a phone viewport cannot certify every mobile browser/device. Missing required runtime means BLOCKED/NOT_RUN for that check; prose, image integrity, a dependency choice and source review cannot establish a runtime PASS. Follow the existing evidence lifecycle after review; keep concise findings and preserve evidence still needed by unfinished gates.

## Source and adaptation record

Reviewed 2026-12-30: MotionSites-AI/cinematic-scroll, revision 31a0f83770e50f689eb3f6c6cd28430b2f31a47f. Relevant upstream paths under plugins/cinematic-scroll-websites/skills/cinematic-scroll-websites/: SKILL.md, references/craft.md, references/media.md and assets/scrub.js; repository README.md and LICENSE were also inspected. Source: https://github.com/Motionsites-AI/cinematic-scroll/tree/31a0f83770e50f689eb3f6c6cd28430b2f31a47f.

Adapted: scene-led narrative, shared progress, reading holds, media continuity, HTML overlays and per-scene inspection. Added: bounded resources, asynchronous ownership, equivalent access and existing architecture/evidence rules. No engine/prompt is vendored; upstream one-file layout, dimensions, decoding strategy, media-size suggestions and seeking prohibition are not general requirements.

API semantics reference, checked 2026-12-30: W3C WebCodecs https://www.w3.org/TR/webcodecs/ and WHATWG HTML media seeking https://html.spec.whatwg.org/multipage/media.html#seeking. Verify actual target support when implementing; neither specification certifies a particular device.

Upstream notice retained for the adapted material:

> MIT License
>
> Copyright (c) 2026 MotionSites
>
> Permission is hereby granted, free of charge, to any person obtaining a copy
> of this software and associated documentation files (the "Software"), to deal
> in the Software without restriction, including without limitation the rights
> to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
> copies of the Software, and to permit persons to whom the Software is
> furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all
> copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
> IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
> FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
> AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
> LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
> OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
> SOFTWARE.

