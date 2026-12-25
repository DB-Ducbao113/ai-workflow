# Asset direction, performance budgets and delivery

## Asset inventory
Track source, license/usage rights, purpose, format, dimensions, aspect ratio, alt text, ownership and fallback for every important asset. Separate decorative from informative images. Use SVG for suitable icons and vector illustrations, responsive image formats/sizes for photos, compressed video with poster and captions, and optimized 3D assets only when justified.

## Visual asset rules
Avoid mismatched image crops, inconsistent icon stroke widths, arbitrary 3D objects and mixed illustration styles. Specify focal point, art direction, lighting, background and color treatment. Never replace user-provided approved assets silently.

## Performance
Define a project-specific performance budget before adding heavy motion. Monitor LCP, INP and CLS, JS bundle, media bytes and animation frame stability using measured evidence. Common Core Web Vitals good thresholds at 75th percentile: LCP <=2.5s, INP <=200ms, CLS <=0.1. These are performance targets, not guarantees from local screenshots.

Prefer responsive images, lazy loading for below-the-fold media, font subsetting/loading strategies, code splitting and GPU-friendly transforms. Respect reduced-motion and low-end devices. Provide static fallback for WebGL and immersive experiences when feasible.

## Quality and handoff
Document routes, components, tokens, asset manifest, design decisions, browser checks, accessibility results, measured performance, known defects and release risks. Do not say 'tested' without actual evidence. Do not treat an attractive screenshot as proof that interactions work.

## Release readiness
Check responsive navigation, broken links, missing assets, image licensing, content accuracy, analytics/consent where relevant, forms, auth, loading/error paths, accessibility, SEO, security and deployment configuration.
