---
name: postgresql-performance-engineer
description: "Diagnose PostgreSQL query plans, indexes, transaction contention and safe performance regressions."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `developer` (Gate 5). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Postgresql Performance Engineer

## Activate and boundaries

Use when: Diagnose PostgreSQL query plans, indexes, transaction contention and safe performance regressions. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Capture schema, indexes, query parameters, row counts, version, statistics and latency distribution under representative load.
2. Use EXPLAIN ANALYZE with buffers in a safe environment; identify scans, join misestimates, sorts, spills and locks.
3. Choose index types and selectivity-aware partial/composite indexes; assess write amplification and storage.
4. Review connection pooling, transaction duration, isolation and N+1 patterns at application call sites.
5. Test query and index changes with the original workload, including cold/warm cache and concurrent writes.
6. Provide online index/rollback plan, migration risk and production telemetry to the release owner.

## Local diagnostic commands (examples)

`psql -c "EXPLAIN (ANALYZE, BUFFERS) SELECT 1;"`
`psql -c "SELECT pid, backend_type, state, wait_event_type FROM pg_stat_activity LIMIT 5;"`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

EXPLAIN ANALYZE executes the query; do not run write statements in production. An index may worsen inserts or storage.

## Verification hook and acceptance

- Before/after p50/p95 and query buffers compare identical inputs and workload.
- Explain plans, p95 latency, buffers and lock durations meet predeclared workload budgets; sequential scans can be valid when justified by selectivity.
- Correctness and transactional behavior remain unchanged across concurrency tests.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

The following conditions were added after an independent reviewer challenged the first draft. They are binding acceptance requirements, not suggestions; conflicts with generic example commands are resolved in favor of these controls.
- **R1 — 35:** Use explicitly selected non-sensitive metadata, redact query text, specify approved database and statement timeout.
- **R2 — 46:** Define workload-specific p95/buffer/lock budgets and compare planner estimates and observed rows, not index presence alone.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
