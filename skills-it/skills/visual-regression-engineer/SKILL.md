---
name: visual-regression-engineer
description: "Verify visual changes using measured screenshot diffs, design tokens, responsive states and accessible interaction journeys."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `qa-tester` (Gate 7). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Visual Regression Engineer

## Activate and boundaries

Use when: Verify visual changes using measured screenshot diffs, design tokens, responsive states and accessible interaction journeys. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Inventory target routes, viewport sizes, pixel ratio, color schemes, motion settings and key UI states.
2. Capture baseline screenshots from an approved build with stable fixtures and fonts.
3. Compare alignment, clipping, typography, icon centering, contrast, hierarchy and full scroll extent.
4. Exercise transitions at start/middle/end, hover/focus, loading/error/empty states and reduced-motion fallback.
5. Combine pixel diffs with semantic DOM and keyboard/screen reader checks to avoid misleading visual-only PASS.
6. Attach annotated evidence with changed regions, reproducible capture commands and review decisions.

## Local diagnostic commands (examples)

`./node_modules/.bin/playwright test --project=chromium`
`python3 -m pytest tests/visual -q`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

A screenshot without interaction state or source commit is not sufficient. Do not mask visual defects with broad diff tolerances.

## Verification hook and acceptance

- Targeted states have actual browser screenshots at desktop and mobile widths.
- Unapproved visual drift and responsive overflow are detected by image/dimension assertions.
- Keyboard/semantics and transitions pass independent checks; tolerated differences are documented.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

The following conditions were added after an independent reviewer challenged the first draft. They are binding acceptance requirements, not suggestions; conflicts with generic example commands are resolved in favor of these controls.
- **R1 — 34:** Run existing pinned local runner with no implicit install; record browser binary and screenshot environment.
- **R2 — 45:** Require UI evidence manifest, all affected states/scroll checkpoints, actual interaction logs and independent inspection; mark missing cases BLOCKED.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
