# Frontend pattern selection and spacing reference

## Selection sequence

1. **Goal:** conversion, reading, exploration, creation, monitoring or gameplay.
2. **Structure:** information architecture, page composition, navigation, content priority.
3. **Pattern family:** layout, navigation, interaction, motion, typography, feedback, spatial/3D, data visualization.
4. **Exact pattern:** e.g. Bento Grid (layout), Tabs (navigation), Hover Lift (microinteraction), Coverflow (gallery), Camera Dolly (camera movement), Scrollytelling (scroll narrative).
5. **Behavior contract:** input trigger; affected elements; origin; X/Y/Z movement; rotation; scale; duration; easing; repeat/snap; exit/reverse; touch/keyboard/reduced-motion fallback.
6. **Implementation:** choose CSS transitions, Web Animations API, GSAP or Three.js only after defining behavior. Verify result visually.

## Website-type defaults (starting points, not prescriptions)

| Website | Layout/navigation | Interaction/motion |
| --- | --- | --- |
| Portfolio | Editorial/asymmetric grid, project index | Staggered reveal, project gallery, restrained hover |
| SaaS/dashboard | App shell, sidebar, responsive data grid | State feedback, skeleton, subtle transitions |
| Commerce | Product grid, filters, gallery | Image zoom, gallery controls, optional product 3D |
| Editorial | Reading column, table of contents | Sticky sections, selective scroll narrative |
| Immersive experience | Scene-based layout, clear navigation fallback | Camera movement, WebGL, scroll scrubbing where justified |

## Motion vocabulary precision

Use `motion-catalog-and-selection.md` as the authoritative motion taxonomy and naming guide; `effect-implementation-recipes.md` owns implementation choices. Do not redefine motion names in this spacing/pattern reference.

## Spacing system

Use `8px` as the base unit and `4px` for dense micro-spacing. This is a design convention, not a universal standard. Existing project tokens take precedence if coherent.

| Token | Value | Typical use |
| --- | --- | --- |
| space-0 | 0px | No gap |
| space-1 | 4px | Icon/label, compact inline separation |
| space-2 | 8px | Tight internal gap |
| space-3 | 12px | Compact component padding |
| space-4 | 16px | Standard card/control padding, field gaps |
| space-5 | 24px | Card padding, group separation |
| space-6 | 32px | Content blocks, grid gutters |
| space-7 | 48px | Section inner spacing |
| space-8 | 64px | Major section separation |
| space-9 | 96px | Large desktop section rhythm |

Example CSS tokens:

```css
:root {
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-5: 24px;
  --space-6: 32px;
  --space-7: 48px;
  --space-8: 64px;
  --space-9: 96px;
}
```

## Component sizing rules

- Set consistent control heights per density (for example 32px compact, 40px default, 48px prominent). Do not force these values if the existing system defines others.
- Ensure touch targets are usable: target at least 44x44 CSS px for common touch controls where feasible; WCAG 2.2 AA minimum target size is 24x24 CSS px with specified exceptions/spacing provisions.
- Use 4–8px for icon-to-label gaps; 8–16px for other compact internal gaps; 16–24px for card padding; 24–32px for component groups; 48/64/96px for section rhythm. The authoritative component-level sizing contract is in `design-tokens-and-components.md`.
- Keep content width bounded; use fluid grids, minmax and clamp where appropriate. Avoid full-width text lines and oversized icons.
- Prefer `gap` and container padding over ad-hoc child margins. Use one spacing owner per relationship to avoid doubled spacing.
- Preserve text legibility under zoom, translation and localization. Validate narrow landscape as well as portrait if relevant.

## Pattern decision record

For each section write:

`Section | User goal | Layout pattern | Interaction pattern | Motion name | Trigger | Motion spec | Spacing tokens | Mobile/reduced-motion fallback | Evidence`

Reject a pattern if it obscures the main action, causes layout shifts, adds excessive scroll distance, breaks keyboard access, or cannot meet device performance needs. Test actual behavior rather than relying only on screenshots.
