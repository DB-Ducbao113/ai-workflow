# Agent Company OS — Chroma Studio UI defect register

This is the persistent defect ledger for the standalone Chroma Studio frontend.
The original user-provided screenshots are attached to the conversation dated
**2026-12-10**. The user explicitly asked to record the problems and write a
pixel-level UI correction specification. **The implementation now exists,
but user/independent visual acceptance has not been granted.**

**Scope:** `skills/ui-ux-design/color-studio/`, not the hosted Google Stitch
project. **Source baseline:** `index.html` SHA-256
`24453c3d29a35f8217cd5721fece091e67d0c5076ae57719641c467a3a415639`;
`studio.css` SHA-256
`99a9e4a63fe58a45cb764b8c600dcbfd41b782d59c9dbaee6f94f4856477de6e`.

Statuses: `OPEN` (recorded, not remediated), `IN_PROGRESS`,
`READY_FOR_QA`, `VERIFIED`, `REOPENED`.
Severity: P1 = misleading interaction / conspicuous design regression;
P2 = localized visual inconsistency; P3 = low-impact polish.

| ID | Priority | Screenshot evidence | Observed defect and source cause | Status |
| --- | --- | --- | --- | --- |
| **CS-UI-001** | **P1** | Screenshot 1, `This week` chevron (13:12:14) | Initial chart period was an inline Unicode `⌄` span and had no behavior. **Reworked** as a native keyboard-accessible period selector with shared SVG; switching periods changes documented synthetic chart data. | **READY_FOR_QA** |
| **CS-UI-002** | **P1** | Screenshot 2, tall diagonal stripe and dotted columns (13:12:32) | Original Cycling/Walking bars used noisy full-height stripes/dots and mismatched legend. **Reworked** as solid category colors with restrained top dashes/dot plus corresponding legend marks. | **READY_FOR_QA** |
| **CS-UI-003** | **P2** | Screenshot 3, `Sage & Blush · Light` picker (13:13:16) | Original native select arrow did not match period control. **Reworked** with `appearance:none`, shared SVG and an unobstructed native select control. | **READY_FOR_QA** |
| **CS-UI-004** | **P1** | User report, 2026-12-10: no animation or transitions | The local page rendered color/scene changes abruptly: tab panels were hidden/shown without transition, changing palettes replaced all swatches each frame, switching periods snapped bar heights, and mobile advanced settings opened/closed instantly. **Implemented** a purposeful motion system: live interpolated swatches/gradients, sliding tabs and content/container transitions, proportional bar morph, reversible accordion, and reduced-motion support. | **READY_FOR_QA** |

## Associated micro-QA findings to verify during remediation

- **CS-UI-001-A:** The chart period control currently does not select a date
  range. Either implement genuine demo-only period selection with real state,
  or remove the clickable affordance; do not ship a fake dropdown.
- **CS-UI-002-A:** Day labels are currently `font-size:8px` and chart-y
  labels are `8px`, so readability must be reviewed at 320/390px.
- **CS-UI-002-B:** The chart columns are passive `<i>` elements and do not
  expose value/category detail on keyboard focus. If the redesign makes
  them selectable, provide actual buttons, accessible labels and selected
  state; if they stay decorative, describe the chart data accessibly.
- **CS-UI-002-C:** Gridline dash weight, bar radius, bottom alignment,
  7-column spacing and chart legend semantics must be reviewed together,
  rather than treating texture changes as sufficient.
- **CS-UI-003-A:** Native `<select>` behavior must stay intact when an SVG
  icon is placed above it. Avoid double arrows and blocking pointer input.
- **CS-UI-004-A:** Test intermediate animation frames, not only the first/final
  screenshot; ensure fast repeated tab/accordion selections do not leave
  a stale hidden or half-height state.
- **CS-UI-004-B:** Direct pointer scrubbing must remain immediate, and
  `prefers-reduced-motion` must suppress animation without removing
  information or functionality.

## Reproduction

1. Inspect the **original screenshots** and prior baseline source hashes
   at the top of this ledger for the old symptoms.
2. Open the current `skills/ui-ux-design/color-studio/index.html` at 100%
   browser zoom. Select Dashboard, switch `This week` to `Last week`,
   and verify the chart content and accessibility summary update.
3. Select `Sage & Blush · Light`; inspect Cycling and Walking markers.
   No full-height stripe/dot fill should appear. The legend must match.
4. Inspect the left palette select: one matching shared SVG chevron, with
   mouse/keyboard support and no duplicate native arrow.
5. Repeat at 1440, 390 and 320 CSS-px viewport widths, 100% zoom. Save
   full-page screenshots at each width and inspect both light/dark palette
   combinations before moving a bug to VERIFIED.

**Remediation contract:** [2026-12-10-chroma-studio-pixel-fix-spec.md](2026-12-10-chroma-studio-pixel-fix-spec.md).
For acceptance machine-readable selectors/targets see
[2026-12-10-chroma-studio-ui-qa-contract.json](2026-12-10-chroma-studio-ui-qa-contract.json).

**No closure by documentation alone:** passing generic regression tests,
an appealing mockup, or a CSS diff cannot change these statuses to VERIFIED
without browser screenshots, computed layout checks and keyboard/pointer QA.

**Implementation evidence:** The local `file://` browser QA now captures
1440/390/320px screenshots, verifies SVG centering and working selection,
checks the absence of full-bar patterns and the actual recovery path for a
missing JS bundle. See `tasks/2026-12-10-color-studio-ux-audit/`.
This establishes a candidate fix, not independent visual sign-off.

**Motion evidence:** See [MOTION.md](../../skills/ui-ux-design/color-studio/MOTION.md)
and the browser results/screenshots in
`tasks/2026-12-10-color-studio-motion/final/`. The original absence of
motion has an implemented fix and automated mid-transition checks,
but aesthetic acceptance remains an independent decision.
