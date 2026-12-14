# AI Workflow — Verified motion and transition skills

Research date: 2026-12-14. Source review for the AI Workflow Web specialist pack.
Scope: motion skills, native APIs, runtime selection and QA. Installation is performed by the core's manifest-verified pack installer; external runtimes remain separate.

## 1. The missing distinction

The prior UI/UX composition playbook had a general motion step, but lacked separate decisions for:
- component micro-interactions (press, hover, dialog, menu, drawer, feedback);
- layout and shared-element transitions (card to detail, reorder, route enter/exit);
- multistep choreography (one timeline, stagger, synchronized elements);
- scroll-driven interaction (pin, scrub, parallax, image sequence, SVG path draw);
- interactive vector state machine (Rive and real input bindings);
- 3D camera/scene transitions and GPU budget;
- native Flutter transitions (Hero, PageRouteBuilder, implicit/explicit motion);
- QA (interruption, reversal, reduced motion, frame pacing, cleanup).

These are different jobs. A package is a runtime, a SKILL.md is an agent workflow. Do not call a runtime library a new skill.

## 2. Prioritized upstream skills

| Priority | Agent skill | What it controls | Source and verification |
| --- | --- | --- | --- |
| P0 | LottieFiles motion-design | Timing, easing, choreography, motion personality and state feedback | https://github.com/LottieFiles/motion-design-skill (MIT, official author) |
| P0 | greensock/gsap-skills: gsap-core, gsap-timeline | Tween and multistage sequences, labels, stagger | https://github.com/greensock/gsap-skills (MIT, official GSAP) |
| P0 | greensock: gsap-scrolltrigger, gsap-performance | Scroll scrub, pin, refresh, reduced motion and performance | Same official repo |
| P0 | mblode/agent-skills: ui-animation | Modal, drawer, tooltip, crossfade, feedback, gesture, SVG, reverse engineering and debugging | https://github.com/mblode/agent-skills/blob/main/skills/ui-animation/SKILL.md (MIT, community) |
| P1 | greensock: gsap-plugins, gsap-react | FLIP/shared elements, MotionPath, DrawSVG, MorphSVG, React lifecycle | Same official repo |
| P1 | charlesdove977/animejs-claude-skill | Timelines, stagger, SVG morph, path animation for framework-neutral sites | https://github.com/charlesdove977/animejs-claude-skill (MIT, community) |
| P1 | ANVEAI/motion-pack: motion-stack | Adapter choice and deterministic frame-seeking for HTML/video/3D animation | https://github.com/ANVEAI/motion-pack/blob/main/skills/motion-stack/SKILL.md (MIT; video-focused) |
| P2 | obeskay/rive-animator-skill | Interactive character/icon state machines and real React/Flutter Rive binding | https://github.com/obeskay/rive-animator-skill (MIT, community) |
| Reference | Schoepplake/framer-motion-skill | React Motion API examples and transitions | https://github.com/Schoepplake/framer-motion-skill (no GitHub repo-level license confirmed; do not vendor/copy without permission) |
| Optional QA | frankxai web-motion-auditor | Animated website motion QA | https://github.com/frankxai/awesome-motion-design-agent-skills (CC0 repository, review actual skill before adoption) |

Existing skill ownership in AI Workflow:
- Core ui-ux-design and design-systems.md already define motion tokens.
- Web scrolltide-ai-studio already handles scroll-driven React work.
- Media storyboard-animatic/video-production-pipeline/fframes-video already handle VIDEO animation, not generic page transitions.
- Mobile ios-mobile-design already references MOTION-LIBRARY.md, ADVANCED-MOTION.md and CLICKY-PRESS.md.
- 3d-cinematic-production covers authored camera animation and offline frame output.
The gap is the precise motion-engine ROUTER and independent animation quality checks, not zero motion capability.

## 3. Pick one engine for one animated property

