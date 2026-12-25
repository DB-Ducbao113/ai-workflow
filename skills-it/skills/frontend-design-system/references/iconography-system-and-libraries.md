# Iconography system, sourcing and implementation

## Iconography is a design-system decision, not decoration
Choose a coherent icon language before implementation. Document: icon family, visual weight, stroke width, grid, optical alignment, sizes, color roles, usage semantics, accessibility, source/license and fallback. Icons must support recognition and action hierarchy, not occupy space for their own sake.

## Source classification and candidates
Use `icon-acquisition-and-use-cases.md` as the single authoritative icon-provider directory, with official acquisition URLs, packages, usage criteria and license cautions. This file owns visual consistency, semantics, sizing and accessibility rather than duplicating that directory.

## Selection protocol
1. Inspect installed icon libraries, current assets and existing iconography. Reuse one coherent family when possible.
2. Identify use case: navigation, action, status, category, illustration, brand mark or decorative motif.
3. Compare candidate families on clarity, stroke consistency, shape language, fill options, variable weights, licensing, accessibility, package integration, tree-shaking, available glyphs and maintenance.
4. Build a representative set: home, search, menu, close, back, settings, edit, delete, info, warning, success. Test at actual UI sizes and on both themes.
5. Choose a primary family. Allow exceptions only for true brand marks or special illustrations, documenting the reason.
6. Map icons to semantic names through a local wrapper/registry; avoid spreading provider-specific glyph names across unrelated components.
7. Check visual and interaction QA in real UI. Do not replace existing icons without comparing semantics and user-approved design.

## Size and optical rules
- Use a small token scale: 12px micro, 16px compact, 20px default, 24px prominent, 32px display; larger icons are illustrations, not routine controls.
- Typical 40px button with a 16–20px icon; use 24px only when hierarchy warrants it. Do not make icon size equal to button size.
- Keep consistent viewBox, stroke weight, cap/join style and optical center. Optical adjustment can differ slightly from geometric center.
- Maintain icon-to-label gap from spacing tokens (usually 4–8px); avoid arbitrary per-button gaps.
- Touch/click target is separate from glyph size: a 20px icon may sit in a ~44px accessible target.
- Choose outline/filled states consistently; selected navigation may use a filled variant only if the icon family supports it coherently.
- Never mix emojis with UI icons as a substitute for a coherent icon system.

## Semantic rules
- Use familiar metaphors; test ambiguous icons with labels. A hamburger means navigation only when it actually opens navigation.
- Icon-only buttons require an accessible name (e.g. aria-label), visible focus and a usable target.
- Decorative icons should be hidden from assistive technology; informative status icons need text or an accessible equivalent.
- Do not communicate success/error/selected state with icon shape or color alone when context requires explicit text.
- Avoid duplicate controls with the same icon/action in one context; distinguish menu vs panel vs settings.
- Ensure SVG inherits semantic currentColor unless multi-color brand artwork requires otherwise.
- For custom SVG, review viewBox, paths, external references, embedded scripts, inline SVG injection and sanitization.

## Implementation guidance
- Prefer importing individual icon components or tree-shakeable packages; avoid importing entire sets into the client bundle.
- Use a wrapper exposing name, size, stroke, label and decorative status. Map aliases to one canonical icon for each action.
- Prefer SVG for scalable UI icons; raster only for artwork that requires it. Avoid icon-font dependency unless project constraints justify it.
- Avoid CDN runtime fetching of icon markup without review. Pin package versions and inspect license.
- Maintain an icon inventory with exact usage and variants; document custom icon source and ownership.

## Icon audit record
```text
Route/component | Meaning/action | Icon name | Provider | Size | Stroke/weight
Label/aria-label | Color role | Default/hover/active/disabled | Touch target
Light/dark contrast | Mobile | Source/license | Result
```

## QA gate
Verify all icons are recognizable at 16/20/24px, consistent in weight, aligned to labels, not clipped, not oversized, keyboard operable when interactive, properly named, contrast-tested, and not duplicated in the same action context. Test SVG rendering across target browsers. Verify license/trademark compliance and that icon bundles do not grow unexpectedly.
