# Visual materials, surface treatments and effects

## Separate concepts
- **Visual style**: overall art direction (minimal, editorial, brutalist, skeuomorphic, etc.).
- **Material treatment**: how a surface looks (flat, elevated, glass, frosted, liquid glass, metallic, clay, paper).
- **Rendering effect**: blur, reflection, refraction, glow, shadow, noise, gradient, displacement.
- **Interaction pattern**: what the component does (hover lift, tabs, carousel, drag).
- **Motion behavior**: how visual properties change (spring, dissolve, camera orbit).
- **Implementation**: CSS, SVG filters, Canvas, WebGL, shaders, native APIs.
Do not treat an aesthetic label as a full interaction specification.

## Material taxonomy
| Material | Visual characteristics | Typical use | Key risk |
| --- | --- | --- | --- |
| Flat / solid | opaque, clean edges, minimal depth | dense dashboards, content | weak hierarchy if no contrast |
| Elevated / soft shadow | depth through shadows and layers | cards, menus, floating controls | excessive shadow clutter |
| Frosted glass / glassmorphism | translucent fill + backdrop blur + subtle border | floating navigation, overlays | contrast/background dependence |
| Liquid glass | glass-like refraction/distortion, highlights, translucency, responsive depth | selective floating chrome, expressive UI | legibility, GPU cost, inconsistent browser rendering |
| Neumorphism | low-contrast embossed/extruded surfaces | limited decorative controls | poor affordance and contrast |
| Skeuomorphism | physical material/real-world metaphors | specialized product experiences | visual weight and complexity |
| Claymorphism | soft, inflated 3D-like forms | playful illustrations and cards | excessive volume/density |
| Metallic / chrome | specular highlights and reflections | brand accent, 3D showcases | distracting reflections |
| Grain / paper | subtle texture/noise | editorial backgrounds | text clarity, compression |
| Gradient mesh / aurora | blended multicolor fields | hero backgrounds and ambient art | color competition, animation cost |
| Glow / neon | luminous outlines, bloom | focused highlights, immersive scenes | low contrast and visual fatigue |
| Holographic / iridescent | angle-dependent rainbow shifts | limited hero/product accents | readability and performance |

## Liquid glass selection protocol
1. Confirm user purpose: layered navigation, immersive scene controls or deliberate branded effect. Reject for dense text, critical form labels and data tables by default.
2. Define the exact material: opacity, tint, blur radius, border highlight, specular light, shadow, distortion/refraction, background sampling, corner radius and interaction response.
3. Choose the background first. Test over light, dark, colorful, moving and high-detail content; translucent material is context-dependent.
4. Specify surface hierarchy: which 1–2 component families receive glass, which remain opaque. Do not apply glass to every card.
5. Set fallbacks: opaque high-contrast fill when backdrop-filter is unsupported, transparency reduction is requested, or text contrast fails. Reduced-motion disables unnecessary reactive distortion.
6. Performance: CSS backdrop-filter approximates frosted glass, not physically correct refraction. Real refraction/distortion generally needs specialized rendering (e.g. SVG/WebGL/shader), may be expensive, and must be measured on target devices.
7. Validate focus ring, keyboard use, touch states, text contrast, scrolling, stacking contexts, clipping, and GPU/compositing behavior.

## Example material contract
```text
Component: Floating top navigation
Material: tinted frosted glass (NOT claimed physical refraction)
Backgrounds: hero image, solid page, dark section
Fill: semantic surface translucent token
Backdrop blur: tokenized, tested per device
Border: subtle 1px highlight
Shadow: low elevation
States: idle, hover, focus-visible, open, sticky/scrolled
Fallback: opaque surface with same readable foreground
Reduced transparency: opaque
Reduced motion: no animated blur/refraction
QA: contrast and legibility on worst-case background, mobile performance
```

## Style selection matrix
Evaluate: brand fit, user task clarity, visual hierarchy, background complexity, text density, browser support, performance, accessibility, maintainability. Record accepted/rejected options and reason. Effects must not dictate layout or obscure information.
