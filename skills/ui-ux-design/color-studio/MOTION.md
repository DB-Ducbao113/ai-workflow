# Chroma Studio motion and transition contract

**Date:** December 10, 2026. **Status:** implemented; independently reviewed
visual acceptance remains pending. This is a motion repair of the existing
offline design workbench, not a new Stitch design or external dependency.

The original UI swapped many elements immediately because its renderer
replaced swatch DOM on every change, hidden tab panels skipped transitions,
and chart bars had no height transition. A few button/toast hover effects
did not constitute a coherent interface motion system.

## Timing and intent

| Trigger | Property / pattern | Timing | Why |
| --- | --- | --- | --- |
| First local page render | Hero, three guide steps and panel entrance; 10px translate + fade | 400–500ms, stagger 45–250ms | Establish hierarchy once, without looping |
| Dashboard / UI Kit / Gradient | Sliding shared tab indicator; new panel 12px lift/fade | 260ms indicator; 300ms panel | Show which surface becomes active |
| Change preview type | Height tween on live canvas | 380ms | Avoid jumping page content when panels differ in size |
| Choose a new palette / edit token | Reused color chip DOM; interpolate background color, selected swatch and preview surfaces | 340ms | Make role changes perceivable without replacing/losing focus |
| Gradient surface | Registered CSS color stops via `@property`, not a hard switch of `background-image` | 430ms | Allow smooth pastel/contrast exploration |
| Change chart period | Preserve each bar; animate actual proportional bar heights | 540ms | Make a numeric data change traceable |
| Open/close advanced settings on mobile | WAAPI height and opacity, cancel previous animation on rapid reversal | 340ms | Reveal a dense form without abrupt layout shifts |
| Controls and selection | Selected token, harmony chips, buttons, slider wheel handle | 160–260ms | Confirm state without heavy glow/pulses |
| Invalid HEX / synthetic action confirmation | Small 5px entrance and fade | 240–260ms | Draw attention to actionable feedback |
| Change mixer source or interpolation method | 4% vertical settling / opacity | 240ms | Clarify that the color blend changed |
| Direct hue-wheel / slider drag | No CSS lag while pointer is down | Immediate | Pointer must directly control the live preview |

All durations are CSS milliseconds. Timings use short ease-out curves,
mainly `cubic-bezier(.22,1,.36,1)`. No spring physics, infinite loops,
autoplay decorative videos, bounce or per-card animation that hides content.

## Technical invariants

1. Keep `#preset-strip`, `#harmony-preview`, `#tone-ramp`,
   `#gradient-cards`, and `#token-list` nodes stable between edits.
   Re-rendering them with `innerHTML` on every slider tick prevents
   interpolation and destroys keyboard focus.
2. Use Web Animations API only for transitions between actual UI states
   (panel switch and accordion), with cancellation on rapid toggles.
3. CSS palette variables update on the live preview exactly as before.
   Do not change the 21-role semantic color contract or the contrast
   arithmetic. The chart always uses its own real proportional heights.
4. While a user directly scrubs the hue wheel or slider, bypass visual
   interpolation so the colors do not trail the pointer.
5. Respect **`prefers-reduced-motion: reduce`** in both CSS and JS.
   All data updates remain correct and immediate; selected/invalid/focus
   states remain visible without animation.
6. Never rely on animated opacity for content visibility if JavaScript
   fails. The recoverable startup error must work from `file://`.
7. The UI is a local color tool and the dashboard is synthetic. Animating
   the demo does not imply real tracking, backend calls or user data.

## Executed browser acceptance

The standalone
`skills/ui-ux-design/color-studio/browser_smoke.py --file-url`
checks real Chrome:

- tab switch starts a 300ms WAAPI entrance and slides its indicator;
- preview container height transitions instead of jumping;
- rapid tab switching leaves exactly one correct visible panel;
- mobile advanced settings animate open and closed, including rapid
  reversal without stuck state;
- preset chips persist across renders and show intermediate colors;
- typed CSS gradient stops interpolate while Gradient is visible;
- period-select changes bar heights through an intermediate height;
- simulated reduced-motion disables the tab animation, chart height
  transition, accordion WAAPI and entry animation;
- functional color and export regression continues to pass;
- screenshots include 1440/390/320px and `tab-transition-mid-390.png`.

**Unverified:** native Safari, VoiceOver, actual battery/performance
measurements on physical mobile devices, user acceptance of motion
style, and a complete 200%-zoom accessibility audit. These are not
silently marked PASS.
