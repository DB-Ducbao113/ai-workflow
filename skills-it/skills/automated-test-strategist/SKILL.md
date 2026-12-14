---
name: automated-test-strategist
description: "Design risk-based unit, integration, contract and E2E coverage that verifies behavior instead of implementation details."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `qa-tester` (Gate 7). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Automated Test Strategist

## Activate and boundaries

Use when: Design risk-based unit, integration, contract and E2E coverage that verifies behavior instead of implementation details. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Map functional requirements to hazards, boundary states and observable outcomes.
2. Choose unit tests for pure logic, integration tests for real boundaries, and E2E tests for critical user journeys.
3. Construct fixtures with deterministic clocks, inputs, resource cleanup and realistic failure states.
4. Test negative paths, retries, concurrency, offline behavior and accessibility where applicable.
5. Instrument flaky tests with seeds, traces and replayable scenarios; fix the cause instead of extending timeouts.
6. Publish a coverage matrix linking each requirement to passing evidence and unresolved BLOCKED cases.

## Local diagnostic commands (examples)

`pytest -q`
`flutter test`
`python3 -m unittest discover -q`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

Snapshot-only or mock-only tests cannot establish a working user journey. Do not mark intentionally unrun tests PASS.

## Verification hook and acceptance

- Every high-risk requirement has at least one independently observable assertion.
- Tests fail for representative injected defects and pass after restoration.
- CI evidence includes environment, commit, versions and preserved failure traces.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

The following conditions were added after an independent reviewer challenged the first draft. They are binding acceptance requirements, not suggestions; conflicts with generic example commands are resolved in favor of these controls.
- **R1 — 30:** Require complete mapping of all mandatory requirements to PASS/FAIL/BLOCKED/NOT_RUN, negative cases and evidence; no missing rows.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
