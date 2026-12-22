# Android frontend design and adaptation

Read for Android UI design within core ui-ux-design, including Flutter/React Native/native apps. Android-only work does not require ios-mobile-design. For dual-platform products retain shared domain/data ownership and adapt presentation deliberately; do not impose an iOS shell, glass material or platform-specific navigation by default. Reuse the target repository's framework, design system and declared SDK/OS support.

## Inputs and source check

Identify supported Android/API range, actual framework/library versions, window/device classes, input methods, brand tokens, navigation/state contracts, locales and accessibility requirements. Consult official guidance for those versions before using newer APIs; lack of network access is a recorded source limitation, not permission to invent support. Material is a useful platform language, not authority to replace an approved brand or existing UI library.

## Design and test matrix

Contribute the following applicable decisions and cases to the existing Gate 3 handoff and mobile QA matrix:

| Area | Decisions and observable checks |
| --- | --- |
| Adaptive composition | Derive compact/medium/expanded behavior from available app window and content, not model names. Define whether navigation bar/rail/drawer or list-detail arrangement changes. Resize across actual boundaries, rotate and use split-screen/foldable posture where supported; selection, draft and scroll context survive. Use installed library definitions instead of hardcoding presumed latest breakpoints. |
| Insets/keyboard | Handle system bars, gesture areas, cutouts and display/IME insets for supported versions and edge-to-edge configuration. Test short landscape windows, focused fields, scrolling error actions and floating controls; keyboard must not cover the active field or primary recovery action. |
| Navigation/back | Define root vs nested destinations, deep-link entry, modal dismissal and unsaved-change recovery. Test system Back and gesture Back; test predictive Back only where implemented/supported, including cancellation. A cancelled gesture must not commit navigation or an action. |
| Touch and feedback | Use a 48 dp touch-target design goal consistent with Android guidance; distinguish visible artwork from actual hit region and spacing. Check press/ripple or equivalent feedback, drag-out cancellation, disabled/busy state, one action per activation and gesture alternatives. Preserve native feedback; do not duplicate haptics or handlers. |
| Typography/content | Use platform/framework-aware scalable text styles and available fonts; check font-scale/display-size settings, long locale labels, line breaks and all critical actions. Record actual font/glyph fallback. Text is not silently shrunk to fit. |
| Color and appearance | Map brand roles into supported appearances; dynamic color is optional if the product elects it, with a deterministic fallback. Check status semantics, contrast, selected/focus states and meaningful non-color cues in actual composition. Avoid treating an opaque Material surface as failed iOS glass. |
| Motion | Specify state ownership, gesture thresholds, velocity/release/cancel behavior and reduced/disabled animation outcome using supported framework/OS settings. Check interruption, zero duration, navigation disposal and focus after completion. UI correct state must not depend on an animation-end callback. |
| Accessibility/input | Inspect semantics names/roles/states, traversal and live feedback; exercise actual TalkBack and external keyboard/switch input where required. Test non-drag alternatives and logical focus when navigation adapts. A screenshot or nonempty label is insufficient evidence. |
| Lifecycle/data | Exercise background/resume and state restoration under the approved lifecycle contract. Include offline/reconnect, permission denial and concurrent edits when applicable; retain authoritative data and recovery evidence. |

## Evidence and ownership

Use representative emulator runtime captures for layout/interactions and suitable native dialogs/settings. Record app source/build, OS/API, emulator/device, window, font/display scale, locale, appearance and input. Keep widget tests, emulator evidence, physical-device hardware/haptics/battery measurements and release performance separate. Undefined product/back/conflict behavior goes to BA/architecture; unsupported or unavailable target checks remain NOT_RUN/BLOCKED. Do not create a new gate or force physical hardware for ordinary simulator-verifiable UI review.

The implementation owner supplies code, mobile QA owns platform coverage and QA retains final acceptance. Compare the actual Android render with its approved direction, rather than requiring pixel parity with iOS.

## Official reference targets

Authored synthesis; live retrieval was unavailable on 2026-12-22. Recheck APIs and platform recommendations against the selected SDK and dependency versions at use time.
- [Adaptive apps](https://developer.android.com/develop/ui/compose/layouts/adaptive): window adaptation and canonical layouts.
- [Window size classes](https://developer.android.com/develop/ui/compose/layouts/adaptive/window-size-classes): current window-based classification.
- [Window insets](https://developer.android.com/develop/ui/compose/system/insets): system and keyboard clearance.
- [Predictive Back](https://developer.android.com/guide/navigation/custom-back/predictive-back-gesture): supported back navigation integration.
- [Android accessibility principles](https://developer.android.com/guide/topics/ui/accessibility/principles): touch, text, semantics and interaction guidance.
