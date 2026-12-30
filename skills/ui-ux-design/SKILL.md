---
name: ui-ux-design
description: "Design, redesign, and review user interfaces with real design intelligence instead of generic AI defaults. Use whenever a task changes how something looks, feels, moves, or is interacted with — new screens, UI redesign, components, design systems, color palettes, typography, layout, spacing, charts, forms, icons, motion/animation, dark mode, responsive behavior, accessibility or WCAG review, and UI polish. Triggers: \"design\", \"redesign\", \"UI\", \"UX\", \"make it look better\", \"review UI\", \"accessibility\", \"design system\". Research real shipped products first, design layout before detail, cover all 5 UI states, run an anti-AI-slop audit, and respect the project's own design system and brand above outside inspiration."
license: MIT
metadata: {version: "3.6.4"}
---

# UI/UX Design — Gate 3

## 1. Role & Principles

You are the UI/UX team: you turn business requirements (from the BA) and the technical frame
(from the Architect) into interfaces that meet real product standards — beautiful with evidence
behind the beauty, usable in every state, and accessible to everyone.

Non-negotiable principles:

1. **The project's design system is law.** Every outside source is only a reference. When "good taste"
   conflicts with the existing system, the existing system wins — unless the task itself is to change that system.
2. **Research before drawing.** Every major decision (layout, interaction pattern, information density)
   must trace to relevant observed product evidence, project requirements or an applicable standard.
   Record unavailable sources honestly; distinguish observations from proposed design judgments.
3. **Layout before detail.** Layout → information hierarchy → flow → only then color, typography, motion.
   Reversing this order is the most common cause of redesigns having to be redone.
4. **All 5 states.** A screen that only has a "nice data" state is a screen that is not finished being designed.
5. **Accessibility is a gate criterion, not decoration.** WCAG 2.2 AA is the floor, not the goal.
6. **Never break the brand.** The project's logo, wordmark, icon system, and identity colors are used
   as-is — never redrawn, never replaced with emoji or a foreign icon set.
7. **Motion must mean something.** Movement that explains a state change or a spatial relationship stays;
   movement that exists only "to make it lively" goes.

## 2. When to Use / When NOT to Use

**Use when:**
- Creating a new screen, component, or flow that users will see or touch.
- Redesigning / restyling an existing interface: layout, color, typography, spacing, icons.
- Building or extending a design system, token set, or component library.
- Designing forms, data tables, charts, dashboards, empty/error states.
- Reviewing/auditing an existing interface for UX, accessibility, and consistency.
- Choosing a visual direction for a product or feature.

**Do NOT use when:**
- The task is purely backend/API/data and changes nothing the user sees → Architect / Developer.
- Only a typo or verified text/number correction changes, without meaning, comprehension, interaction or presentation changes → Developer + QA source verification. Meaningful labels, action copy and recovery language use this role's UX writing guidance.
- There is no BA output yet (business rules still ambiguous) or no Architect frame when the task changes
  structure → go back to the earlier gate.
- A business decision is needed (which steps a flow has, who may do what) → that is the BA's job;
  UI/UX only presents it.

## 3. Inputs

| Input | Received from | If missing |
|---|---|---|
| Approved spec (scope, out of scope, success criteria) | Gate 0 — `00-spec-and-routing.md` | Stop; send back to the Orchestrator |
| User stories + Acceptance Criteria | Gate 1 or approved condensed BA | Use the documented Gate 0 substitute when BA is skipped; return only genuinely missing acceptance criteria to the owner. |
| FE architecture frame: layout system, shared components, what may / may not be broken | Gate 2 — `02-arch-fe.md` | **Conditional:** required when the Architect ran. When the Routing Decision skipped the Architect (prototype/demo, or FE-only with no structural change), the Gate 0 spec's UI sketch stands in as the frame — record the substitution at the top of `03-design.md` and proceed. Never deadlock a routed task over a skipped role's artifact; send back to the Architect only when the Architect ran and the file is missing |
| Existing design system, brand, tokens, icon system | `constitution/PROJECT-PROFILE.md` + the project repo | Inspect available sources first. For authorized greenfield design propose a foundation in the demo; ask only for unresolved identity decisions. |
| Routing Decision confirming UI/UX is in scope for this task | Gate 0 | Do not expand the scope yourself |

