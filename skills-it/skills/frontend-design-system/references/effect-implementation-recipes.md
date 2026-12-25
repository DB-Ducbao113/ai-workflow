# Effect implementation recipes and fallback contracts

## Pattern → candidate technology → validation
| Effect | Preferred starting point | Escalation | Acceptance |
| --- | --- | --- | --- |
| Hover lift, button press | CSS transform/transition | animation library for coordinated sequences | focus visible, touch press, reduced motion |
| Fade/slide/stagger reveal | CSS or IntersectionObserver | Motion/GSAP for orchestrated timelines | content accessible with JS/motion off |
| Coverflow gallery | CSS 3D transforms + accessible carousel logic | motion runtime for spring physics | keyboard arrows, touch swipe, snap, readable cards |
| Scroll-linked progress | CSS scroll-driven animation where supported | GSAP ScrollTrigger | no scroll hijacking, support fallback |
| Sticky stacking cards | CSS position: sticky | timeline library for complex interpolation | no overlap at narrow viewports |
| Marquee | CSS animation | animation runtime if interactive | pause/reduced-motion, no essential content hidden |
| Frosted glass | CSS backdrop-filter and tinted background | custom filters if necessary | legibility over worst-case background, opaque fallback |
| Liquid-glass-like surface | CSS layered translucency/highlights for approximation | SVG filters or shader for deliberate distortion/refraction | specify exact visual result, no claim of physical refraction from blur |
| Aurora/gradient mesh | CSS gradients or static media | Canvas/WebGL for interactive shader | low-end device fallback and restrained color |
| Magnetic button/cursor | pointer-driven transforms | motion runtime for spring response | disable on touch, keyboard equivalent action |
| Text scramble / split reveal | DOM/CSS with intact accessible text | specialized animation library | readable without JS, no screen-reader repetition |
| 3D model viewer | existing 3D viewer or Three.js | React Three Fiber in React | poster/fallback, controls, load budget |
| Camera dolly/orbit | Three.js camera transforms | timeline integration | motion sickness consideration, controls and fallback |
| Charts | existing chart package | D3/custom rendering for bespoke behavior | table/text alternative, labels, keyboard where interactive |

## Recipe format
```text
Effect:
User purpose:
Visual reference:
Target component/section:
Start / active / end state:
Trigger and reverse:
Geometry (X/Y/Z, scale, rotate, clip):
Color/material/light:
Duration/easing/stagger:
Technology candidates:
Browser support / feature detection:
Touch/keyboard/reduced-motion/reduced-transparency:
Performance budget and fallback:
Acceptance tests:
```

## Liquid glass example decision
Floating navigation over image hero: use a readable tinted surface, blur, subtle edge highlight and shadow; specify tokens and compare over light/dark imagery. If actual image refraction is a hard requirement, prototype SVG or shader separately, benchmark performance, and provide opaque fallback. Do not label backdrop-filter alone as full refraction.

## Avoid false equivalence
Inspiration galleries, demos and effect names are not implementation specs. An effect with the same name can differ substantially in rendering, interaction and licensing. Always inspect code, behavior and license before reuse.
