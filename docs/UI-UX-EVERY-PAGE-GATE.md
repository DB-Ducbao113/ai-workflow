# Universal user-facing page UX gate

**Policy owner:** Orchestrator with UI/UX Design (Gate 3), Developer (Gate 5)
and independent QA (Gate 7). **Applies to every new or edited user-visible
page, route, local `file://` prototype, dashboard, tool, modal, form,
document-rendering UI and static web artifact.** A throwaway prototype is
not exempt. Non-UI backend changes are out of scope.

## Enforcement

1. **Before implementation:** state the user's actual first-use goal, the
   primary action, information hierarchy, target platform, approved brand
   constraints and the expected route/navigation. Consult at least three
   relevant real shipped interfaces or patterns when the design scope
   requires research. Record source and pattern without copying branding.
2. **Design-first checkpoint:** produce a visible screenshot or working demo
   and obtain the required direction approval before expanding creative
   scope. A correction inside an existing direction may use the accepted
   UI brief and reproduce the defect instead.
3. **Every clickable-looking element must work.** A button, select, tab,
   link, menu, slider or chart selection needs a real state change, focus
   behavior and feedback. Demo-only actions must clearly say so, rather
   than simulating a real account/data mutation. Static specimens must not
   pose as actionable controls.
4. **All five states:** default, loading, empty, error and success must be
   specified and examined. When a self-contained page loads synchronously,
   a justified `NOT_APPLICABLE` for network loading is allowed, but missing
   script/assets and invalid user input still need understandable recovery.
   Never display a blank canvas for a startup failure.
5. **Micro-UX / information hierarchy:** the user can identify the first
   step in 3 seconds; related controls are grouped; advanced options
   are progressively disclosed; text and labels are legible; icons
   match the shared design system; no fake arrows, links, button states,
   decorative data or ambiguous visual encodings.
6. **Accessibility:** keyboard access, meaningful labels, robust focus
   visibility, contrast, 200% text enlargement, reduced motion and
   assistive-technology semantics are explicitly verified where applicable.
   Colors/patterns must not be the sole way to distinguish chart categories.
   **Motion is a reviewable requirement for stateful interfaces:** document
   which state changes are intentionally animated, with duration, easing
   and purpose; distinguish direct-manipulation immediate response from
   transitioned state changes. Verify at least one real intermediate
   animation frame, rapid repeated interactions, and a separate
   `prefers-reduced-motion: reduce` outcome. An animation-free design may
   be correct only when the documented interaction model calls for
   instantaneous feedback; do not omit transitions by accident.
7. **Real browser evidence:** check the final actual asset, not only unit
   tests or design tokens. Minimum local web widths are 320, 390 and
   1440 CSS px unless the project specifies a different device matrix.
   Inspect screenshots and calculated layout for overlap/clipping and
   errors. For local HTML, test the user's `file://` opening path,
   including when JS/CSS assets are unavailable.
8. **Closure:** document a page-level coverage matrix, reproduce prior
   UI defects, inspect the repaired images, preserve user decision
   boundaries, and do not mark UX visually approved based solely on an
   automatic test's PASS count. If independent review/user direction
   acceptance is pending, report that state explicitly.
9. **Protected design and source assets:** follow
   [mandatory design IP protection](DESIGN-IP-PROTECTION.md). Every
   design preview must carry a non-obstructive owner-identified
   copyright/confidential watermark; distinguish private, shareable
   redacted and production builds. Never ship private snippets, source
   maps, secrets, original models, internal file paths or proprietary
   data through a public preview. Verify the actual exported artifact
   and record the `ip_protection` field in the UX review. A watermark
   is not a security boundary and cannot make browser-delivered code
   uncopyable.

## Model checkable artifact

For the actual in-scope UI, carry the design owner's
[frontend coverage, compatibility and motion contract](../skills/ui-ux-design/references/frontend-quality.md)
into the existing page-level coverage matrix. Include the applicable
[UX writing](../skills/ui-ux-design/references/ux-writing.md) and
[Android design](../skills/ui-ux-design/references/android-design.md) decisions.
The widths above and the UI evidence manifest are minimum capture evidence,
not a substitute for declared browsers/OS versions, breakpoint boundaries,
zoom/text settings, supported locales or interaction/recovery states.

For UI tasks, use
`templates/UI-UX-PAGE-REVIEW.template.json` to create a review ledger,
then run:

```bash
python3 scripts/verify-page-ux.py tasks/<task>/UX_REVIEW.json
```

The checker verifies the report's required fields, relevant status
coverage and screenshot artifact existence. It does **not** substitute for
looking at screenshots or for the independent reviewer. A missing item,
open P1 visual defect or unsigned visual decision fails the gate.

## Why this is mandatory

The December 2026 Chroma Studio episode showed the failure mode: the
color engine and 200+ tests passed, but real first-use affordances, tiny
labels, visual identity of bar markers, startup recovery, preset chevrons
and UX hierarchy were still flawed. Do not equate a functional green
suite, 18/18 role contrast values or a rendered screenshot with a
finished user experience.

## Reference patterns

- [Material Design 3 semantic color roles / tonal palettes](https://developer.android.com/develop/ui/compose/designsystems/material3):
  consistent role names and contrasting foregrounds.
- [Adobe Color harmony wheel](https://color.adobe.com/create/color-wheel):
  accessible exploration of analogous/complementary/triadic relationships.
- [Coolors: generating a palette and locking colors](https://coolors-help.zendesk.com/hc/en-us/articles/360010581980-Generate-a-palette):
  direct color manipulation and preserving deliberate decisions.
- [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/):
  accessibility requirements, including contrast, focus and target sizes.

These are design **patterns**, not vendor endorsements of this
implementation or proof that each current screen passes WCAG.
