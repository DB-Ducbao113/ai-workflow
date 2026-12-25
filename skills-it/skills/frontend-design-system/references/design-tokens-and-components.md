# Design tokens and component architecture

## Token layers
Define primitive tokens (raw values), semantic tokens (purpose), component tokens (specific use). Prefer existing tokens. Do not hardcode unrelated one-off values.

| Domain | Primitive examples | Semantic use |
| --- | --- | --- |
| Spacing | 0,4,8,12,16,24,32,48,64,96px | inset, stack, inline, section |
| Typography | 12,14,16,18,20,24,32,40,48px | caption, body, label, heading, display |
| Line height | 1.2 headings, 1.4–1.6 body | readable text |
| Radius | 0,4,8,12,16,24,full | control, card, pill |
| Border | 1,2px | subtle, strong, focus |
| Elevation | none, low, medium, overlay | depth and hierarchy |
| Motion | 120,180,240,360,500ms | feedback, transition, reveal |
| Layer | base, sticky, dropdown, modal, toast | consistent stacking |

Colors must be semantic: canvas, surface, surface-raised, text-primary, text-secondary, border, interactive, success, warning, danger, focus. Define light/dark modes if required; test contrast rather than assuming token names ensure it.

## Spacing ownership and density
- Inline icon/text: 4–8px; field label/help: 4–8px; controls in group: 8–12px.
- Standard control padding: horizontal 12–16px, vertical sized for target height.
- Card inner padding: 16–24px; grid gap: 16–32px; subsection gap: 24–32px; section rhythm: 48–96px.
- Use one owner for each gap: parent layout owns sibling gap; component owns inner padding; section owns external rhythm.
- Compact, comfortable and spacious density variants must be consistent, not mixed arbitrarily.
- Avoid fixed heights for text-heavy cards. Prefer min-height and content-driven height.

## Component inventory
Primitives: button, icon button, link, badge, avatar, separator, text, heading, icon.
Inputs: text field, textarea, select, checkbox, radio, switch, slider, date picker, file upload, search.
Navigation: header, nav menu, breadcrumbs, tabs, pagination, sidebar, stepper.
Content: card, list, table, accordion, carousel, image gallery, tooltip, popover.
Feedback: alert, toast, skeleton, progress, spinner, empty state, error state.
Overlays: dialog, drawer, command menu, lightbox.
Compositions: hero, feature grid, pricing comparison, testimonial, FAQ, CTA, footer.
Only implement components required by the product; avoid building unused variants.

## Required component contract
Document purpose, semantic element, props, slots, variants, sizes, responsive behavior, focus order, keyboard controls, ARIA relationships, loading/empty/error/disabled/selected states and visual tokens. A clickable card must have one coherent interactive target; avoid nested interactive controls.

Example:
```text
Button
- variants: primary | secondary | ghost | destructive
- sizes: compact 32px | default 40px | prominent 48px
- states: default | hover | focus-visible | active | disabled | loading
- semantics: native button; type specified; accessible label for icon-only
- motion: subtle feedback, reduced-motion fallback
- spacing: 8px icon gap; 12–16px horizontal inset
```

## Typography and content
Define a type scale with heading hierarchy and responsive sizes using clamp where appropriate. Prefer 16px body as a common baseline, but preserve project requirements. Ensure body copy line lengths are comfortable (~45–75 characters for long-form content). Avoid fixed line clamps hiding essential information. Test long labels, translated text, empty strings, numbers and zoom.

## Layout foundations
Use container max widths, fluid gutters, CSS Grid/Flexbox and intrinsic sizing. Prefer minmax(0,1fr), flex-wrap, overflow handling and aspect-ratio. Do not rely on absolute positioning for primary document flow. Define section widths (narrow reading, standard content, wide showcase, full bleed) and document when each applies.
