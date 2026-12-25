---
name: frontend-design-system
description: Select frontend layout, interaction and motion patterns by page purpose, then enforce spacing, component sizing, responsive behavior and visual QA. Use before designing or modifying web frontend pages.
---

# Frontend design system and pattern selection

Before implementing a page, read `references/frontend-workflow-and-qa.md`, `references/page-anatomy-and-composition.md`, `references/pattern-selection-and-spacing.md`, and `references/design-decision-gates-and-coverage.md`. When choosing or implementing any external library, snippet, visual effect or component kit, read `references/library-ecosystem-and-selection.md` and `references/effect-implementation-recipes.md` before installing or copying code. For any visual redesign, also read `references/color-system-and-palette-selection.md` and `references/visual-materials-and-effects.md`. Load other references for relevant work. Inspect the existing UI, styles, components, routes, design tokens and applicable AGENTS.md first. Preserve established design language unless redesign is requested.

## Required workflow

1. Define page type, target audience, primary task, content hierarchy, device targets and performance/accessibility constraints. Record content sources, user journeys and key interaction states.
2. Build a page anatomy map: site shell, header, navigation, main, page-specific sections, footer, and conditional overlays. Identify required, optional, and intentionally absent regions. Choose layout/navigation patterns before motion patterns.
3. Establish art direction and visual hierarchy from approved references. Decompose references into structure, geometry, typography, imagery and behavior before selecting effects. For each section, document pattern category, exact pattern name, user benefit, trigger, axis/direction, duration, easing, interaction states and fallback. Distinguish standard terms from descriptive labels; do not infer motion from an ambiguous name.
4. Choose and document semantic palette, light/dark themes, typography, imagery, iconography and visual materials (solid, glass, liquid glass, etc.) using explicit selection gates. For icons, read `references/iconography-system-and-libraries.md` and `references/icon-acquisition-and-use-cases.md` before selecting, downloading, installing or replacing glyphs. Document exact source, retrieval method, purpose and license. Establish tokens for spacing, type, radii, colors, elevations, component dimensions and breakpoints. Reuse project tokens when present. Apply an 8px base spacing scale with 4px half-step as described in the reference; avoid arbitrary values.
5. Choose implementation technology by auditing installed libraries first, comparing native/browser APIs and external candidates, reviewing official docs, compatibility, licensing, security, accessibility, performance and maintenance. Prototype before adding dependencies. Create or adjust reusable components with explicit padding, gap, min/max widths, responsive behavior, keyboard focus, loading, error, empty and disabled states as applicable.
6. Implement motion only when it clarifies hierarchy, feedback, navigation or storytelling. Support `prefers-reduced-motion`; keep navigation and content accessible without animation.
7. Validate in a real browser at mobile, tablet and desktop sizes. Check alignment, text overflow, tap targets, contrast, keyboard operation, scroll behavior, reduced motion, content accuracy, asset rights and measured performance. Compare to references at matching viewports and interaction states; iterate.

## Deliverables

- Section-by-section pattern selection matrix and rationale.
- Page anatomy and section-order map, including semantic landmarks and reusable shell boundaries.
- Spacing/component token table, including 8/16/24/32/48/64px examples.
- Component inventory and state coverage.
- Actual viewport verification and unresolved findings.
- Art-direction brief, reference decomposition and fidelity comparison.
- User-flow/state map, content inventory and asset/performance checks.
- Color/material decision records, fallback rules and completed design coverage checklist.
- Library/source selection record, tested version, license, integration cost, proof-of-concept and fallback.
- Icon family decision, semantic icon inventory, size/stroke tokens, labels and icon QA.

## Reference library

- `references/page-anatomy-and-composition.md`: site shell, landmarks, section anatomy, page hierarchy.
- `references/page-types-and-section-library.md`: page archetypes, section vocabulary, navigation and layout selection.
- `references/pattern-selection-and-spacing.md`: pattern selection and base spacing scale.
- `references/design-tokens-and-components.md`: token layers, typography, component inventory and state contracts.
- `references/motion-catalog-and-selection.md`: motion taxonomy, terminology, exact behavior specification.
- `references/responsive-accessibility.md`: responsive rules, keyboard, semantics, zoom and reduced motion.
- `references/frontend-workflow-and-qa.md`: delivery phases, QA gates and handoff.
- `references/art-direction-and-visual-composition.md`: brand direction, visual hierarchy, grid and compositional rhythm.
- `references/reference-analysis-and-fidelity.md`: reference decomposition, behavior analysis, fidelity verification and change governance.
- `references/content-strategy-and-user-flows.md`: content architecture, UX writing, user journeys and state models.
- `references/assets-performance-and-delivery.md`: asset handling, media direction, measured performance and release checks.
- `references/color-system-and-palette-selection.md`: palette strategy, semantic color roles, themes and contrast checks.
- `references/visual-materials-and-effects.md`: glass/liquid-glass, frosted surfaces, gradients, textures, glow and material selection.
- `references/design-decision-gates-and-coverage.md`: complete decision chain, component cards, selection gates and audit checklist.
- `references/library-ecosystem-and-selection.md`: source directory, classification, due diligence and package selection.
- `references/effect-implementation-recipes.md`: mapping from named effects to implementation approaches and QA.
- `references/iconography-system-and-libraries.md`: icon libraries, visual language, semantic selection, sizing, accessibility and QA.
- `references/icon-acquisition-and-use-cases.md`: where/how to obtain icons, installation and SVG workflows, provider-by-provider use cases and examples.

Do not add 3D, parallax or large animations merely to make the page look elaborate. Do not delete existing effects without authorization. Avoid mixing unrelated spacing systems or oversized components.
