# Website anatomy, page composition and semantic structure

## Core principle

A website is composed of a shared application/site shell, page-specific content, and conditional UI layers. Do not assume every page needs every section. Select sections from user tasks and content, then determine order and visual hierarchy before animation.

## 1. Structural hierarchy

```text
Website / Application
├── Global shell (shared across routes)
│   ├── Utility bar / announcement bar (optional)
│   ├── Site header
│   │   ├── Brand / logo
│   │   ├── Primary navigation
│   │   ├── Search / account / language / theme (as needed)
│   │   └── Mobile navigation trigger (as needed)
│   ├── Main content (one primary <main> landmark per page)
│   │   ├── Breadcrumbs (for hierarchical navigation, optional)
│   │   ├── Page title / introduction / hero (according to page type)
│   │   ├── Page-specific sections in a purposeful order
│   │   └── Contextual call to action / next step (optional)
│   └── Site footer
│       ├── Brand / short description (optional)
│       ├── Secondary navigation / resources
│       ├── Contact / social / legal links (as relevant)
│       └── Copyright / locale / preferences (as relevant)
└── Conditional UI layers
    ├── Dialogs / drawers / popovers / tooltips
    ├── Toasts / banners / alerts
    ├── Cookie/privacy preferences (where applicable)
    └── Loading / empty / error / offline states
```

Use semantic HTML: `<header>`, `<nav aria-label="...">`, `<main>`, `<section aria-labelledby="...">` when named, `<article>` for self-contained content, `<aside>` for complementary content, `<footer>`. Multiple header/footer elements are legal in nested contexts. A `section` should have a meaningful heading when used as a named region; do not wrap every decorative div in a section. Provide a skip link and sensible heading order. Only one page-level main landmark.

## 2. Page types and section selection

Use `page-types-and-section-library.md` as the single source for page archetypes, section vocabulary, navigation models and layout patterns. This file owns only the semantic shell, nested anatomy and composition contract. Do not reproduce page-type inventories here.

## 3. Nested component anatomy

```text
Page
└── Section (section padding, background, heading, content width)
    └── Container (max width, horizontal gutters)
        ├── Section header (eyebrow, heading, description, optional action)
        └── Layout primitive (grid / stack / flex / split)
            └── Component (card / form / media / button group)
                ├── Content (icon, label, title, body, metadata)
                ├── Actions (button, link, menu)
                └── States (hover, focus, pressed, disabled, loading, error)
```

Spacing ownership: page/section owns vertical rhythm; container owns horizontal gutters; grid/stack owns inter-component gap; component owns internal padding; typography owns line-height. Avoid double margins from both parent and child. Use the spacing scale in `pattern-selection-and-spacing.md` (8/16/24/32/48/64/96px, with 4/12px half steps).

## 4. Composition decisions before implementation

For each route record:

`Page | Primary user goal | Global shell | Required sections | Section order | Main CTA | Layout pattern | Spacing tokens | Responsive changes | Empty/loading/error states`

For each section record:

`Section | Content purpose | Heading level | Container width | Columns | Component inventory | Padding/gap | Motion pattern (if useful) | Mobile behavior`

Decide explicitly: content-first vs visual-first; one vs two columns; full-bleed vs contained; fixed/sticky vs static header; sidebar vs top navigation; cards vs list vs table; section background alternation; visual density; breakpoint stacking; whether footer and overlays are needed.

## 5. Validation gate

- Confirm all primary tasks have a clear path and all navigation destinations exist.
- Confirm one main landmark, meaningful headings, skip navigation, focus order and semantic elements.
- Verify section order tells a coherent story and does not duplicate CTAs or content unnecessarily.
- Verify shared header/footer are consistent across routes, without forcing a marketing shell onto task-focused app screens.
- Check desktop, tablet, mobile portrait and relevant landscape layouts for overflow, overlap, gutters, section rhythm and touch target size.
- Verify responsive navigation, dialogs, drawers, loading/empty/error states, keyboard access and reduced motion.
- Compare actual rendered viewport against approved references; adjust layout and spacing before decorative animation.
