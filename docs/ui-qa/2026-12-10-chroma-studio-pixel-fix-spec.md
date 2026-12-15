# Chroma Studio — UI pixel correction specification v1

**Date:** 2026-12-10. **State:** SPEC APPROVED FOR IMPLEMENTATION? **NO** —
this document is a proposed exact implementation contract, not a claim that
the UI was modified or accepted. **Owner:** UI/UX Design (visual specification)
→ Developer (implementation) → independent QA (browser and a11y evidence).
**Related issues:** [BUG_REGISTER.md](BUG_REGISTER.md) CS-UI-001/002/003.

**Implementation checkpoint:** The December 10 UX repair uses a native
`<select>` for chart period selection instead of a custom button + listbox.
This is an accessibility-equivalent functional alternative: native select
and palette select now share the 16px SVG arrow. Their behavior and
geometry were tested in actual Chrome; independent visual approval
remains pending. All other measurements remain acceptance targets, not
claims about pixel-perfect completion.

## 0. Measurement conventions and non-negotiable boundaries

- All dimensions below are **CSS pixels at 100% browser zoom**. The user
  supplied magnified screenshot crops; do not infer physical layout pixels
  directly from those crops. Proposed values are design targets rather than
  an assertion that the originals have those measurements.
- Relative placement tolerances: **±1 CSS px** for boundaries, icon centers,
  baselines and chart alignment; **±2 CSS px** for text bounding boxes due to
  font rasterization. Compare screenshots at matching viewport, zoom, font,
  theme and DPR. Antialiasing differences are not automatic defects.
- Keep the 5-preset color library, adjustable 21-role theme, hue sliders,
  mix/lock behavior, live preview, and existing WCAG audits unchanged.
  There must be no regression of the 18 contrast checks or dynamic theme.
- Scope exactly these elements in
  `skills/ui-ux-design/color-studio/index.html` and `studio.css`:
  `#preset-select`, `.chart-period`, `.chart-bars`, `.bar-cell`,
  `.bar-running`, `.bar-cycling`, `.bar-walking`,
  `.chart-lines`, `.chart-y`, `.chart-legend`, `.legend-*`.
  Update `studio.js` **only** when the new period selector / bar
  interaction needs real state and accessibility.
- Do **not** change any hosted Google Stitch project, remove source
  files, introduce unapproved new palette colors, or confuse a mock UI
  with an actual workout data source.

## 1. Shared chevron component: one icon system

### CS-UI-001 + CS-UI-003: source diagnosis

- `index.html:102` currently displays `This week ⌄` as a static span.
  The glyph is part of a font, so there is no independent icon box, icon
  baseline or stable label-to-chevron gap.
- `index.html:46` contains a standard `<select id="preset-select">`.
  The browser draws a native chevron because `.field-select` has no
  `appearance:none`. A native arrow and Unicode `⌄` will never have
  guaranteed matching geometry across macOS Chrome and Safari.

### SVG chevron standard

| Property | Target |
| --- | --- |
| Icon asset | Shared inline SVG chevron-down; never text `⌄`, `v`, `▼` |
| `viewBox` | `0 0 20 20` |
| CSS box | **16 × 16 px** in both controls; `flex:0 0 16px` |
| Stroke path | `M5 7.5 L10 12.5 L15 7.5` |
| Stroke | **1.8 px**, `currentColor`, `fill:none` |
| Ends/joins | `stroke-linecap:round`, `stroke-linejoin:round` |
| Layout | True vertical centering: icon center Y = control content center Y (**±1 px**) |
| Text/icon spacing | **10 px minimum**, measured after text glyph bounds |
| Icon color | `var(--c-muted)` in preview; for control chrome use existing neutral ink |
| Accessible name | SVG `aria-hidden="true"`; the actual control supplies the name |
| Motion | No unnecessary rotation on native select (cannot reliably know its open state); interactive custom popover may rotate 180° in **120 ms**, disabled under reduced motion |

Reusable SVG markup (implement once or keep identical snippets):

```html
<svg class="ui-chevron" viewBox="0 0 20 20" aria-hidden="true"
     focusable="false">
  <path d="M5 7.5 L10 12.5 L15 7.5" />
</svg>
```

```css
.ui-chevron {
  display: block;
  width: 16px;
  height: 16px;
  flex: 0 0 16px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.8;
  stroke-linecap: round;
  stroke-linejoin: round;
}
```

Do **not** apply an arbitrary `translateY(1px)` everywhere. First align
the SVG's geometric box to the flex center, then check optical centering
on Chrome and Safari; only allow an optical correction of **≤1 px** if
documented in side-by-side rendered evidence.

## 2. CS-UI-001 — chart period selector, exact layout