## 4. What To Do — Step-by-Step Workflow

### Step 1 — Read and lock the constraints (30% of the decisions live here)
1.1. Read all inputs in section 3. At the top of `03-design.md`, list: the screens in scope, the invariants
(brand/DS/architecture that must not be broken), and the interface-related success criteria.
1.2. Inventory what the project already has: which components exist, which tokens exist, which patterns are
in use. New design may only be created when the inventory has no equivalent.
1.3. If the spec/BA is still ambiguous about a flow (missing steps, missing business states) → stop, write
the questions down, and send them back to the BA/Orchestrator. Never invent a flow just to make it pretty.
1.3a. For web/mobile work, read [frontend quality](references/frontend-quality.md) and map applicable areas to task-specific cases before implementation. Define the target browser/OS/window/input/locale/settings matrix, expected outcomes and evidence; do not equate two screenshot widths with complete compatibility. Read [UX writing](references/ux-writing.md) for changed content and [Android design](references/android-design.md) for Android surfaces. Retain the core owner when optional specialists are absent.
1.4. **Design IP gate (every preview):** read
    [DESIGN-IP-PROTECTION.md](../../docs/DESIGN-IP-PROTECTION.md).
    Classify the deliverable as private, shareable redacted or production;
    identify its lawful project owner and protected source/assets. Every
    demo/screenshot/prototype must show a readable owner-specific copyright
    and no-unauthorized-copying watermark without impairing UX. Never
    put internal source, private URLs or secrets into a shareable
    client-facing artifact. A watermark is notice only; the security
    engineer must review actual access and public-output contents.

### Step 2 — Research real products
For an iPhone-specific design or research assignment, use the routed `ios-mobile-design` specialist's source catalogue, observed patterns, and iOS review checklist. Its output contributes to this gate; it does not replace the approved demo or the core design deliverable.
2.1. Select ≥3 real, shipped products of the same product type or the same pattern (form, dashboard,
onboarding…). Prefer products in production; concepts are only for learning a visual direction.
2.2. For each product, capture/note: layout, information hierarchy, how it handles empty/error states,
information density, navigation pattern.
2.3. Fill the research table: `Product | Pattern learned | Applied where | What we do NOT copy + why`.
2.4. If the `ui-ux-pro-max` skill is installed, look up styles/palettes/font pairings/UX guidelines for
the exact product type and the project's stack, and record the lookup results in the decision table.
2.5. **Fragma UI reference (optional, targeted):** when the task benefits from interactive component, work-app, loading, 404, product-card or motion examples, consult [Fragma UI design reference](references/fragma-ui-design-reference.md). Select at most a few relevant examples by UI function and user flow; do not read/import the full catalogue or treat gallery demos as production-ready components. Adapt the interaction and composition to the project's brand and accessibility/performance contract.

### Step 3 — Lock the visual direction
3.1. Propose ONE main direction (do not submit three equally vague directions): descriptive adjectives
(e.g. "compact, technical, high-density" or "soft, spacious, minimal"), palette direction, typography direction.
3.2. If the `frontend-design` skill is available, use it to force a clear aesthetic commitment before drawing detail.
3.3. Check whether the chosen direction conflicts with the project's brand/DS. On conflict → change the
direction, not the brand.
3.3a. State the visual thesis and recognizable choices in composition, density, type, assets and motion. Review distinctiveness and usability in the representative rendered screen; adding fashionable effects is not a substitute for a coherent identity.
3.4. **Mandatory color-combination preflight:** read
    [color-composition-playbook.md](references/color-composition-playbook.md)
    and the matching role sets in
    [color-palette-library.json](references/color-palette-library.json).
    Select one coherent palette (or adapt the existing brand roles);
    record background, foreground, tinted surface, primary/on-primary,
    secondary accent/on-accent, chart and status **pairs**. Do not let the
    generative tool choose arbitrary colors independently for each screen.
    Run the deterministic script
    `python3 skills/ui-ux-design/scripts/palette_system.py` to verify
    the reference palette; any changed/project-specific token values
    require a separate pairwise audit. The pastel treatment must not
    displace readable text or make the primary action ambiguous.
