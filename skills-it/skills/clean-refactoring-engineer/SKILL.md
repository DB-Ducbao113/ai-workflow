---
name: clean-refactoring-engineer
description: "Refactor tangled code into cohesive modules while proving behavior, data and public interfaces are preserved."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `developer` (Gate 5). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Clean Refactoring Engineer

## Activate and boundaries

Use when: Refactor tangled code into cohesive modules while proving behavior, data and public interfaces are preserved. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Capture baseline tests, public interfaces, call sites, import cycles, feature flags and known runtime behavior.
2. Identify a single responsibility boundary and list all call sites impacted by the move.
3. Extract small pure or side-effect-controlled units; keep business rules and state transitions explicit.
4. Delete obsolete code paths only after call graph and runtime usage checks prove they are redundant.
5. Add focused regression/property tests for behavior at the boundary, including edge cases and cancellation.
6. Compare before/after outputs, performance where relevant and clean architecture metrics, then document remaining debt.

## Local diagnostic commands (examples)

`rg -n "class |function |def " src/`
`git diff --check`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

Do not treat formatting alone as clean code. Never remove a path based only on a grep miss when runtime indirection exists.

## Verification hook and acceptance

- Behavioral invariants are equivalent across the refactor; compare exact artifacts when required and normalize documented nondeterministic fields only under approved tolerance.
- No new dependency cycles, duplicate rule implementations or orphaned call paths remain.
- The changed module has a documented contract and a predeclared maximum affected-consumer change radius, with explicit exceptions approved before implementation.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

The following conditions were added after an independent reviewer challenged the first draft. They are binding acceptance requirements, not suggestions; conflicts with generic example commands are resolved in favor of these controls.
- **R1 — 45:** Require documented semantic invariants and deterministic normalization; retain exact equality when the contract requires it.
- **R2 — 47:** Define affected consumers and predeclared maximum change radius or explicit approved exceptions.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
