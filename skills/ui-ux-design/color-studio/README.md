# Chroma Studio — Interactive Color System Studio

A standalone, offline, dependency-free color composition workbench, built
for the Agent Company OS UI/UX skill. **Open [index.html](index.html) in a
browser**. Works as a local `file://` page; there are no remote API calls,
accounts, Google Stitch permissions, package installs or tracking scripts.

## Known visual QA defects (READY_FOR_QA)

Four user-reported defects have implementation fixes, but still require
independent visual acceptance before a `VERIFIED` verdict: the formerly
misaligned fake `This week` chevron, the noisy chart category fills,
the inconsistent native preset dropdown arrow, and missing purposeful
animation/transition behavior. Read the persistent
[bug register](../../../docs/ui-qa/BUG_REGISTER.md) and the
[pixel-level fix specification](../../../docs/ui-qa/2026-12-10-chroma-studio-pixel-fix-spec.md)
before changing `index.html`, `studio.css` or relevant interactions.
The [QA contract](../../../docs/ui-qa/2026-12-10-chroma-studio-ui-qa-contract.json)
defines measurements and pending acceptance checks; passing the existing
functional smoke suite does not by itself close these visual defects.

The workbench also now has an explicit three-step first-use path, progressive
disclosure of advanced controls on mobile, a real preview period picker,
honest demo-only action feedback, undo, inline HEX error recovery, and
an obvious startup error when required local JS assets are missing. All
these are UX behaviors, not merely color styling.

## Motion and transitions

The [motion contract](MOTION.md) records live palette interpolation,
typed CSS gradient crossfades, a sliding preview-tab indicator, animated
panel heights and content changes, 540ms chart-bar morphing, a reversible
mobile advanced-controls accordion and small interaction feedback.
The rendering loop preserves color-chip nodes across changes so that
CSS transitions actually interpolate rather than resetting.
Direct pointer scrubbing is deliberately immediate; all non-essential
motion is disabled by `prefers-reduced-motion: reduce`. The Chrome
smoke records intermediate animation states, rapid toggles and
reduced-motion behavior rather than relying on static screenshots alone.

## Interactive design workflow

1. Select one of the five existing verified reference palettes. The
   source of truth is `../references/color-palette-library.json`;
   `presets.js` is a generated, versioned browser snapshot.
2. Drag the **hue wheel** (touch/mouse) or focus it and press arrow keys.
   Shift+arrows move in 10-degree increments. Adjust Hue (0–359),
   Saturation, Brightness and Pastel softness with native sliders.
3. Select a color-harmony geometry: analogous, complementary, split
   complementary, triadic, tetradic or monochromatic. Pick any hue preview
   to rotate the entire combination around it.
4. Compare **Dashboard / UI Kit / Gradient** live previews; toggle light
   and dark modes. The dashboard demonstrates chart bars, text, CTA,
   badges and a warm accent container. The preview is a visual example,
   not a connected fitness application.
5. Choose any of the **21 semantic roles** and edit its color through
   a native picker, HEX field or one of the 10-step tonal swatches.
   The edited token is automatically locked, so harmony/sliders do not
   overwrite that explicit user choice. Unlock a role to resume automatic
   harmony generation.
6. Choose source colors A and B in the **Color Mixer**. Drag the blend
   percentage (0–100%) and compare perceptual OKLab with linear-looking
   interpolation in encoded sRGB. Apply the result to pastel Accent 1 or 2,
   automatically pairing the chosen color with a readable on-accent text
   color and locking the edited roles.
7. Review the live **18-pair WCAG 2.2 AA** audit; invalid user edits turn
   the relevant pair red. Automatic repair adjusts offending semantic
   colors, including locked overrides. Do not confuse 18 successful
   role-pair checks with full accessibility certification.
8. Use the **Copy CSS** control to copy CSS custom properties, or **Export JSON**
   to download the full palette, settings, locked roles and audit summary.
   No generated palette is automatically applied to a project or uploaded
   to Google Stitch. Export is explicit.

## Accessibility and safety

- All color labels, controls, roles, text ink and buttons have real semantic
  HTML; color selection supports keyboard and native range controls.
- Pure color mathematics are in `color-engine.js`, enabling deterministic
  evaluation without a web service or dependency tree.
- The WCAG checker uses opaque sRGB foreground and background colors and
  checks normal-text pairs at 4.5:1 and critical UI/chart pairs at 3:1.
  Semi-transparent backgrounds, gradients, rendered typography, icons,
  disabled states, dynamic focus borders and actual screenshots require
  a separate runtime/accessibility review.
- Visual harmony modes are **starting suggestions**, not a mathematical
  guarantee of beauty or brand compliance. Existing project brand tokens
  take precedence; custom brand role colors should be locked intentionally.
- State is saved locally in browser localStorage when available (if
  unavailable, the studio still works for the current session). No external
  request or API key is required.

## Rebuild and validate

```bash
python3 skills/ui-ux-design/color-studio/build_presets.py
python3 skills/ui-ux-design/color-studio/build_presets.py --check
python3 skills/ui-ux-design/scripts/palette_system.py
python3 skills/ui-ux-design/color-studio/browser_smoke.py
```

`browser_smoke.py` reuses **one isolated Chrome browser process per
test run**, serves only the local directory, tests real pointer/keyboard
actions, 240 generated color scenarios, palette repair and viewport
overflow, and saves evidence under the ignored
`tasks/2026-12-10-color-studio-smoke/` folder.

The Studio lives under the canonical UI/UX skill directory, so the portable
Agent Company OS ZIP contains the HTML, CSS, JS, preset generator and
color engine. This is a design tool, not a new autonomous agent or
replacement Orchestrator.
