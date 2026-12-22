# Frontend design and verification contract

Use for a new web/mobile product, a substantial redesign, or changes to the listed surfaces. For a small correction, apply only the affected rows and adjacent regressions. This extends the existing Gate 3 → 5 → 7 handoff; it does not prescribe a framework or impose new product scope.

## Brief, research and visual direction

Begin with the user's task, audience, real content, platform, brand and constraints. Map the primary journey and information architecture before arranging components. Use analytics, support evidence or observed user tasks when available; label hypotheses. Research complete relevant flows in shipped products, including awkward data and recovery, rather than assembling unrelated fashionable screenshots.

Record one visual thesis: intended character, hierarchy, density, composition, typography, color roles, image/icon treatment and motion character. State which visible choices create the product's identity and why they suit the task. Adapt principles from references without copying a brand. Distinctiveness is judged in the approved representative screen and actual flow, not by a score for adding effects. Preserve an existing direction unless changing it is authorized.

Before detail production, apply the existing demo approval checkpoint. For a greenfield product without a design system, propose a small coherent token/component foundation in that demo; absence of a prior system is not a deadlock. A maintenance task may reuse the approved direction.

## Required design coverage

Maintain this table in the design handoff. Every applicable row needs concrete decisions, independently checkable expected results and later execution evidence. Mark a genuinely absent surface N/A with the reason; unavailable testing remains NOT_RUN/BLOCKED. Use the project's existing evidence schema, not a competing gate.

| Area | Design decisions and failure checks |
| --- | --- |
| Journey and navigation | First-use goal, entry/deep-link/back paths, hierarchy, discoverability, primary action, destructive confirmation/undo and return context. Check that real users can complete the core task; record observed usability problems instead of treating heuristic scores as user research. |
| Layout and sizing | Content/container widths, alignment, spacing/density, component sizes, grid or other composition, content priority, overflow/wrapping, sticky layers, safe areas and keyboard clearance. Test zero/one/many records, long/unbroken values and slow data; preserve primary controls. |
| Type | Semantic roles, hierarchy, readable line length/leading, actual font/weight and fallback, supported glyphs (including Vietnamese diacritics when supported), numeral formatting, zoom/text scale and font loading failure. Check clipping and layout shifts after font swap. Do not assume a screenshot proves which font loaded. |
| Color and appearance | Semantic foreground/background pairs for surfaces/actions/status/chart/focus, hierarchy, actual compositing on image/gradient/glass backdrops and each supported appearance. Include non-color cues and selected/error/disabled states. Numerical contrast and coherent visual composition require separate checks. |
| Assets and detail | Icon family, optical alignment, meaningful alternative text, image crop/focal point, resolution/aspect ratio, missing asset behavior, asset rights and loading cost. Keep provenance/debug labels out of production UI. |
| Content | Apply [UX writing](ux-writing.md): visible labels, CTA, helper/validation/status copy, terminology, recovery, localization and accessible names. Test actual strings at actual slot widths. |
| Interaction | Record trigger → precondition → state/effect → feedback → next action for mouse, keyboard and touch as applicable. Cover hover, focus-visible, press, selected, disabled/busy, validation, cancellation, double submit and focus restoration. No hover-only critical action; no invisible element retaining focus/input. |
| System states | Default/loading/empty/error/success plus applicable offline, permission, stale, partial, conflict and session-expiry states. Distinguish truly empty data from an active filter returning no results. Preserve user input and scroll/selection where required. |
| Motion | Use the contract below, including immediate feedback when appropriate, interruptions and accessible alternatives. A static frame cannot prove timing, gesture feel or smoothness. |
| Adaptation | Use the browser/window/input/settings matrix below. Android work also reads [Android design](android-design.md); iOS uses current target-version HIG and the routed iOS specialist if available. |
| Performance | Agree journey-specific budgets, build mode, representative data, resource/font/image cost, interaction responsiveness and frame pacing with the existing performance owner. Record comparable measurements; a Lighthouse score, widget golden or emulator is not a physical-device performance claim. |
| Accessibility | Verify names/roles/states, keyboard/focus, assistive traversal, error/status announcements, contrast, non-color cues, target usability, zoom/reflow, text spacing, motion controls and appropriate gesture alternatives against the declared criteria. Scans and screenshots supplement actual interaction. |

## Compatibility and responsive test matrix

Record: case ID, AC/design rule, route/component/state, browser or OS/version, viewport/window size, DPR/zoom/text scale, orientation, input, appearance/accessibility settings, locale/data, expected behavior, environment, evidence, result and owner. Select risk-relevant combinations; do not require the full Cartesian product. Explain sampled combinations and exclusions. The screenshot contract's minimum captures do not establish the whole support matrix.

For web:
- Derive supported engines/versions from the project profile and user requirements. Check critical journeys on declared Chromium, Firefox and Safari/WebKit targets as applicable. A Chromium phone viewport is neither mobile Safari nor native-app verification; runner WebKit is not automatically equivalent to every shipping Safari/device version.
- Test each changed layout boundary immediately below/at/above its breakpoint, an intermediate width, and the supported minimum/maximum. Test content/container changes, portrait/landscape and coarse/fine input when relevant. Avoid device-name-only breakpoints.
- Check text at 200% resizing and WCAG reflow at 320 CSS px equivalent (for example 1280 CSS px at 400% zoom). Record exceptions for content legitimately requiring two-dimensional layout; do not exempt the surrounding navigation/actions. Separately test WCAG text-spacing overrides where applicable; do not shrink text to hide overflow.
- Inspect feature support for the actual target versions and define progressive fallbacks for container queries, View Transitions, backdrop filters, dynamic viewport units and other used features. Test the unsupported path, blocked/failed fonts/assets, soft keyboard, long content and slow/offline recovery where applicable. Use installed browser versions; do not install or upgrade implicitly.

