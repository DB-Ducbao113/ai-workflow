# Design decision gates, coverage matrix and audit

## Decision chain (mandatory before coding)
```text
User/job → content and information architecture → page anatomy and section order
→ visual hierarchy and composition → art direction → palette and semantic colors
→ typography and imagery → materials/surfaces (glass, solid, metal, grain)
→ layout and spacing tokens → component variants and states
→ interaction patterns → motion behaviors → implementation technology
→ responsive/accessibility/performance validation → visual fidelity → handoff
```
The order may iterate; record decisions explicitly and do not skip upstream dependencies.

## Page-level decision checklist (coverage index; details live in specialist references)
- [ ] User goal, key journey, CTA and content sources
- [ ] Sitemap, route structure, global shell and section anatomy
- [ ] Reference analysis, art direction, visual hierarchy and focal points
- [ ] Palette selection with light/dark semantics and verified contrast
- [ ] Typography scale, font usage, icon family, image/3D art direction
- [ ] Material/surface treatment (including glass decision and fallback)
- [ ] Container widths, grid, spacing 4/8/12/16/24/32/48/64/96px, responsive density
- [ ] Component inventory, sizes, variants and complete interaction states
- [ ] Navigation, forms, overlays, keyboard/focus and error recovery
- [ ] Motion taxonomy, exact trigger/axis/timing/easing and reduced-motion behavior
- [ ] Responsive mobile/tablet/desktop and narrow landscape
- [ ] SEO/content, privacy/security, performance and asset licenses where relevant
- [ ] Real-browser QA and visual/behavioral reference comparison
- [ ] Change governance, approval boundaries and handoff evidence

## Component decision card
```text
Component | Purpose | Content | Semantics | Variant | Size | Padding | Gap
Color role | Material | Border/radius | Elevation | Typography | Icon
Default/hover/focus/active/disabled/loading/error states
Interaction and motion | Responsive | Keyboard/touch | Fallback | Evidence
```

## Selection gates
- **Gate 1 — Functional:** Does the pattern make the task easier and clarify action?
- **Gate 2 — Brand:** Does it fit art direction and existing design language?
- **Gate 3 — Visual:** Does it support hierarchy, spacing, contrast and readability?
- **Gate 4 — Feasibility:** Can it work on required devices and browser engines?
- **Gate 5 — Inclusive:** Keyboard, screen readers, zoom, reduced motion/transparency?
- **Gate 6 — Performance:** Are cost and fallbacks acceptable and measured?
- **Gate 7 — Fidelity:** Does real behavior match the approved reference/spec?
A failed gate requires revision, explicit documented exception, or rejection.

## Honest completion criteria
Document coverage for every route and relevant component. 'Not applicable' is valid only with a reason. A skill file existing does not prove runtime enforcement. No claim of zero omissions is possible without testing representative projects, auditing implementation and maintaining the catalog as browsers/design conventions evolve.