**Design choice:** a control that looks clickable must actually operate;
replace the static span with a real `<button type="button">` and a
small real demo-only period menu, OR remove its chevron until functional
selection exists. The preferred implementation is an operating preview
selector with Week/Month choices and an explicit synthetic data state.
Do not attach an empty click handler to pass a screenshot check.

| Property | Desktop / tablet target | Mobile ≤390px |
| --- | --- | --- |
| Clickable footprint | **112 × 44 px** minimum | **112 × 44 px** minimum |
| Shape | Border radius **10 px** | Same |
| Border | **1 px** using current semantic subtle/outline token | Same |
| Background | `var(--c-surface)`; hover uses `var(--c-surface-subtle)` | Same |
| Text font | **11 px / 16 px**, weight **650–700** | Same |
| Inner padding | **12 px** left and right | Same |
| Label / SVG gap | **10 px** | Same |
| Chevron | **16 × 16 px**, centrally aligned | Same |
| Position in `.preview-card-heading` | Right aligned with heading; vertical center difference **≤1 px** | On a **second row** under title, aligned right; row gap **8 px** |
| Menu width | **min 160 px**, anchored to trigger's right edge | **160 px** or available parent width |
| Menu item height | **40 px** each, padding **12 px** left/right | **44 px** each |
| Menu visual | 1 px border, 12 px radius, 8 px inner padding, no heavy shadow | Same |
| Focus | Visible **2 px** focus ring, offset **2 px** | Same |
| Disabled | Not displayed as a selectable control | Same |

### Behavior acceptance

1. Pointer click, Enter and Space open/close the period menu.
2. Escape closes it and restores focus to the trigger. Arrow keys select
   a menu item if the implementation uses a menu/listbox pattern.
3. The visible label and `aria-expanded` agree with the actual state.
   Selecting a period modifies the **synthetic sample** displayed in the
   chart (or labels the preview explicitly as demo). Do not imply real
   workout data is connected.
4. The text remains legible at 320px; the title and period control do not
   collide. The dropdown does not clip outside the card viewport.

Suggested semantic structure (the JS for actual state is still required):

```html
<button class="chart-period period-trigger" type="button"
        aria-haspopup="listbox" aria-expanded="false"
        aria-controls="preview-period-options">
  <span class="period-trigger__label">This week</span>
  <svg class="ui-chevron" viewBox="0 0 20 20"
       aria-hidden="true" focusable="false">
    <path d="M5 7.5 L10 12.5 L15 7.5"></path>
  </svg>
</button>
```

### Checkpoint

At 1440px: the trigger should share the heading's vertical visual center.
At 390px and 320px: a stacked header layout is acceptable and preferred
over shrinking the touch target or truncating its label.

## 3. CS-UI-003 — native palette select, exact layout

The native `<select>` remains native for accessibility and compatibility.
Place it inside a `position:relative` wrapper and draw the same SVG
chevron on top of it with `pointer-events:none`.

| Property | Target |
| --- | --- |
| `#preset-select` control height | **44 px** (desktop and mobile) |
| Width | **100%** of available `.control-block` content width |
| Border | **1 px** `#E5E0EF` baseline or matching theme shell token |
| Radius | **12 px** |
| Inner left padding | **14 px** |
| Inner right padding | **42 px** (reserved for chevron) |
| Display text | **12 px / 18 px**, weight **650–700** |
| Chevron | **16 × 16 px**, right inset **14 px** |
| Chevron centering | Absolute `top:50%;transform:translateY(-50%)` |
| Text/chevron visual gap | **≥10 px** at 320/390/1440 |
| Hover | Border color changes subtly; no geometry shift |
| Focus-visible | **2 px** outline, **2 px** outline offset; never rely on color alone |
| Text overflow | Single line, ellipsis only if absolutely necessary; preserve full option text in OS menu |
| Browser-specific arrow | Explicitly suppressed with `appearance:none` and `-webkit-appearance:none` |

Target markup:

```html
<div class="preset-select-wrap">
  <select id="preset-select" class="field-select"
          aria-label="Choose a color preset"></select>
  <svg class="ui-chevron" viewBox="0 0 20 20"
       aria-hidden="true" focusable="false">
    <path d="M5 7.5 L10 12.5 L15 7.5"></path>
  </svg>
</div>
```

Essential CSS:

```css
.preset-select-wrap { position: relative; min-width: 0; }
.preset-select-wrap > .field-select {
  display: block;
  width: 100%;
  height: 44px;
  padding: 0 42px 0 14px;
  border: 1px solid #E5E0EF;
  border-radius: 12px;
  appearance: none;
  -webkit-appearance: none;
  background: #FAF9FC;
  font-size: 12px;
  line-height: 18px;
  font-weight: 650;
}
.preset-select-wrap > .ui-chevron {
  position: absolute;
  right: 14px;
  top: 50%;
  transform: translateY(-50%);
  pointer-events: none;
}
```

