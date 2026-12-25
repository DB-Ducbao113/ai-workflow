# Responsive, accessibility and interaction standards

## Responsive design
Design content-first and mobile-first where feasible. Choose breakpoints from actual layout failures, not device marketing names. Typical testing widths: 320, 375/390, 768, 1024, 1280, 1440 and ultrawide; also test narrow landscape and zoom. A breakpoint is a change in composition, not only font size.

Check: navigation collapse, column stacking, media crop, fixed/sticky UI, horizontal overflow, touch affordances, safe-area insets, virtual keyboard, orientation, reduced data, low-powered devices. On mobile, do not simulate hover-only functionality; provide tap/keyboard equivalents.

## Accessibility gates
- Semantic landmarks, meaningful headings, one main landmark and skip-to-content.
- Keyboard reachable controls, visible focus, logical tab order and no keyboard traps.
- Native form labels, validation messages and error recovery; avoid placeholder-only labels.
- Text contrast at least 4.5:1 normal and 3:1 large text; essential non-text UI at least 3:1 where WCAG requires.
- WCAG 2.2 AA target-size minimum is 24x24 CSS px with exceptions; aim for ~44x44 for comfortable touch when practical.
- Content remains usable at 200% text resize and 400% zoom/reflow where applicable.
- Provide alt text for meaningful images, decorative alt empty; captions/transcripts for relevant media.
- Respect prefers-reduced-motion; avoid flashing and nonessential continuous movement.
- Announce dynamic status updates appropriately without flooding assistive technology.
- Use ARIA only when native HTML cannot express the needed behavior.

## Interaction contract
Every control has default, hover where relevant, focus-visible, pressed, selected, disabled and loading states as applicable. Overlays require focus management, Escape behavior, restore focus and appropriate scroll locking. Navigation has active/current indication and predictable back behavior. Empty/error states explain recovery actions.

## Internationalization and content stress
Test long headings, long translated labels, RTL when supported, varying date/number formats, missing images, very large data, empty states and network errors. Never rely on color alone to convey meaning.

## Responsive QA matrix
```text
Route | viewport | orientation | keyboard | touch | zoom | reduced motion | contrast | overflow | result
```
Capture actual rendered evidence for failures and fixes; screenshots alone do not verify keyboard behavior.
