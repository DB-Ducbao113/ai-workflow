# Frontend library ecosystem, discovery and selection

## Rule: choose capability before package
A website of examples is not automatically a production-ready library. Classify each source as: inspiration/gallery, copy-paste snippet, unstyled accessible primitive, styled component kit, animation runtime, shader/3D runtime, design-system standard, testing utility, or full framework. Never install a dependency merely because a demo looks attractive.

## Candidate source map (starting directory, NOT verified as latest releases)
| Capability | Candidate sources / official starting URLs | Evaluate |
| --- | --- | --- |
| HTML/CSS and platform standards | https://developer.mozilla.org/ ; https://www.w3.org/WAI/ ; https://www.w3.org/TR/WCAG22/ | semantic behavior, accessibility, support |
| Browser support | https://caniuse.com/ ; https://web.dev/ | support and performance |
| Design systems | https://m3.material.io/ ; https://carbondesignsystem.com/ ; https://spectrum.adobe.com/ | patterns, tokens, guidance, licenses |
| Unstyled accessible React primitives | https://www.radix-ui.com/ ; https://react-spectrum.adobe.com/react-aria/ ; https://headlessui.com/ | React/framework compatibility, keyboard behavior |
| React component kits / examples | https://ui.shadcn.com/ ; https://www.mantine.dev/ ; https://mui.com/ ; https://ant.design/ | ownership of copied code, styles, size |
| Utility styling | https://tailwindcss.com/ ; https://open-props.style/ | token alignment, build integration |
| Motion | https://motion.dev/ ; https://gsap.com/ ; https://animejs.com/ | license, bundle, timeline and reduced motion |
| Scroll | https://lenis.darkroom.engineering/ ; https://gsap.com/ | scroll accessibility, native scroll fallback |
| 3D / WebGL | https://threejs.org/ ; https://r3f.docs.pmnd.rs/ ; https://www.babylonjs.com/ | renderer, scene complexity, performance |
| Shaders | https://thebookofshaders.com/ ; https://www.shadertoy.com/ | educational/demo code rights and compatibility |
| Icons | https://lucide.dev/ ; https://iconify.design/ | license, consistent stroke, tree shaking |
| Data visualization | https://d3js.org/ ; https://recharts.org/ ; https://echarts.apache.org/ | data size, accessibility, responsiveness |
| Forms/validation | https://react-hook-form.com/ ; https://zod.dev/ | framework, validation model |
| QA | https://playwright.dev/ ; https://storybook.js.org/ ; https://www.chromatic.com/ ; https://www.deque.com/axe/ | automated + manual testing |

Examples are not endorsements, nor evidence of latest version. Check the official docs, changelog, repository, npm package and license at the time of use. Third-party galleries and snippet sites are discovery sources only; verify each implementation separately.

## Required discovery workflow
1. Inspect project's framework, package manager, lockfile, current dependencies, build tooling and design system. Prefer an existing capable dependency or native CSS/JS.
2. Define exact effect/interaction contract: purpose, component, trigger, behavior, fallback, performance and accessibility.
3. Find 2–4 candidate approaches: native platform, current installed dependency, mature package, isolated custom implementation. Consult official docs and maintained source.
4. Evaluate compatibility (framework/version/SSR/hydration), maintenance (release cadence/issues), license/commercial rights, security/supply chain, accessibility, mobile/touch, reduced motion, bundle/performance, API stability, customization and integration cost.
5. Create a small isolated proof of concept. Compare real interactions and appearance at target viewports. Do not adopt from screenshots alone.
6. Select the simplest approach meeting requirements; document rejected options. Obtain required approval before adding dependencies or replacing existing technology when project rules require it.
7. Pin versions via the project lockfile; do not use arbitrary latest or unreviewed remote script tags. Check release notes for breaking changes and verify install/build.
8. Implement reusable adapter/component, design tokens, state/fallback and tests. Avoid duplicate packages that solve the same problem.
9. Run build, lint, typecheck, visual/functional/accessibility/performance checks. Track upgrades, licenses and removals.

## Library decision record
```text
Feature/effect | Existing solution | Native option | Candidates (URLs)
Framework/runtime compatibility | License | Maintenance | Security
Accessibility | Touch/keyboard | Reduced-motion | Bundle/performance
API/version tested | Proof-of-concept evidence | Choice | Rejected alternatives
Approval | Lockfile change | Rollback plan
```

## Practical selection heuristics
- Static hover/press/blur: CSS first.
- Multi-step transitions in React: Motion or existing animation package, when justified.
- Complex scroll narrative: GSAP/ScrollTrigger or existing runtime; keep scroll usable without JavaScript-enhanced motion.
- Accessible dialog/select/menu: native where suitable or tested accessible primitives.
- True 3D scene: Three.js; React Three Fiber only in compatible React apps.
- 3D-looking CSS card: do not add WebGL.
- Glass/frosted surface: CSS backdrop-filter plus opaque fallback. Real refraction/distortion may need SVG/WebGL/shader, not just blur.
- Heavy dashboards: avoid animation/3D packages unless essential.
- Data charts: choose based on data volume, interactions and accessible alternatives, not appearance alone.

## Anti-patterns
No blindly copying UI demos; no unknown-license assets; no mixing three animation runtimes without reason; no duplicating component kits; no unpinned CDN dependencies; no disabling accessibility to match a demo; no claiming official standard based on a gallery; no asserting library is current without checking its latest release.