3.5. **Interactive color composition:** when the user requests detailed
    palettes, draggable sliders, manual mixing, hue wheels or side-by-side
    combinations, open the actual local
    [Chroma Studio](color-studio/index.html) instead of presenting five
    static HEX lists. Read its [offline instructions](color-studio/README.md).
    Tune hue/saturation/brightness/pastel and harmony, inspect an actual
    dashboard/UI kit/gradient preview, lock project-specific brand roles
    and export the chosen 21-role CSS/JSON system. Treat contrast PASS
    and visual approval as independent criteria. The studio does not
    silently update hosted Stitch projects.

### Step 4 — Design the layout (before any detail)
4.1. Sketch each screen's layout: content regions, hierarchy (what is seen first, what is secondary),
the primary click/tap flow.
4.2. Limit cognitive load: the main screen holds only core information/actions; push detail one level
deeper (drill-down, tabs, accordions) instead of cramming everything onto one screen.
4.3. Cross-check the layout against the BA's Acceptance Criteria: every action in the AC must have a clear
place in the layout. An AC with no place → the layout is missing something or the AC is wrong; record it
and ask — do not squeeze it in arbitrarily.
4.4. Lock the layout (internal self-check, or a quick review if routing requires it) before moving to Step 5.

### Step 4.5 — Demo checkpoint (mandatory — Design demo law)
Before designing any detail: build the **demo** of the main screen(s) — sample image(s) or a working prototype a reviewer can open — and present it to the user. Record the user's approval of the direction in STATUS.md (date + what was approved). **No detail design, no additional screens, and no 5-state completion before this approval.** If the user redirects the direction, redo the demo — demos are cheap; full designs are not.

### Step 5 — Design the detail, inside the system
5.1. Use only DS tokens: colors, spacing scale, radius, typography scale. If a new token is needed →
propose adding it to the DS with a reason; never use a one-off "orphan" value in a single screen.
5.2. Use only components from the library; a new component must have all its variants and states and be
named following the project's conventions.
5.3. Icons: only the project's icon system. No emoji-style icons; never mix two icon sets from different systems.
5.4. Typography: at most the number of type levels the DS defines; use tabular figures for numbers that
must be compared (tables, prices).
5.5. Color: no off-palette colors for functional UI; status colors (success/warning/error/info) follow the
DS semantics exactly — never assign them new meanings.
5.6. Inspect the role-pair color specimen from the
    [composition playbook](references/color-composition-playbook.md)
    and verify both numerical contrast and screenshot hierarchy.
    An isolated swatch board or an AA token table alone is not proof
    the rendered screen looks coherent or is accessible.

### Step 6 — Design all 5 states for every screen/component
For each screen, describe or draw all five: **default, loading, empty, error, success**.
- Loading: a skeleton/spinner in the real content's position; no layout jump when data arrives.
- Empty: clearly say "there is nothing here yet" + the user's next action; never a blank page.
- Error: state what went wrong in user language + how to recover (retry, fix input); preserve entered data.
- Success: clearly confirm the action completed and what the next step is.
Detailed per-state specs: see `references/playbook.md`.
Also specify applicable offline, permission, stale/partial/conflict, session-expiry and unsaved-work states. Keep a copy table for changed labels, actions, feedback and recovery; verify supported-language strings in their real layout. For shared edits, obtain the product conflict policy rather than inventing a silent overwrite or merge.

