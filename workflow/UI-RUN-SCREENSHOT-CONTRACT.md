# Mandatory live UI validation — web and native mobile

This contract applies after **every web or native-mobile UI design or UI-changing implementation**, including redesigns, animations, transitions and responsive fixes. It is enforced at relevant Gate 3 (design/prototype), Gate 5 (implementation) and Gate 7 (QA) reports. An image mockup or unit-test result is not evidence that a running interface matches the design.

## Classification and gate contract

At intake, record the UI surface: `web`, `mobile`, or genuinely `none` for work with no user-facing interface. Every Gate 3/5/7 report must contain exactly one of the following:

For web: `UI review target: web` and `UI evidence manifest: evidence/ui/manifest.json`.

For native iOS/Android: `UI review target: mobile` and `UI evidence manifest: evidence/ui/manifest.json`.

Only for genuinely non-UI work: `UI review target: none` followed by `UI scope rationale: ...` with a specific statement of why the task has no changed interface. This is a scope classification, not a bypass: the Orchestrator must compare it with the task and changed files. A task involving UI cannot declare `none` to obtain a technical PASS.

The standard verifier refuses web/mobile PASS without a valid manifest, a successful real run, actual PNG captures, and nontrivial visual review notes. The screenshots and review must be based on the **final changed UI**; editing the UI afterward invalidates its visual evidence.

## Web: run, screenshot, inspect and rerun

1. Run install/build/lint as applicable, then run the real website. Inspect HTTP responses and console errors. A static HTML page must still be served or opened in a working browser.
2. Capture **both desktop (at least 1024px wide) and mobile web (phone-size, 280–600px wide)** screenshots. For scroll-driven sites, capture both viewports at scroll positions **0%, 25%, 50%, 75%, 100%**. Use a real browser and a real scroll simulation—not a manually generated placeholder PNG. The optional `scrolltide-ai-studio` `scrollshot.mjs` helper does this and can collect console/network issues and reduced-motion states.
3. Open every image. Check header, layout, image crop, typography and spacing, cursor/touch actions, parallax depth, draw-path continuity, horizontal overflow, scroll-pinned start/end, interaction, loading/error states and reduced-motion. Recreate broken states in the running page and fix them.
4. Repeat the screenshot collection after changes. Preserve run/build logs, screenshot files, console/HTTP report and reviewed screenshots; all results are scoped to tested browsers and viewports. Capture the source commit plus a diff hash when working on uncommitted changes.

## Native mobile: run on simulator, screenshot and inspect

1. Build and **launch the actual application on a running simulator or emulator**. iOS example: `flutter run -d <simulator-id>`, `xcrun simctl launch booted <bundle-id>`; Android example: `flutter run -d <emulator-id>` or `adb shell am start ...`. Record the actual device identifier, target OS, build revision and real run logs.
2. For **every changed screen**, navigate to the actual state in the simulator and capture PNGs from `xcrun simctl io booted screenshot ...`, `adb exec-out screencap -p > ...`, or an equivalent simulator-backed capture mechanism. Record each screen/state, not just the opening view.
3. Inspect image content for clipping, status/notch/safe-area insets, readable labels, touch hitboxes, dialogs, orientation and transitions. Capture additional screenshots for states or device widths affected by the change. Simulators verify UI behavior but cannot substantiate hardware-only sensors, battery or real GPS performance.
4. Rerun after fixes. Missing simulator or failed launch means `BLOCKED`, not simulated PASS or a substituted static design mockup.

## Evidence manifest schema

Bundle paths resolve **relative to the manifest folder** and must point to real nonempty files. Example for a regular web page:

```json
{
  "schema_version": 1,
  "surface": "web",
  "source_commit": "ecc12d0",
  "scroll_effects": false,
  "runtime": {
    "command": "npm run dev -- --host 127.0.0.1",
    "exit_code": 0,
    "log": "run.log"
  },
  "review": {
    "reviewer": "independent UI checker",
    "status": "PASS",
    "notes": "visual-review.md"
  },
  "captures": [
    {"viewport": "desktop", "checkpoint": 0, "file": "desktop-000.png", "pixels": [1440, 900]},
    {"viewport": "mobile", "checkpoint": 0, "file": "mobile-000.png", "pixels": [390, 844]}
  ]
}
```

For a scroll-effect page, set `scroll_effects: true` and add 25/50/75/100 screenshots on **both** viewports (minimum ten images total); at least two different image contents must be present for each viewport. A successful image-integrity check does **not** prove a visual design is high quality.

For native mobile, use `surface: mobile`; `runtime` adds `device_kind: ios-simulator|android-emulator` and `device_id`; `changed_screens` lists affected screens; `captures` contains `screen`, `file`, `pixels` and must cover every changed screen. Native screenshots must have real portrait screen dimensions in this QA profile.

The review notes must explicitly describe which desktop/mobile or simulator states were viewed, expected versus observed appearance, problems and corrections. The `review.status=PASS` field is a recorded human/agent judgment, not a machine-generated substitute for actually viewing the image.

Verify:

```sh
python3 scripts/verify-ui-evidence.py evidence/ui/manifest.json --surface web
python3 scripts/verify-gate.py tasks/<task>/GATE-REPORT.md --gate ui-ux-design
```

The verifier detects missing screenshots, malformed PNGs, pixel mismatches, absent device/run logs, incomplete scroll checkpoints, missing changed mobile screens and absent visual reviews. It cannot prove that a legitimate browser generated a PNG, that the device was physically available, or that the visual conclusions are correct; independent QA and source/run identity checks remain required.
