---
name: event-driven-systems-engineer
description: "Design asynchronous event boundaries, idempotent consumers, outboxes and failure-compensated workflows."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `solution-architect` (Gate 2). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Event Driven Systems Engineer

## Activate and boundaries

Use when: Design asynchronous event boundaries, idempotent consumers, outboxes and failure-compensated workflows. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Map commands, events, owners, topics, delivery guarantee and source-of-truth state transitions.
2. Define event schemas, version compatibility, ordering keys, partitioning and replay requirements.
3. Design outbox/inbox or equivalent atomicity across database and broker boundaries.
4. Specify idempotency, retries, poison-message handling, dead-letter policy and backpressure.
5. Model multi-step sagas and compensations explicitly; account for partial failure and concurrency.
6. Verify replay, deduplication and state projection rebuild against deterministic fixtures.

## Local diagnostic commands (examples)

`python3 -m pytest tests/integration/test_event_replay.py -q`
`git diff --check`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

Do not describe a multi-service transaction as atomic without a proven commit mechanism. Exactly-once delivery claims require evidence.

## Verification hook and acceptance

- Duplicate messages preserve idempotent state; out-of-order messages follow declared partition/order contracts and invalid reordering is detected and rejected.
- A crash between state commit and event publication can recover without silent loss.
- Replayed events rebuild projections with auditable offsets and schema versions.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

The following conditions were added after an independent reviewer challenged the first draft. They are binding acceptance requirements, not suggestions; conflicts with generic example commands are resolved in favor of these controls.
- **R1 — 34:** Add a pinned project's actual broker integration/fixture test command with crash, retry, ordering and replay assertions.
- **R2 — 45:** Declare ordering/partition guarantees and explicitly test permitted reordering versus detected/rejected invalid order.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