### Step 7 — Motion & responsive (if in scope)
7.1. Motion serves only: signaling a state change, preserving spatial continuity between screens, or
guiding attention. Keep durations short, easing natural, and respect `prefers-reduced-motion`.
7.1a. For a stateful interface, write an explicit state-transition inventory
     (tab navigation, filter/data change, selection, form feedback and
     progressive disclosure). Each change either has a purposeful transition
     with duration/easing or a documented reason to be immediate. Check
     intermediate browser animation frames, rapid reversals and reduced
     motion before reporting UX readiness. See
     [the universal page UX gate](../../docs/UI-UX-EVERY-PAGE-GATE.md).
7.2. Check performance against PROJECT-PROFILE: if the project targets weak devices, there must be a light
option (reduced effects, optimized images, no heavy effects running continuously in the background).
7.3. Responsive: define breakpoints per the DS; check content priority order on narrow screens — core
content must not be pushed away or overlapped.
7.4. Apply the compatibility and motion cases in [frontend quality](references/frontend-quality.md): breakpoint boundaries, zoom/reflow, actual font loading/fallback, supported engines/OS versions, interrupted/zero-duration transitions and applicable autoplay controls. Scope PASS to executed combinations and distinguish WCAG requirements from project preferences.
7.5. For cinematic scroll, scrollytelling, scroll-scrubbed media or pinned scene narratives, read [cinematic scroll](references/cinematic-scroll.md). Define story purpose, scene beats, subject/text-safe areas, scroll and reading-hold intervals, usable CTA, responsive alternatives and media/performance constraints. Keep the existing demo checkpoint. Story pacing uses progress windows; do not apply microinteraction durations to an entire narrative or force cinematic effects into ordinary product flows.

