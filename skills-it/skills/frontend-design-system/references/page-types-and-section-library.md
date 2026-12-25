# Page archetypes and section library

## Common pages
- Marketing home: global header, hero, credibility, features, proof/demo, FAQ, conversion, footer.
- Portfolio: identity, selected work, case studies, capabilities, about, contact.
- Product detail: breadcrumbs, gallery, title/price/availability, options, CTA, specifications, reviews, related items.
- Catalog/search: search, filters, sort, results, pagination, empty/error states.
- Blog/article: article header, byline, body, media, table of contents, related content, footer.
- SaaS dashboard: app shell, page heading/actions, filters, KPI/data, drilldown, feedback states.
- Documentation: docs sidebar, search, breadcrumbs, article, on-page TOC, next/previous.
- Auth/onboarding: focused shell, progress, form, validation, recovery, legal.
- Checkout/booking: progress, details, review, confirmation, error/retry; minimize distractions.
- Community/profile: identity, activity, content feeds, filters, follow actions, moderation states.
- Immersive story: intro, chapters, media, narrative transitions, accessible fallback navigation.

## Section decision process
For each page identify user intent, must-know information, must-do action, supporting proof and optional detail. Order sections according to the user's decision path. Reuse shared shell components but avoid inserting a full marketing footer into focused application screens.

## Section library
Header, announcement bar, breadcrumb, hero, value proposition, feature grid, benefit split, stats, logo cloud, case study, gallery, carousel, product detail, pricing, comparison, timeline, how-it-works, testimonials, FAQ, newsletter, lead form, contact, map, CTA, related content, footer, aside, modal/drawer and feedback layers.

For each section define content contract, semantic heading, primary action, grid/container width, spacing, responsive stacking, states, optional motion and evidence. Avoid repeated CTAs without a clear decision-stage reason.

## Navigation models
Top navigation for few destinations; sidebar for complex apps/docs; tabs for peer views; breadcrumbs for deep hierarchies; stepper for ordered tasks; mega menu only for broad navigation. Distinguish in-page anchor navigation from route navigation. Mobile navigation must be operable without hover.

## Layout pattern selection
Single-column reading; split hero; asymmetric/editorial grid; bento; masonry; master-detail; sticky aside; full-bleed media; dense data table; responsive cards; step-by-step flow. Pick based on content density and tasks. Decorative geometry must not dictate semantic content order.
