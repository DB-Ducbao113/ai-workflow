# Content strategy, user journeys and state modeling

## Content inventory
For each route identify audience, job-to-be-done, main question, primary CTA, secondary CTA, proof required, key entities, content owner and source of truth. Avoid placeholder claims and invented testimonials, metrics, pricing or certifications.

## Information architecture
Create sitemap, navigation taxonomy, search/filter behavior, page hierarchy and breadcrumbs where needed. Use familiar labels; distinguish primary and secondary navigation. Write section headings that communicate substance rather than generic slogans.

## User journey mapping
Map entry point → user intent → discovery → decision → action → confirmation/recovery. Include mobile and keyboard flows, first-time vs returning users, logged-out vs authenticated states and error paths.

## State machine per interactive component
Define idle, hover, focus, pressed, loading, success, error, disabled, empty and selected where relevant. Define transitions and asynchronous behavior. For forms: field validation, server errors, retry, duplicate submission protection, success confirmation and focus management.

## UX writing
Prefer concise, action-specific labels. Explain consequences for destructive actions. Write helpful empty states and errors with a recovery path. Ensure links say where they lead; do not use vague 'click here'. Distinguish navigation links from action buttons.

## SEO and semantics
For public pages, define page title, description, H1, canonical strategy, metadata, alt text, internal links and structured data only when relevant. Avoid duplicate H1s or headings chosen purely for visual size.

## Required outputs
```text
Route | Audience | Primary job | Main CTA | Section order | Proof | Key states | Source
Flow | Trigger | Transition | Loading | Error recovery | Success | Accessibility
```