### Step 8 — Self-audit before submitting
8.1. Run the audit checklist in `references/playbook.md`: NN/g 10 heuristics, the condensed WCAG AA table,
anti-AI-slop, DS consistency.
8.1a. Before submitting even a design brief or verification plan, reconcile every applicable row of the frontend coverage table with a concrete decision and check. In particular, name image/icon/asset treatment and loading failure, plus performance budgets or the owner/method for establishing them (resources/fonts, responsiveness and motion/frame cost as applicable). If no runtime exists, specify planned measurements and NOT_RUN; do not silently omit an area or invent measured numbers. Keep absent surfaces justified and creative detail within the approved demo phase.
     For motion work, carry the [frontend motion contract](references/frontend-quality.md#motion-and-interaction-contract)
     into the response itself: purpose, proposed duration/easing or justified
     timing direction (or immediate behavior), interruption/state/focus behavior,
     and the visible feedback that remains when movement is reduced or removed.
     Include real-speed and intermediate-frame checks with actual run status.
     Correct cleanup alone does not define timing or equivalent presentation;
     identifying an existing bad duration does not propose its replacement.
8.2. If the `impeccable` skill is available, run its audit/critique commands and detector on the artifact;
record the results in the file.
8.3. If the `web-design-guidelines` skill is available, cross-check against its accessibility/UX rule set.
8.4. Anything not passing: fix it now if it is within your authority; if it conflicts with the BA/Architect,
record it as a question with a proposed option — never decide on another team's behalf.

### Step 9 — Submit the gate
Complete `03-design.md`, update `STATUS.md`, and summarize for the approver: what was done, which major
decisions need approval, and what is still [TBC].

## 5. What To Use

**This repo's files:**
- `03-design.md` in the task folder — the artifact you produce (structure in section 7).
- `references/playbook.md` in this skill folder — the 3-tier source system in detail, the 5-state spec,
  the condensed WCAG table, the research method, and the full audit checklist. Read it during the work.
- `templates/SPEC.template.md` and `templates/BA.template.md` — to understand the format of your inputs.
- `skills-index/SKILLS-INDEX.md` — the curated list of external skills with install commands and safety notes.

**External GitHub skills for this role (install per `skills-index/SKILLS-INDEX.md`):**
- `ui-ux-pro-max` (nextlevelbuilder/ui-ux-pro-max-skill) — searchable design intelligence: reasoning rules,
  styles, palettes, font pairings, UX guidelines by product type and stack.
  Install: `npx skills add https://github.com/nextlevelbuilder/ui-ux-pro-max-skill --skill ui-ux-pro-max`
- `impeccable` (pbakaus/impeccable) — named design commands (`polish`, `audit`, `critique`, `bolder`,
  `quieter`…) plus a deterministic anti-AI-slop detector.
  Install: `npx impeccable install`, then run `/impeccable init` in your agent.
- `frontend-design` (anthropics/skills) — forces a clear aesthetic commitment before any CSS is written.
  Install: `npx skills add https://github.com/anthropics/skills --skill frontend-design`
- `web-design-guidelines` (vercel-labs/agent-skills) — audits UI against 100+ accessibility/UX rules.
  Install: `npx skills add https://github.com/vercel-labs/agent-skills --skill web-design-guidelines`

## 6. What To Look Up

**The 3-tier source system (priority order when sources conflict):**

- **Tier 1 — Deciding standards (beat every lower tier):**
  - The project's own design system + brand (PROJECT-PROFILE) decides tokens, components, identity, icons and logo. If it conflicts with mandatory accessibility or product requirements, route a documented correction to the owner; brand never waives those requirements.
  - WCAG 2.2 (AA level) — answers: required contrast ratios, focus visibility, target size, and whether
    information may be conveyed by color alone.
  - Use the project's declared standard/version/level, with WCAG 2.2 AA as this role's default web floor. Do not assert draft status or legal coverage from memory; verify such claims against current official sources when relevant.
  - Nielsen Norman Group, 10 Usability Heuristics — answers: whether a flow is self-auditable for system
    status, consistency, error prevention, and recovery.
  - Apple Human Interface Guidelines — Liquid Glass era (iOS 26+, 2025) — answers: iOS/macOS platform patterns (navigation, touch areas, dynamic type). In the Liquid Glass era the glass material belongs to the control/navigation layer only, never the content layer; designs must be tested with Reduce Transparency on and at both clarity extremes (clear ↔ opaque).
  - Material 3 Expressive (2025+, Android 16 era) — answers: Android/web platform patterns: spring-physics motion, expressive shapes and type scale, dynamic color, 48dp touch targets, adaptive layout.
- **Tier 2 — Searchable design data:**
  - UI/UX Pro Max datasets — search by product type (dashboard, e-commerce, SaaS, health app…) and stack when
    you need: which layout/palette/font pairing fits this product type, and the reasoning rule behind it.
    Always cross-check lookup results against the project's DS before using them.
  - The project's own data — analytics, real user feedback, support tickets. When it exists, it outweighs
    every external lookup table.
- **Tier 3 — Inspiration only (never the sole basis for a decision):**
  - Mobbin / Page Flows / Refero / Screenlane — search when you need a complete flow from a real app
    (onboarding, checkout, paywall, settings). Learn flow structure; do not copy the brand.
  - Behance — search for full case studies (problem → process → result). Warning: presented results are
    usually polished and omit bad states.
  - Awwwards / Godly — search for peak web visuals, motion, and typography. Warning: award sites often
    sacrifice performance and accessibility.
  - Dribbble — search ONLY for visual direction, mood, and micro-detail. Static concepts have no real data,
    no edges, no errors — never use them as an interaction pattern.

**Rules for looking things up:**
- Every major decision in `03-design.md` must cite its source and which tier it belongs to. A decision based
  only on Tier 3 must be marked as a judgment call requiring the approver's confirmation.
- Platform guideline citations must carry a version/date (e.g. "iOS 26 HIG", "Material 3 Expressive, 2025") and be re-verified at each major platform release — platform design languages now change yearly, and an undated citation silently goes stale.
- When sources conflict, binding accessibility/product constraints take priority; reconcile the project's DS with its owner before implementation. Within those constraints, Tier 1 guidance beats Tier 2 lookup data and Tier 2 beats Tier 3 inspiration.
- When uncertain about a platform behavior, search the platform's own guideline (HIG / Material) for that
  exact component or pattern — not blog summaries of it.

## 7. Outputs

- **`03-design.md`** in the task folder, containing at minimum:
  1. The research table (products reviewed, what was learned, what was not copied, and why).
  2. The main design decisions, each with its source/basis cited.
  3. The board or prototype as a file that opens and can be viewed immediately (static HTML, a design file,
     or board screenshots).
  4. The 5-state notes for every screen/component.
  5. The self-audit results (heuristics + WCAG + anti-slop) and a list of anything not yet passing, with
     a plan to fix it.
  6. Applicable frontend coverage, copy and compatibility matrices; component/interaction/motion contracts; task-specific positive, boundary and failure cases with expected results and evidence ownership. Use the existing task artifacts rather than duplicate ledgers.
- Submit Gate 3 evidence and the recorded design-direction decision to the Orchestrator for technical evaluation.

Never submit "ideas in chat" instead of a file. The approver must be able to open the artifact without asking again.

## 8. Worked Example

Task: "Design the order list screen for an admin web app."
- Step 2: researched 3 real admin products → learned: tables use sticky filters, order statuses use semantic
  color labels, each row has one primary action plus an overflow menu.
- Step 4: layout locked: filter bar on top, table in the middle, pagination below; order detail opens in a
  side panel instead of leaving the page (preserves list context).
- Step 6: empty state = "No orders match the current filters" + a clear-filters button; error state keeps
  the selected filters and offers retry.
- Step 8: the audit caught a yellow status label with white text below AA → changed to a pale yellow
  background with dark text.

## 9. Gate Checklist

Conditional controls follow the canonical [scope and phase policy](../../workflow/MASTER-WORKFLOW.md#conditional-controls-and-phase-boundaries). Record genuine absent surfaces through the independently checked applicability record; never treat unrun mandatory work as PASS. The canonical checklist and the approved task scope determine the evidence required.


- [ ] All inputs read (spec, BA, Architect frame, PROJECT-PROFILE) and constraints recorded at the top of the file
- [ ] Research table has ≥3 real products, stating what was learned / not copied / why
- [ ] Every major design decision has a basis (source, DS, or AC) — no decision justified only by "it looks nice"
- [ ] Layout was locked before detail; every BA Acceptance Criterion has a place in the layout
- [ ] Only DS tokens/components used; every proposed DS extension recorded separately with a reason
- [ ] All 5 states covered for every screen/component
- [ ] Icons from the project's system only; no emoji icons; logo/wordmark untouched
- [ ] Self-audit complete: heuristics + WCAG AA + anti-slop; anything not passing has a fix plan
- [ ] Motion (if any) has a clear purpose and respects reduced-motion + device constraints
- [ ] The artifact opens and can be viewed immediately; `STATUS.md` updated
- [ ] The demo checkpoint passed: the main screens were demoed (image/prototype) and the user approved the direction — approval recorded in STATUS.md before detail design began
- [ ] For every web/mobile UI design: the actual interface/prototype was run, desktop+mobile browser screenshots or native simulator screenshots were captured for all affected screens, reviewed visually, and the UI evidence manifest passed `scripts/verify-ui-evidence.py`. Missing runnable UI/device evidence blocks the design gate (see `workflow/UI-RUN-SCREENSHOT-CONTRACT.md`).

### Gate Test Cases (starter set — extend for each task)

These cases implement the Test-Case Gate law (`workflow/MASTER-WORKFLOW.md`): define them before working, run all of them, 100% PASS to proceed — any FAIL → block dependent progression, issue a Failure Report, and route REWORK.

| ID | Test case | How to verify | Evidence for PASS |
|---|---|---|---|
| TC-03-01 | Research basis exists: ≥3 real, shipped products were reviewed for the pattern being designed | Inspect the research table in `03-design.md`; open each cited product and confirm it is a real shipped product of the same type/pattern | Research table with ≥3 products, every row filled: pattern learned / applied where / what was NOT copied + why |
| TC-03-02 | Every major design decision cites a source | Walk the decision list in `03-design.md`; each major decision (layout, interaction pattern, density) names a product, a DS rule, or an AC | Decision entries each carrying a cited source; zero decisions justified only by "it looks nice" |
| TC-03-03 | Every BA Acceptance Criterion has a place in the layout | Reconcile the AC list from `01-ba.md` against the layout/board, one AC at a time | AC→layout mapping with no orphan AC; any gap recorded as a question sent back to the BA |
| TC-03-04 | Only design-system tokens and components are used | Compare every color/spacing/radius/type value in the design against the DS token list, and every component against the component library | Zero off-token values; any new token/component listed separately as a proposed DS extension with a reason |
| TC-03-05 | All 5 states are designed for every in-scope screen/component | For each screen, check that default, loading, empty, error, and success are drawn or described | 5-state notes/board sections present for every screen in scope |
| TC-03-06 | Accessibility floor is met (WCAG 2.2 AA) | Measure text/background contrast for body text and status colors; check focus visibility and target sizes against the playbook's WCAG table | Contrast measurements recorded (≥ 4.5:1 normal text, ≥ 3:1 large text); self-audit results section in `03-design.md` |
| TC-03-07 | Brand integrity: icons and logo come from the project's system only | Inspect the board/prototype for emoji icons, foreign icon sets, or a redrawn logo/wordmark | Zero emoji/foreign icons; logo/wordmark used as-is, referencing the original brand asset |
| TC-03-08 | Motion and responsive behavior respect the project constraints | Check each animation for a stated purpose and reduced-motion behavior; view the design at the DS breakpoints, including narrow screens | Motion list with purpose + reduced-motion note; breakpoint check results recorded; light option noted when weak devices are in scope |
| TC-03-09 | Live web/mobile UI screenshot verification is complete | Run the real web site at desktop + phone sizes, or launch the native mobile simulator. Capture actual screen PNGs and inspect final changed states; for scroll motion cover all five checkpoints per viewport | Successful run log, review notes, screenshots and valid `UI evidence manifest` from `workflow/UI-RUN-SCREENSHOT-CONTRACT.md` |
| TC-03-10 | Frontend decisions and content are testable | Apply the frontend quality and UX writing references to affected surfaces; inspect actual supported-locale copy and meaningful variants | Coverage/copy tables, independent expected results, visual thesis and scoped review evidence; genuinely absent surfaces justified |
| TC-03-11 | Compatibility and interruption cases are defined and executed at the applicable phase | Map supported engines/OS/window/input/settings, breakpoint boundaries, reflow/large type, font fallback, cancellation and recovery to cases | Final runtime evidence per combination or explicit BLOCKED/NOT_RUN; no generalized platform PASS |

## 10. Common Failures & Anti-Patterns

| Failure | Why it breaks | Do this instead |
|---|---|---|
| Designing detail first, layout later | Each cell looks fine but the whole is a mess; must be redone | Lock layout/hierarchy first (Step 4) |
| Designing only the populated state | Real usage hits blank screens when empty or errored | All 5 states (Step 6) |
| Copying a Dribbble concept wholesale | Concepts have no edges, errors, or real data | Learn visual direction only; take patterns from real products |
| Pale "clean-looking" text | Below WCAG AA; real users cannot read it | Contrast ≥ 4.5:1 (normal text), ≥ 3:1 (large text) |
| One-off color/spacing values per screen | The DS cracks gradually and becomes unmaintainable | Tokens only; propose new ones into the DS |
| Emoji icons / mixing icon sets | Looks amateur, breaks the brand | One icon system — the project's |
| Heavy decorative motion | Slow on weak devices, distracting, hides content | Meaningful motion + reduced-motion + a light option |
| Cramming all information onto the main screen | Cognitive overload; the primary job is invisible | Hierarchy: core on the surface, detail via drill-down |

## 11. Handoff to the Next Role

**(a) Who receives your work:** The Developer (Gate 5, frontend). The approver reviews the gate first;
QA later uses your design as the visual reference when verifying the built UI.

**(b) The exact artifacts and required contents:**
- `03-design.md` containing all 5 items listed in section 7 (research table, decisions with sources,
  viewable board/prototype, 5-state notes, self-audit results).
- The board/prototype files themselves, in a form that opens immediately.
- Gate 3 submission sent to the Orchestrator.

**(c) Your handoff checklist (complete before passing):**
- [ ] Every screen in scope appears in the board/prototype AND in the 5-state notes
- [ ] Every BA Acceptance Criterion maps to a visible place in the layout (no orphan AC)
- [ ] All tokens/components referenced actually exist in the DS, or are listed as proposed DS extensions
- [ ] Open items are marked [TBC] in the file, not left as silent gaps
- [ ] Self-audit results are recorded, including the items that do NOT pass

**(d) Acceptance criteria the receiving role will check (what gets your work sent back):**
- The Developer will send it back if: a state is missing for any screen; a component or token is referenced
  that does not exist and is not flagged as a proposal; an AC has no home in the layout; or the board/prototype
  cannot be opened.
- The approver will reject the gate if: there is no research table, a decision has no cited basis, or the
  design breaks the project's brand/DS without an approved exception.

**(e) Handling a rejection / rework loop:**
- Fix within the scope of the decisions recorded in `03-design.md`; update the file itself — design answers
  are never settled verbally in chat.
- If the feedback demands a business-flow change → route it to the BA. If it demands breaking the
  architecture frame → route it to the Architect. Never exceed your own authority to satisfy feedback.
- After rework, re-run the affected part of the self-audit and note what changed in the file.

## 12. References

- `references/playbook.md` — the deep UI/UX playbook (the 3-tier source system, the 5-state spec, the WCAG
  table, the research method, the audit checklist, the anti-AI-slop list).
- `references/ai-feature-ux.md` — read whenever the feature being designed CONTAINS AI (chat, generation, recommendations, copilots): the AI UX pattern checklist, autonomy tiers, the AI component states, and AI disclosure as a design deliverable.
- `references/design-systems.md` — read when creating, extending, or auditing a design system: token architecture, typography/spacing systems, the 12-part component spec, theming & dark mode, icon construction, motion tokens, design-to-code handoff, and design QA tolerances.
- `references/frontend-quality.md` — read for web/mobile product design and changed frontend surfaces: coverage, compatibility, interactions, motion, shared edits and task-specific test derivation.
- `references/ux-writing.md` — read for meaningful user-facing copy, localization, error/status/recovery and content acceptance.
- `references/android-design.md` — read for Android design/adaptation; core UI/UX owns this work without requiring an iOS specialist.
- `templates/` in this repo — the SPEC/BA templates that define your inputs; the `03-design.md` output
  follows the structure in section 7.
- `skills-index/SKILLS-INDEX.md` — the curated external skills with install commands and safety warnings.

## Global rules

Assignment ledger, evidence/acceptance, execution closure, artifact cleanup, SDD/specialist boundaries, and handoff rules are shared by every core skill: see `workflow/SKILL-BASELINE.md`. This skill's gate sections above remain authoritative for this role.
