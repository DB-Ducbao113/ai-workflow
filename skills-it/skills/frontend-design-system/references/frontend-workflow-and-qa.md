# Frontend end-to-end delivery workflow

## Phase 0: inspect
Read AGENTS.md and applicable project instructions. Inspect routes, components, design tokens, CSS framework, accessibility patterns, data dependencies, existing screenshots and known issues. Identify user-approved design references. Preserve unrelated work.

## Phase 1: requirements
Record website type, users, primary and secondary tasks, success criteria, supported viewports, accessibility, performance budget, SEO/content requirements, browser targets and constraints. Mark unknowns rather than inventing them.

## Phase 2: architecture
Produce sitemap/routes, information hierarchy, page anatomy map, shared shell boundaries, section ordering and state diagrams. Decide navigation and responsive layouts before styling.

## Phase 3: design decisions
Use `design-decision-gates-and-coverage.md` for the single page-level coverage checklist. Consult specialist references for page types, art direction, color, iconography, materials, tokens and motion; do not duplicate their catalogs in this workflow. Record exact effect behavior, selected libraries and evidence for each decision.

## Phase 4: implementation
Build semantic HTML and reusable components. Use existing design system and framework. Implement states and real actions, forms and validation, keyboard behavior, motion fallback and content. Keep changes modular.

## Phase 5: verification
- Static: build, typecheck, lint, relevant tests and dead-link checks.
- Functional: primary journeys, buttons/links, forms, loading/empty/error, route transitions.
- Visual: mobile/tablet/desktop/landscape, section rhythm, alignment, overflow, crop, typography, icon consistency.
- Accessibility: landmarks, headings, keyboard, focus, labels, contrast, zoom, reduced motion.
- Performance: image optimization, lazy loading, JS bundle, layout shifts, animation smoothness, web vitals where measured.
- SEO/content (public sites): title, description, canonical strategy, structured data when appropriate, robots/indexing and content accuracy.
- Security/privacy: safe rendering, validated inputs, no secrets in client code, consent behavior when applicable.

## Delivery gates (execution checkpoints, distinct from design selection gates)
Gate A: sitemap, page anatomy and user journey approved or clearly documented.
Gate B: design tokens, layout and section patterns defined.
Gate C: components and interactions complete with states.
Gate D: real browser QA passes on target devices and accessible input.
Gate E: final handoff includes changed files, checks, screenshots/evidence, remaining issues and risk.

Do not mark complete based solely on code compilation or static screenshots. Do not claim a test ran without tool evidence. Do not remove existing animations or redesign unrelated sections without authorization.

## Handoff template
```text
Goal:
Pages/routes:
Page anatomy and section order:
Patterns selected (and why):
Design tokens / spacing:
Components and interaction states:
Responsive and accessibility:
Verification commands and actual results:
Visual evidence:
Remaining defects / constraints:
```