The sample colors above represent the existing editor shell, **not** a
mandated replacement for custom theme roles. Remove platform-generated
double arrows and do not regress native option selection, scrolling,
long option names or keyboard operation.

## 4. CS-UI-002 — rebuild the chart marker language

**Current implementation:** diagonal stripes cover Cycling bars; a
dense 5×5px repeating dot tile covers Walking bars. That creates
excessively loud textures at magnified scale and conflicts with the
all-solid legend swatches.

**Chosen replacement:** **solid data columns + restrained
category-specific top markers**, with matching legend shapes.
Category recognition must come from a combination of color, a shape
and an accessible label — not stripes or dots across the entire fill.

### 4A. Bar shape and chart geometry

| Property | ≥1024px | 741–1023px | ≤740px |
| --- | --- | --- | --- |
| Seven day columns | `repeat(7,minmax(0,1fr))` | Same | Same |
| Max solid bar width | **22 px** | **20 px** | **18 px** |
| Compact ≤390px max bar width | — | — | **16 px** |
| Min visible bar width | **8 px** | **8 px** | **8 px** |
| Chart bar plot height | **140 px** | **140 px** | **140 px** |
| Bar top radius | **6 px** | **6 px** | **5 px** |
| Bar bottom radius | **2 px** | **2 px** | **2 px** |
| X-label font / line-height | **10 / 14 px** | Same | Same |
| Gap from baseline to day label | **8 px** | Same | Same |
| Bar alignment | Every bottom edge on exactly one `y=140px` baseline (**±1px**) | Same | Same |
| Height data | Preserve existing `--bar-size` percentages; scale only against 140px plot | Same | Same |
| Minimum nonzero visual height | **4 px**, and no mark at heights below **22 px** | Same | Same |

Do **not** give each bar a fixed-height `max-height` that distorts the
relative percentages. The existing `8%`, `52%`, `80%`, `94%`
samples must remain proportionally ordered, and all bars use the
identical vertical scale.

### 4B. New category markers

| Category | Main fill | Top marker inside bar | Legend shape |
| --- | --- | --- | --- |
| Running | Solid `var(--c-running)` | **None**; unbroken solid column | Filled **10×10px rounded square**, 3px radius |
| Cycling | Solid `var(--c-cycling)` | Two **8×2px horizontal dashes**, centered; start **5px** from bar top; **3px** vertical separation | Two **8×2px parallel dashes** inside a 10×10px glyph |
| Walking | Solid `var(--c-walking)` | One **4×4px circle** centered, **6px** below bar top | **4px dot** inside a 10×10px glyph |
| No data / muted | Subtle neutral fill, not confused with a data category | None | Separate explicitly labeled muted/none state if shown |

Markers are **not** background textures. Do not use
`repeating-linear-gradient` or a full-height `radial-gradient` for
category differentiation. Marker ink comes from an appropriately
contrasting `on-chart` color, calculated against the current dynamic
fill. At chart heights under **22px**, suppress the marker to avoid
clipping; the legend and accessible value/category label remain.

Markers must remain horizontally centered **±1px** at 320px and 1440px.
No rotated / diagonal full-bar stripe. No busy checkerboard or dots.
No hardcoded purple, yellow or red overriding the user's chosen palette.

### 4C. Selected and focused bar (if selectable)

| State | Target |
| --- | --- |
| Default | Solid color + restrained category top marker |
| Hover | `translateY(-2px)` maximum, duration **120ms**; do not change chart data height |
| Selected | **2px outline**, **3px offset**, use semantic focus/selection color; no blurred glow or opacity wash |
| Keyboard focus | **2px** visible outline, offset **3px** |
| Tooltip | Value + unit + full weekday + activity type, with at least **8px** separation from bar |
| Reduced motion | No translate/animation; outline still conveys state |
| No data | Non-interactive; no phantom selected state |

The existing markup uses passive `<i>` columns. If interaction is
implemented, replace the interactive hit region with semantic buttons
whose pointer/keyboard target is at least **44×44px** without changing
the visible bar width. Expose a meaningful `aria-label` and
`aria-pressed` or selection state; trigger from keyboard Enter/Space.
If these charts remain static in the demo, do not fabricate a selected
state or add a fake tooltip. Supply an accessible chart summary instead.

### 4D. Gridline, axes and legend

