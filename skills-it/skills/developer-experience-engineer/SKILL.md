---
name: developer-experience-engineer
description: "Reduce developer setup friction with deterministic tooling, version pinning and measurable feedback loops."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `developer` (Gate 5). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Developer Experience Engineer

## Activate and boundaries

Use when: Reduce developer setup friction with deterministic tooling, version pinning and measurable feedback loops. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Measure fresh-clone bootstrap duration, reproducibility, test turnaround and failure points across supported platforms.
2. Inventory toolchain versions, lockfiles, environment examples, project scripts and undocumented prerequisites.
3. Define one-command bootstrap and local verification with explicit read-only/dangerous operation boundaries.
4. Consolidate redundant scripts, update unsupported dependencies and preserve compatibility notes.
5. Add actionable error messages, onboarding checks and CI parity without hiding underlying failure.
6. Retest on a clean environment and record time saved, observed failures and upgrade rollback.

## Local diagnostic commands (examples)

`python3 -m pip check`
`uv lock --check`
`git diff --check`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

Do not trade security for setup speed. Avoid forcing a new package manager without compatibility analysis.

## Verification hook and acceptance

- An unprepared developer can bootstrap from documentation with no undisclosed credentials.
- Validate lockfile freshness and platform-specific resolved dependency graphs in clean isolated developer and CI environments.
- Onboarding and core tests run with measured stable duration and intelligible errors.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

The following conditions were added after an independent reviewer challenged the first draft. They are binding acceptance requirements, not suggestions; conflicts with generic example commands are resolved in favor of these controls.
- **R1 — 35:** Use explicit disposable venv, authorized network/install, pinned uv version; validate lock consistency with the applicable locked mode before syncing.
- **R2 — 47:** Record platform matrix, exact resolved graph or allowed markers, lock checks, and clean environment bootstrap.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
