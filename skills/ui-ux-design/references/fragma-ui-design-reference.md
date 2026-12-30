# Fragma UI — targeted frontend design reference

Source: https://github.com/minh-kendo25/Fragma-UI (official gallery https://fragmaui.io.vn/). Reviewed 2026-12-28 against GitHub README, CHANGELOG and catalog structure. Upstream README advertises **510 interactive React/TypeScript examples**; site search indexing may lag. MIT code license; third-party fonts/photos/dependencies retain their own licenses. This is a design-learning reference, not a vendored component library or a promise of production readiness.

## What to learn and when

| User need | Relevant Fragma UI patterns | What to extract |
| --- | --- | --- |
| Navigation and compact layouts | Liquid Dock, Sliding Tabs, Index Header, Command Deck | Clear selected state, meaningful motion, touch and keyboard behavior, efficient use of space |
| Work apps and dashboards | Sprint Relay, Node Loom, Expense Inbox, Savings Pots; search `rc26` for 77 work-app additions | Dense-but-readable information hierarchy, actions near their data, diagram relationships, state feedback |
| Commerce and product discovery | Search `product-cards` for 30 interactive product cards | Product imagery, variant selection, card interaction, feedback; replace simulated cart with real business logic |
| Forms and authentication | Login, OTP, reset and signup pieces | Grouping, inline validation, clear feedback, recoverable errors; replace demo behavior |
| Loading and failure | Loading, 404, Story Skeleton and related patterns | Stable geometry, progress meaning, recovery path, reduced-motion behavior |
| Motion and immersive visuals | Interactive backgrounds, gallery, page-turn and typography examples | Controlled visual choreography, graceful fallback, frame-budget awareness, avoid perpetual heavy effects |
| Localization | Six-language examples and large-type previews | Text expansion, font fallback, IME handling, Vietnamese diacritics, responsive typography |

## Selection and adaptation workflow

1. Read the task's current design system and actual interface constraints first. Search the upstream gallery by **part, behavior or product use case**, not by visual novelty.
2. Pick at most **three** relevant examples and record: URL/component name, observed layout, interaction trigger/state, visual strengths, accessibility/performance risks, and what must *not* be copied.
3. Distill a reusable design decision: grouping, visual rhythm, typography, motion choreography, loading/error feedback, or responsive behavior. Keep one coherent project visual identity; never mix incompatible glass, neon, skeuomorphic and editorial treatments just because each looks impressive separately.
4. If implementation is requested, use the project's own component system and state model first. Only copy upstream code when explicitly needed, with MIT notice and a dependency/license review. Gallery demos may use mock data, simulated actions and asset paths.
5. QA in the actual frontend: keyboard and touch; focus/selected/disabled/error states; mobile/tablet/desktop; reduced motion; rapid toggling; offscreen/background effects; first load; frame pacing, long tasks, image decoding, layout shifts and representative weaker hardware. A visual preview alone is not proof of smoothness.

## Anti-AI-slop gate

Reject mechanical copying of a Fragma UI demo into every screen. No default three-card sections, arbitrary glass/gradient overlays, decorative infinite animation, random icon families, inconsistent radii, or interaction without a product purpose. Distinctiveness must come from the product's information structure and coherent design language, not the quantity of effects.

## Upstream change policy

Check README/CHANGELOG and `src/registry.json` **only when updating this reference or selecting a new pattern**; do not fetch 510 component source files on every task. Review only the chosen `src/pieces/<id>.tsx` when code-level implementation is necessary. Preserve provenance and distinguish the upstream advertised count from the count verified in a local checkout. Do not automatically overwrite existing project components or import the entire gallery.