| Need | Use skill(s) | Prefer engine | Must check |
| --- | --- | --- | --- |
| Hover/tap/button, small popup | ui-animation + core tokens | CSS transitions or WAAPI; avoid extra dependency | interaction, reduced-motion, focus |
| Dialog, accordion, drawer, reversible exit | ui-animation | CSS @starting-style or React Motion AnimatePresence | rapid double input, reversed exit, cleanup |
| React card-to-detail and list reordering | ui-animation, React Motion patterns | Motion layoutId/AnimatePresence or browser View Transition API, not both | shared coordinates, route state, scrolling, fallback |
| Sequenced landing hero | LottieFiles motion-design + official gsap-timeline | One GSAP timeline with labels | first/middle/last and interrupt/replay |
| Scroll-pinned site or parallax | gsap-scrolltrigger + scrolltide-ai-studio | GSAP ScrollTrigger, exactly one scroll-update owner | start/25/50/75/end, mobile, resize, refresh, keyboard |
| SVG strokes/morphing | Anime.js skill OR greensock gsap-plugins | Anime.js SVG or GSAP MorphSVG/DrawSVG; choose one | path interpolation, bounds, vector readability |
| 3D camera/scroll narrative | Blender previs + 3d-scene-qa + gsap-timeline | Three.js/R3F scene controlled by a single timeline | camera clipping, FPS, device tier, static fallback |
| Animated mascot/complex button | Rive animator + platform UI skill | Authored Rive state machine and actual runtime data | touch input, back/forward states, repeated triggers |
| Flutter route transitions | ios-mobile-design + Flutter official animation docs | Hero, AnimatedSwitcher, PageRouteBuilder | platform behaviors, gestures, native simulator QA |
| Video motion graphics | storyboard-animatic + ANVEAI motion-stack/fframes | Frame-counted render and video encode | seek determinism, actual decoded frames, cut/audio/captions |

Official API reference is NOT a SKILL:
Motion React https://motion.dev/docs/react
Motion layout https://motion.dev/docs/react-layout-animations
View Transition API https://developer.mozilla.org/en-US/docs/Web/API/View_Transition_API
GSAP ScrollTrigger https://gsap.com/docs/v3/Plugins/ScrollTrigger/
Anime.js https://animejs.com/documentation
Flutter Hero https://docs.flutter.dev/ui/animations/hero-animations
Flutter route https://docs.flutter.dev/cookbook/animation/page-route-animation
R3F performance https://r3f.docs.pmnd.rs/advanced/pitfalls

## 4. Concrete combinations

PEDS / VELANCE:
- Cinematic art: Blender previs and scene.
- Motion control: GSAP timeline plus ScrollTrigger; existing Scrolltide for the scroll narrative.
- UI overlays: CSS or Motion for React ONLY on separate non-GSAP properties.
- Quality: 3D scene QA + gsap-performance + browser/mobile screenshots, pause/reset and GPU checks.

Christmas / Flower:
- Animation character: Blender rig for true 3D, or Rive for interactive vector, not both for one mascot.
- DOM/UI: mblode UI Animation for buttons and panels; LottieFiles for a defined motion personality.
- Sequences: official GSAP timeline where several elements must coordinate.

Aetron Flutter:
- Native route shared image: Hero and PageRouteBuilder.
- Component state: built-in AnimatedSwitcher/AnimatedContainer and measured short feedback.
- No GSAP browser animation inside Flutter-native recording views. Verify touch-down, cancel/retry and Reduce Motion on actual simulators.

AI Workflow docs:
- GitHub README PNG is static: do not promise playable page transition.
- The local review website can use CSS View Transition or a short SVG draw if actually useful.
- Stage connection arrows must still be geometrically and semantically accurate.

## 5. Animation contract and QA

Each effect records:
- scope, platform, element ownership, trigger and source->destination visual states;
- one chosen engine, tokens/timeline, easing, duration, stagger, interrupt/reverse and cleanup;
- one approved motion demo BEFORE full rollout;
- reduced-motion and low-performance fallback;
- screenshots/video frames at 0, 25, 50, 75, 100 percent or meaningful event-based checkpoints;
- real desktop and phone viewport, keyboard/touch scroll checks, no layout shift or jank;
- independent approval; concept signoff is not Git publish authorization.

Core token defaults: press 80-120ms; reveal 150-200ms; panel 250-350ms; page transition 400-600ms; longer theatrical motion only with narrative justification.

## 6. Anti-patterns

- Do not run GSAP and Motion on the same property.
- Do not combine multiple smooth-scroll engines competing for scroll position.
- Do not use static screenshot comparisons as proof that intermediate animation is smooth.
- Do not use scroll hijacking or autoplay effects that obscure the task.
- Do not turn frame-seeking video rules into assumptions for a live interactive application.
- Do not install unreviewed code, scripts or community packs automatically.
- Do not push, merge or replace approved graphics before explicit authorization.

Result: Prioritize an official GSAP source bundle, LottieFiles motion-design and mblode ui-animation, then a small AI Workflow motion-transition router. Leave Anime.js and Rive as task-conditional additions.
