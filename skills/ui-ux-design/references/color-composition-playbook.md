# Color composition: palettes, contrast and pastels

Use this playbook **before** generating screens, updating `DESIGN.md`, or
reviewing a color redesign. The executable source of five reusable reference
combinations is [color-palette-library.json](color-palette-library.json).
The library is **not** permission to recolor an existing customer's brand:
the approved project design system takes precedence.

For a detailed visual workflow instead of static swatches, open
[Chroma Studio](../color-studio/index.html). It provides a draggable
hue wheel, four sliders, six harmonies, 21 editable/lockable color roles,
a two-color OKLab/sRGB blend control, live Dashboard/UI Kit/Gradient
previews, tonal ramps, WCAG warnings and CSS/JSON export. Use the
[tool documentation](../color-studio/README.md) for the offline opening,
validation steps and limitations. A saved exported palette still requires
explicit project approval before replacing a brand or changing hosted
Google Stitch designs.

## Palette selection, not random hex selection

1. Inventory **brand-owned** identity colors, interaction colors, foreground,
   neutral surfaces, status roles and chart categories. Lock protected colors.
   If the project has a design system, use it and only fill missing role pairs
   with compatible tones. Do not replace a logo, racing team livery, icon or
   platform style with a pretty pastel.
2. Determine product mood and purpose. Use a single coherent palette instead
   of taking random colors from multiple presets. Available original examples:

   | Preset | Combination | Appropriate context |
   | --- | --- | --- |
   | `lavender-apricot` | cool lavender surfaces + warm apricot + mint + deep plum | polished health/activity dashboard, creative product |
   | `sage-blush` | sage neutral + blush/cream + forest ink | wellness, natural and calm business |
   | `coastal-peach` | pale icy blue + warm peach + deep ocean blue | technical SaaS, travel and reliable analytics |
   | `butterberry` | warm butter/cream + dusty berry + soft green | editorial, human-centered productivity |
   | `dark-orchid` | midnight neutral + lilac/blush/mint | dark studio, analytics and media controls |

3. Choose a **dominant neutral foundation, a soft supporting surface and
   one functional action color**. A working visual budget is approximately
   70% quiet background, 20% tinted surfaces and 10% functional
   accents, *not a strict pixel-count formula*. One screen should have
   one dominant CTA; every card need not be a different pastel.
4. Pastel colors **create atmosphere, not text readability**. Use them for
   badges, selected-state containers, low-emphasis areas, sectional panels
   and chart highlights **with a darker matching on-color**. Never assume
   a pastel-colored button should have white text. A medium-strength
   action color uses white text only when the contrast pair passes.
5. Preserve consistent **temperature and chroma**. Use deliberate
   warm/cool contrast (e.g. lilac + peach), analogous muted harmonies
   (sage + mint), and neutral framing. Avoid saturating the entire
   screen or combining unrelated pale-green backgrounds, high-energy
   orange primaries and random ochre text.
6. Separate hue identity from semantics: chart Running/Cycling/Walking
   each uses distinct **patterns/labels**, with successful and error states
   using independently reserved semantic colors. A brand color is not
   automatically an error color.
7. Check light and dark themes independently. Map
   `background`, `surface`, `surfaceSubtle`, `textPrimary`,
   `textSecondary`, `action` / `onAction`, `accent` /
   `onAccent`, `accentAlt` / `onAccentAlt`, `borderStrong`,
   `focus`, `success` / `onSuccess`,
   `error` / `onError` and chart roles. Never build a dark theme
   by inverting the RGB channels of the light version.

## Numerical accessibility checks

The official [WCAG 2.2](https://www.w3.org/TR/WCAG22/)
specifies **normal text ≥4.5:1**, **large text ≥3:1**, and
essential UI boundaries/visual indicators **≥3:1**.
These checks depend on actual foreground/background combinations, not
on color names or a designer's perceived taste. AA contrast is a floor,
not a declaration that the entire product is accessible.

The library's check script deliberately sets **all** declared text
pairs to ≥4.5:1 (even if a label might qualify for the large-text
exception), and functional chart bars, focus indicators and strong
borders to ≥3:1 against their declared surfaces. It checks opaque
sRGB hex values. Translucent overlays, image backgrounds, gradients,
computed CSS, opacity, focus ring adjacent colors and screenshots
must be checked separately when in use.

Run:

```bash
python3 skills/ui-ux-design/scripts/palette_system.py
```

Generate a local comparison board and machine-readable measurements:

```bash
python3 skills/ui-ux-design/scripts/palette_system.py \
  --preview /tmp/aco-palette-gallery.html \
  --report /tmp/aco-color-audit.json
```

Generate semantic CSS custom properties for one palette:

```bash
python3 skills/ui-ux-design/scripts/palette_system.py \
  --css-palette lavender-apricot \
  --css-output /tmp/aco-colors.css
```

The validator exits nonzero on missing tokens, malformed colors and
insufficient contrast. Do not weaken thresholds to fit an aesthetic.

## Stitch / Figma / frontend application order

1. Check approved brand and screen purpose. Select one compatible
   palette or build a brand-specific adaptation with identical semantic
   roles and contrast tests.
2. Commit a concrete **color specification before asking Stitch to
   generate screen details**. Store colors in project-level `DESIGN.md`
   and, when possible, in a machine-readable token source. Keep hex codes
   **out of ordinary Stitch screen generation prompts** and reference
   the design system. For a corrective *edit*, exact hex codes may be
   provided to lock disputed tokens.
3. Show a small specimen of the complete combination: page background,
   white/raised card, soft card, heading, body/muted text, primary CTA,
   badge, status messages, selected item, chart and tooltip. Do not judge
   a palette from loose swatches without showing their functional roles.
4. Inspect the first desktop/mobile screenshot before completing the
   remaining states and details. Reject a palette that makes every
   background tinted, flattens hierarchy or lacks a clear primary action.
5. Test normal/loading/empty/error/success plus hover, focus and charts.
   Run numerical token contrast; perform rendered browser/a11y review
   for actual layering and screen-reader/keyboard operation.
6. Record a visual baseline and same-viewport after screenshot, chosen
   semantic role pairs, exact WCAG output, brand-preservation status
   and unresolved product decisions. Visual improvement is a *design
   judgment*, distinct from objective contrast compliance.

## Sources and boundaries

- [W3C WCAG 2.2 — text and non-text contrast](https://www.w3.org/TR/WCAG22/)
- [Google Material Design 3 — accessible color roles](https://developer.android.com/codelabs/m3-design-theming)
- [Google accessible colors codelab](https://codelabs.developers.google.com/color-contrast-accessibility)

These are design principles for a configurable UI system; an official
standard does **not** endorse any specific invented palette above.
