---
name: schema-migration-engineer
description: "Plan reversible SQL schema and data migrations with expand-contract rollout and data preservation."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `developer` (Gate 5). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Schema Migration Engineer

## Activate and boundaries

Use when: Plan reversible SQL schema and data migrations with expand-contract rollout and data preservation. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Inventory affected tables, constraints, database versions, call sites, retention obligations and deployed client compatibility.
2. Separate expand, dual-read/write or backfill, verification, and contract/removal stages with an explicit rollout order.
3. Estimate lock time, replication impact and backfill batch size; avoid long transactions on hot tables.
4. Run migrations against production-like snapshots using anonymized datasets and integrity assertions.
5. Specify checkpoints, resume markers, rollback state and acceptance of irreversible transformations.
6. Verify old/new application versions and data correctness before deprecating compatibility paths.

## Local diagnostic commands (examples)

`psql -v ON_ERROR_STOP=1 -1 -d disposable_migration_db -f migrations/001_expand.sql`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

Do not assume rollback SQL restores overwritten user data; require backups and explicit irreversible-step review.

## Verification hook and acceptance

- Forward migration and rollback/roll-forward are actually rehearsed on disposable snapshots with data checksums; dry-run planning alone is insufficient.
- Row counts, constraints and representative records match accepted invariants.
- Migration can be resumed without double-applying a batch or losing data.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

The following conditions were added after an independent reviewer challenged the first draft. They are binding acceptance requirements, not suggestions; conflicts with generic example commands are resolved in favor of these controls.
- **R1 — 34:** Require explicit disposable DB identity, backup, transaction or nontransactional checkpoint strategy, and approval for actual apply.
- **R2 — 44:** Require an actual restore rehearsal on a disposable snapshot with checksums/invariants and old/new client compatibility.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