| Element | Target |
| --- | --- |
| Gridline | **1 CSS px** decorative rule, dash **4 px** + gap **6 px**, from chart neutral at roughly **10–14% alpha** |
| Major gridlines | 3 intermediate lines at **~35, 70, 105px** of the 140px plot; baseline at **140px** |
| Bottom baseline | **1 CSS px solid**, neutral at ~18–22% alpha, not a second dashed line |
| Y-axis labels | **10 px / 14 px**, right aligned; reserve **28 px** column width |
| X-axis labels | **10 px / 14 px**, centered beneath seven bar slots; full day in accessible label |
| Chart legend | Marker **10×10px** + label at **10 px / 14 px**, gap **6 px**; items separated **12–14 px** |
| Legend wrap | At ≤390px, allow multi-line wrapping with **8px** row gap; never clip |
| Bar grid bottom | All bar bottoms and the plotted baseline agree **±1px** |
| Contrast | Category color against chart card surface **≥3:1** if the bar is essential for reading; essential labels **≥4.5:1** |

The dashed gridlines are intentionally quiet. A smaller gap pattern,
bright border or repeated dotted texture makes the chart visually busy
without improving readability.

### 4E. Data and responsive guardrails

- Keep **seven** equally spaced weekday slots. With 320px viewport,
  none may overlap or be clipped. All day labels stay centered under
  their respective bars, not under the chart card as a group.
- Preserve input data semantics. Do not mutate numeric values to make
  a bar prettier; verify heights against the existing percent variables.
- Include both light and dark preset contrast checks; at minimum
  `Sage & Blush · Light`, `Lavender Atelier · Light` and
  `Dark Orchid · Dark`. Also test an arbitrary custom palette.
- At 200% zoom, allow lines/legend to wrap and scroll vertically;
  horizontal overflow remains **0 CSS px** for supported layout widths.

## 5. Browser QA matrix and hard acceptance gates

| Test | Viewport / environment | PASS definition |
| --- | --- | --- |
| CHEV-01 | 1440px Chrome and Safari | Both chevrons use identical SVG path/box, center diff ≤1px |
| CHEV-02 | 390px and 320px | Text/icon gap ≥10px, 44px minimum control height, no clipped label |
| CHEV-03 | Chrome / Safari native picker | Exactly **one** dropdown arrow, `#preset-select` remains keyboard/pointer accessible |
| PER-01 | Keyboard/mouse | Period changes real preview state or is explicitly inert without chevron; never a fake dropdown |
| PER-02 | 320px | Chart title and period control do not collide/overlap; right alignment preserved |
| BAR-01 | 1440/390/320px | Cycling/Walking **no full-height repeat texture**; category markers match legend |
| BAR-02 | 1440/390/320px | Seven bars share baseline within 1px; all x labels centered |
| BAR-03 | Light/dark/custom colors | 18/18 role checks still PASS; bar/label contrast meets thresholds |
| BAR-04 | Chrome / Safari, 100% and 200% zoom | Gridline dashes 4/6, 1px weight; no clipped bars/legend/labels |
| BAR-05 | Keyboard, if interaction implemented | Focus, Enter/Space selection, tooltip semantics and active state actually work |
| BAR-06 | Reduced Motion | No translation/animation; focus and selection still visible |
| REG-01 | App-wide | Existing color wheel, sliders, mixer, role locks, preset picker, export CSS/JSON still work |
| REG-02 | Repo | Full regression, repository and plugin build pass; QA screenshots generated |

Evidence at the exact viewports must include: normal desktop image, normal
390px image, 320px image, zoom test, one keyboard focus image, dark
palette image, and crop comparisons of **both chevrons and three data
categories**. Capture computed CSS geometry (width, height, left/right,
top/bottom center) for the chevrons, triggers and chart bars. An
eyeballed image alone is not enough.

**Closure requirements:** link corresponding screenshot(s) and numerical
measurements to each `CS-UI-00x` bug. The developer cannot self-approve
visual QA; independent checker must confirm actual output. Only then
may a bug move from OPEN → VERIFIED.

## 6. Implementation order and change isolation

1. Introduce a reusable `.ui-chevron` with proper SVG.
2. Convert static `.chart-period` into a real control or remove its
   false dropdown affordance; fix header layout for 320px.
3. Wrap native `#preset-select`, suppress the native arrow and
   position the shared SVG without intercepting interaction.
4. Replace Cycling/Walking full-height textures with clean solid
   columns and semantic top markers; update matching legend glyphs.
5. Align chart 140px plotting scale, bottom baseline, axes and labels;
   ensure chart remains responsive.
6. Add actual keyboard and selected state only if real chart
   interaction exists; otherwise preserve static accessibility summary.
7. Run the complete matrix and a side-by-side screenshot diff. Record
   failures rather than weakening tolerances.

**Out of scope:** brand redesign, new Google Stitch project,
unrelated Color Studio controls, changing workout numbers or API behavior.
