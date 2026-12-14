---
name: repository-topology-engineer
description: "Map repository ownership, dependency graph and modular boundaries before restructuring or splitting repos."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `solution-architect` (Gate 2). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Repository Topology Engineer

## Activate and boundaries

Use when: Map repository ownership, dependency graph and modular boundaries before restructuring or splitting repos. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Inventory languages, packages, shared libraries, build roots, scripts, ownership and cross-repository references.
2. Build a directed import/build dependency graph and locate cycles, high-degree modules and unstable boundaries.
3. Measure build/test isolation, caching behavior and dependency change radius.
4. Propose feature-oriented package boundaries with public contracts, version ownership and migration plan.
5. Prototype an extraction in a disposable proof-only checkout; production module moves require a separately authorized Gate 5 implementation and consistent consumer contracts.
6. Record an ADR, phased rollback and owners before expanding the refactor.

## Local diagnostic commands (examples)

`rg --files -g "package.json" -g "pubspec.yaml" -g "go.mod"`
`git diff --stat`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

Splitting repositories is not inherently cleaner; quantify integration and release overhead before extracting boundaries.

## Verification hook and acceptance

- Dependency cycles introduced by the new layout are zero or explicitly accepted.
- Relevant builds/tests pass before and after with unchanged externally visible contracts.
- The graph and package ownership allow developers to locate a feature without scanning the entire repository.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

The following conditions were added after an independent reviewer challenged the first draft. They are binding acceptance requirements, not suggestions; conflicts with generic example commands are resolved in favor of these controls.
- **R1 — 29:** Make pilot a disposable non-product proof or route actual extraction to approved Gate 5 developer; record prerequisite approvals.
- **R2 — 47:** Require graph artifact, supported-language coverage, unknown dynamic edges, representative lookup and stale graph detection.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
