---
name: web-design-system-engineer
description: "Unify website visual language through tokens, component composition and documented state/motion behavior."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `ui-ux-design` (Gate 3). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Web Design System Engineer

## Activate and boundaries

Use when: Unify website visual language through tokens, component composition and documented state/motion behavior. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Inventory typography, color scales, spacing, radii, elevation, icon style and existing product layouts.
2. Define semantic tokens for contrast-safe surfaces, focus states, data density and responsive breakpoints.
3. First obtain an approved representative screen/demo; then specify component semantics, variants and empty/loading/error/disabled states for Gate 5 implementation.
4. Establish motion ownership and transition durations with reduced-motion handling per component.
5. After reference-demo approval, verify implemented reference screens with real desktop/mobile screenshots and interaction logs.
6. Publish a migration map for replacing ad hoc styles, with a rule against duplicate token systems.

## Local diagnostic commands (examples)

`rg -n "#[0-9a-fA-F]{6}" src/`
`./node_modules/.bin/playwright test --project=chromium`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

Do not apply a global restyle without approval of a representative component and screen. A Figma file alone does not validate runtime output.

## Verification hook and acceptance

- Reference components share tokens and state conventions across at least two feature areas.
- All key states and keyboard focus are visible and manually reviewed.
- Screen captures show consistent spacing, shapes and icon geometry without clipping.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

The following conditions were added after an independent reviewer challenged the first draft. They are binding acceptance requirements, not suggestions; conflicts with generic example commands are resolved in favor of these controls.
- **R1 — 27:** Add explicit user-approved demo and STATUS.md evidence before component-detail production, route implementation to Gate 5.
- **R2 — 35:** Use pinned installed project runner with no implicit download.
- **R3 — 46:** Add measurable contrast, keyboard semantics, reduced-motion and full state matrix with runtime evidence.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
