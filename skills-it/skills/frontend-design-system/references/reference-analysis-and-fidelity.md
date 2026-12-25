# Reference research, decomposition and design-to-code fidelity

## Reference analysis workflow
1. Collect authorized references for the same page archetype and audience; record URL, page state, viewport and date.
2. Separate structure (section order), layout (grid/width), visuals (type/color/media), interaction (hover/click/scroll), and motion (camera/axis/easing).
3. Identify what is reusable as a pattern versus what is unique copyrighted artwork, brand or content. Do not copy protected assets or brand identities without rights.
4. Name the pattern precisely. For ambiguous names, describe geometry and transforms rather than assuming an implementation.
5. Extract measurable constraints: content width, gutters, columns, card aspect ratio, type scale, spacing, header height, breakpoints, animation trigger, distance, duration and easing.
6. Document what to reproduce, what to adapt and what to avoid; preserve user's existing design unless authorized to change it.
7. Implement a small representative section and compare against the reference before scaling to the whole page.

## Fidelity matrix
```text
Reference | Target route | Viewport | Section | Layout geometry | Typography
Color | Media crop | Component states | Motion behavior | Known differences | Status
```

## QA procedure
Use side-by-side screenshots at identical viewport sizes and states; compare alignment, spacing, type wrapping, cropping, shadows and section height. For motion compare recorded interaction or manual playback: start state, trigger, intermediate frames, end state, reverse behavior and reduced-motion fallback. Pixel-perfect matching is not universally appropriate when fonts, content or devices differ. Do not claim percentage fidelity without a defined measurement method.

## Governance
No deleting existing sections, effects or assets without authorization. No replacing an approved layout with a new design direction silently. Preserve working interactions, route behavior and content. Track changed files and before/after evidence. Do not leave uncontrolled screenshot dumps; use an intentional evidence directory and remove temporary captures only when permitted.
