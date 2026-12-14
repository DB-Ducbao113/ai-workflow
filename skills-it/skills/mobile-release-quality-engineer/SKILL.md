---
name: mobile-release-quality-engineer
description: "Verify native and Flutter releases across permissions, lifecycle, device sizes, offline data and store delivery gates."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `qa-tester` (Gate 7). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Mobile Release Quality Engineer

## Activate and boundaries

Use when: Verify native and Flutter releases across permissions, lifecycle, device sizes, offline data and store delivery gates. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Identify platforms, minimum OS, target devices, app version/build numbers and feature flags for the release.
2. Test cold start, background/foreground, interruption, permissions denied/revoked and degraded network states.
3. Verify persistence, retry deduplication, offline sync and lifecycle cleanup using real simulator/device records.
4. Inspect accessibility, keyboard, dynamic text and layout on representative small/large screens.
5. Check signing, entitlements, package sizes, privacy declarations, crash reporting and rollback procedures.
6. Attach simulator/device logs, screenshots, CI artifacts and a PASS/FAIL/BLOCKED matrix for each feature.

## Local diagnostic commands (examples)

`flutter analyze`
`flutter test`
`flutter build apk --release`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

Passing unit tests does not prove native permission behavior. Do not mark unavailable physical-device requirements PASS.

## Verification hook and acceptance

- Critical workflows pass on every approved in-scope platform/device with true runtime evidence; required unavailable targets stay BLOCKED and out-of-scope targets need recorded approval.
- No duplicate or lost records occur during offline resume, denied permission or sync retries.
- Release artifacts and signing metadata match the reviewed commit and configuration.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

The following conditions were added after an independent reviewer challenged the first draft. They are binding acceptance requirements, not suggestions; conflicts with generic example commands are resolved in favor of these controls.
- **R1 — 36:** Use project-specific iOS/Android runtime test commands and release-mode build/signature verification in isolated authorized scope; keep debug build evidence separate.
- **R2 — 46:** Require all explicitly in-scope platforms/devices, with approved out-of-scope rationale and BLOCKED for mandatory unavailable targets.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
