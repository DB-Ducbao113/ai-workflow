# Color strategy, palette selection and verification

## Decision sequence
1. Audit existing brand colors, product purpose, content, audience, cultural context, target devices, dark/light mode and user preferences.
2. Choose visual temperature and tone: neutral, warm, cool, muted, vibrant, monochrome, high contrast. Define brand anchor colors before choosing decorative gradients.
3. Select palette roles, not just swatches: canvas, surface, raised surface, foreground, muted foreground, border, brand primary, brand secondary, accent, interactive, focus, success, warning, danger and informational.
4. Build tonal ramps for each color family; use perceptual color space such as OKLCH where supported, with fallback if needed. Validate gamut/clipping and contrast of the final rendered colors.
5. Define light/dark themes with semantic mappings. Dark mode is not simply inverted light mode. Test hierarchy, contrast, shadows, charts and media separately.
6. Apply color by hierarchy: broad neutrals for structure, brand color for key actions, accents for limited emphasis, semantic status colors only for meaning.
7. Validate actual foreground/background pairs for text, icons, borders, controls and translucent surfaces. Color alone must not convey state.
8. Inspect with grayscale and color-vision simulations, across real media backgrounds and overlays.

## Palette selection by use case (starting points)
| Context | Useful direction | Avoid |
| --- | --- | --- |
| Enterprise/SaaS | neutral surfaces, one clear brand action, strong status semantics | decorative saturation on every card |
| Creative portfolio | restrained base + distinctive accent or controlled expressive palette | multiple unrelated accents competing with work |
| Editorial | strong text/background contrast, restrained link/action color | low-contrast body text over photography |
| Commerce | clear product imagery and purchase action, reliable status colors | brand treatment obscuring prices or availability |
| Immersive/3D | palette coordinated with scene lighting and overlay legibility | transparent UI that disappears into the scene |

## Practical palette record
```text
Brand intent | Theme(s) | Base hue/neutral family | Primary action color
Secondary accent | Surface layers | Text hierarchy | Status semantics
Chart palette | Contrast evidence | Media/background interactions | Approval
```

## Color tokens example
```css
:root {
  --color-canvas: #ffffff;
  --color-surface: #f5f6f8;
  --color-text: #17191d;
  --color-text-muted: #525862;
  --color-border: #d5d9e0;
  --color-primary: #2456d3;
  --color-on-primary: #ffffff;
  --color-focus: #1b63dc;
}
```
Illustrative values only; verify contrast rather than assuming these pairs pass.

## Accessibility and quality gate
Use WCAG 2.2 AA contrast criteria for applicable text (4.5:1 normal; 3:1 large), and 3:1 for required non-text graphical/UI contrast. Check translucent layers over worst-case content and focus outlines. Avoid color-only signals, especially charts, validation and selected states. Verify hover, disabled and focus states. Document exceptions explicitly; never claim AA based only on brand palette.
