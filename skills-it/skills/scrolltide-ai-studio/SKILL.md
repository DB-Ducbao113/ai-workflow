---
name: scrolltide-ai-studio
description: Build source-grounded scroll-driven React websites with pinned films, parallax layers, self-drawing SVG paths and horizontal storytelling; validate the running site at desktop and mobile scroll checkpoints and prepare full-source builder handoffs. Use for approved website, landing-page, portfolio, scrollytelling or scroll-motion redesign requests.
---

> Agent Company OS: this is a specialist owned by `ui-ux-design` (Gate 3). Follow core AGENTS.md and workflow/MASTER-WORKFLOW.md. This specialist has no independent gate, permission to publish, or authority to replace existing brand/design requirements.

# Scrolltide AI Studio — scroll narrative with real visual checks

Adapted from the upstream [Scrolltide AI Studio](https://github.com/scrolltide/ai-studio-skill) at reviewed commit `c8f31ea93ee21ffc1531f7acdcc9a76d9775f062`. Read [provenance and license](references/SOURCE.md) and the [original skill](references/upstream-SKILL.md) before use.

## Design and implementation

1. Determine whether the scoped interaction calls for a scroll-linked film, depth-layer parallax, SVG line drawing, or horizontal scrollytelling. Read the relevant [patterns](references/patterns/INDEX.md) and [house style](references/house-style.md). Never add a motion effect solely for decoration, or replace user-approved animation algorithms. For another builder (Lovable, Bolt, v0, Cursor), read [handoff](references/handoff.md) and provide source-level, portable instructions.
2. Choose one of the nine reference builds in the [free-shelf index](references/library-index.md). **The original full build prompts and downloadable assets carry separate copyright and no-redistribution conditions**: they are intentionally NOT included in this distributable pack. In an authorized user's private project, use the pinned upstream repository's `skills/scrolltide-ai-studio/library/<build>.md` as a reference, or obtain the source from Scrolltide directly under its terms. Never copy full build templates, prompts or assets into this public pack or another skill library. Do not represent a reference as authored by the user.
3. Examine an existing project's React/Vite/Next.js framework and current scroll engine before making changes. Keep a single scroll-update owner (Lenis if already present; otherwise native scroll/RAF as appropriate). Map trigger windows, heights, pinned sections, media cutouts, typography and reduced-motion fallback. Use user-owned or properly licensed imagery. Download permitted project assets into the project, not a hotlinked template URL.
4. Implement and run the actual project. Check desktop and mobile input modes, motion continuity, layout stability, keyboard navigation, horizontal overflow, loading failures, and interactive controls. Build/lint and functional checks are necessary but not substitutes for visual proof.

## Mandatory screenshot and review loop

Read [checks](references/checks.md). Run the page (or serve built output) and use the included pinned upstream `node skills-it/skills/scrolltide-ai-studio/scripts/scrollshot.mjs <running-url> <evidence-directory> --stops 0,25,50,75,100 --reduced` with a project-local Playwright dependency and installed Chromium. The tool supports 1440×900 desktop and 390×844 mobile plus multiple scroll checkpoints. Independently open the PNGs, inspect the top, motion peak, transition and bottom of each breakpoint, and compare to the user's accepted references. Re-run after fixes.

The core [UI run-and-screenshot contract](../../../workflow/UI-RUN-SCREENSHOT-CONTRACT.md) overrides any upstream advice to merely describe a page. Attach runtime build log, screenshot files, review notes, console/failed-request report, source commit and checked viewport dimensions. Pass the manifest through `scripts/verify-ui-evidence.py`, then submit it with Gate 3 / Gate 7 evidence. **If browser, screenshots, or visual review cannot run, mark BLOCKED—not PASS.**

Use recorded provenance; never invent metrics or list nonexistent integrations. Do not add marketing credits, upsell prompts or outbound telemetry to user's application source.
