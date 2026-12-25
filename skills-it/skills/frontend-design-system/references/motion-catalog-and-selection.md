# Motion taxonomy and selection

## Taxonomy
1. Microinteraction: hover lift, press feedback, magnetic cursor, tilt, ripple, toggle transitions.
2. Navigation: menu reveal, drawer slide, tab indicator, shared-element transition, page wipe.
3. Entrance/reveal: fade, slide, scale, stagger, mask reveal, clip-path reveal.
4. Gallery: coverflow, horizontal carousel, cylinder carousel, orbit gallery, infinite marquee.
5. Scroll: parallax, scroll pinning, scrubbed timeline, sticky stacking cards, scrollytelling.
6. Camera/spatial: dolly, orbit, truck, pan, zoom, fly-through, Z-axis traversal.
7. Geometry/procedural: Möbius strip rotation, helix motion, parametric ribbon, particles, noise fields, shader displacement.
8. Typography: split-text reveal, kinetic typography, text scramble, variable-font animation.
9. Feedback: progress, loading, success, error, drag feedback, reorder animation.
10. Ambient: floating, breathing, looping rotation, subtle background motion.

Some names describe objects rather than motion: Möbius Band is geometry. Depth Run is ambiguous and must be described as camera or depth movement with concrete parameters. Distinguish widely used names from invented marketing labels.

## Selection rubric
For each proposed animation score: task clarity, information hierarchy, brand fit, input discoverability, accessibility, runtime cost. Reject decorative motion that competes with primary actions or slows routine workflows. Limit simultaneous high-salience effects; avoid scroll hijacking.

## Motion specification
```text
Name | pattern family | goal | target | trigger | axis/origin | start/end transforms
duration | easing | delay/stagger | repeat | cancel/reverse | touch/keyboard
reduced-motion fallback | implementation | acceptance evidence
```
Example Hover Lift: pointer enter -> translateY(-4px) and shadow increase over 180ms ease-out; pointer leave reverses; focus-visible retains visible outline; touch uses pressed feedback; reduced-motion uses shadow-only or no transform.

Example Coverflow: selected card front and centered; side cards rotate Y ±35deg, translate Z -80px and scale 0.9; 400ms ease-out, snap one card per gesture; keyboard arrow navigation and reduced-motion flat carousel. Values are examples to tune against actual design.

## Implementation
CSS transitions for simple state changes; Web Animations API or GSAP for sequenced timelines; Three.js/WebGL only when real spatial rendering is necessary. Use transforms/opacity when possible, avoid layout thrashing and measure performance. Animate meaningful state changes, not arbitrary timers.