For native mobile:
- Record supported OS versions, smallest/largest relevant windows, orientation, keyboard/insets, text scaling, light/dark appearance and assistive technology. Include tablet, split-screen, foldable posture or external input when supported by the product; do not assume all apps target all device classes.
- Preserve screen state and active work through resize, navigation and lifecycle transitions. Verify platform dialogs and gestures on a suitable simulator/emulator; separate hardware-only evidence and release performance.

## Motion and interaction contract

For each applicable transition record purpose, trigger/state ownership, animated properties/geometry, duration/ease or spring parameters, delay/stagger, entry/exit, cancel/reverse/retrigger behavior, responsive variant, reduced-motion alternative, focus/input behavior and evidence checkpoints. Values are project decisions informed by distance and context, not mandatory universal millisecond constants.

Review real-speed playback and intermediate frames (0/25/50/75/100% for complex sequences), then rapid toggling, pointer cancellation, repeated taps, navigation/unmount and resize while active. Correct business/UI state must settle even if an animation is cancelled, has zero duration or never emits an end event. Delay in receiving data is not animation duration. Preserve visible feedback with reduced motion; avoid large spatial movement/parallax where reduction is requested. Pause offscreen/background decorative work when appropriate and check the agreed device budget.

Distinguish WCAG 2.2 AA requirements from added product preferences: Animation from Interactions (2.3.3) is AAA. Pause, Stop, Hide (2.2.2, A) covers applicable automatically starting movement lasting over five seconds alongside other content unless essential, and applicable auto-updating information has its own control requirement. Reduced-motion support alone is not the entire motion audit. Evaluate flashes under the declared WCAG criteria; avoid inventing a universal rule that all animation must be removed or every control must animate.

For image/video/canvas/WebGL motion, hand off the media representation as a design and engineering decision: still layers, ordinary video, scroll-seeked video, a decoded image sequence or a live scene. State what must react to input and what can be pre-rendered; a film of a 3D scene is not proof of realtime geometry. Record required crop/detail, responsive variants, transfer bytes and first-visible readiness, plus an owner and measurement method for decode, texture-upload, frame-pacing and memory budgets. Compressed file size alone does not bound decoded memory. Bound concurrent preparation, retained frames/textures and pending work; release discarded resources.

When the user prioritizes cinematic quality, research and visual approval may use original heavy media masters: lock subject continuity, framing, shot rhythm and media joins before compressing delivery derivatives. File size does not block that study or justify reducing the agreed visual target. Preserve originals; runtime readiness, resource ownership and eventual target-device verification still apply to executable work.

Keep a usable poster or previous valid frame while the next required media is unavailable; specify timeout, retry and a content-equivalent fallback for blocked autoplay, unsupported codec/API, failed assets or lost rendering context as applicable. Reduced motion must preserve the task and essential information without depending on a spatial film. Derive cases for a cold slow load, rapid forward/reverse input, resize/DPR changes, leaving/returning and capability/media failure. Agree expected behavior before execution and measure startup and interaction separately on the declared browser/device matrix. An eased progress value, worker, canvas, framework choice or attractive preview is not a measured smoothness result.

## Task-specific cases and acceptance

Before implementation, derive cases from AC, design decisions and risks. Each case states preconditions/data, steps, independent expected result, target environment and needed evidence. Include a positive path plus meaningful boundary/failure/recovery cases for every changed contract. Extend the role's starter cases; do not count prose checks as product execution.

For shared editable data, assess two tabs/devices/users (including a shared account when supported) reading one version then saving in both orders. Obtain the required conflict/merge/last-write policy from BA/architecture; if undefined, block only the affected behavior and continue independent checks. Test stale responses, reconnect/retry and duplicate submission as relevant. Assert final authoritative state, both clients' feedback and preservation of unsaved input; a toast or mock-only test cannot establish data safety.

Keep three judgments separate: functional/technical verification, visual craft review against the approved direction, and actual user acceptance. Compare final source at matching data/viewport/state with reviewed baseline screenshots, inspect actual interactions, retain failures and rerun affected cases. Case counts and token contrast never substitute for these judgments.

## Reference targets and currency

Authored synthesis; no external screenshots or third-party manuals are redistributed. Stable criteria below refer to the dated WCAG 2.2 Recommendation; platform recommendations must be checked against the project's actual SDK/OS/browser versions. Live retrieval on 2026-12-22 was unavailable in this maintenance environment, so this date is an access attempt, not a verified current-platform snapshot.

- [WCAG 2.2 Recommendation](https://www.w3.org/TR/WCAG22/): 1.4.3, 1.4.4, 1.4.10, 1.4.11, 1.4.12, 2.2.2, 2.3.1, 2.3.3, 2.4.7, 2.4.11, 2.5.7, 2.5.8, 3.3.1–3.3.3 and 4.1.3; record level and exceptions for the actual claim.
- [MDN progressive enhancement](https://developer.mozilla.org/en-US/docs/Glossary/Progressive_Enhancement): usable core path and feature-dependent enhancements; consult feature compatibility tables for target versions.
- [Apple accessibility HIG](https://developer.apple.com/design/human-interface-guidelines/accessibility): platform accessibility settings and interaction guidance.
- [Android window size classes](https://developer.android.com/develop/ui/compose/layouts/adaptive/window-size-classes): current app window, not a fixed device label.
