---
name: data-pipeline-quality-engineer
description: "Build versioned ingestion and transformation checks for completeness, lineage and reproducible data quality."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `qa-tester` (Gate 7). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Data Pipeline Quality Engineer

## Activate and boundaries

Use when: Build versioned ingestion and transformation checks for completeness, lineage and reproducible data quality. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Record upstream owners, refresh cadence, schemas, data contracts, freshness limits and PII classification.
2. Specify per-stage completeness, uniqueness, accuracy, nullability and referential invariants.
3. Specify and independently test staged loads, checkpoints, retry, deduplication and drift with isolated QA fixtures; production implementation belongs to developer Gate 5.
4. Trace lineage from source to materialized output including transformation code revision and runtime configuration.
5. Run sample-to-production reconciliation, late-arriving records, failed batch reruns and backfills.
6. Publish quality trends and quarantine rules with owners for investigation and recovery.

## Local diagnostic commands (examples)

`dbt --profiles-dir tests/isolated-dbt --target disposable test --no-store-failures`
`dbt --profiles-dir tests/isolated-dbt --target disposable source freshness`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

Schema-valid rows can still be incorrect; test business invariants. Never send raw PII to dashboards or LLM logs.

## Verification hook and acceptance

- Input/output totals reconcile under documented filters and late-arrival windows.
- Duplicate-run and retry tests are idempotent with no unintended deletions.
- Data lineage and failing-row examples are available without exposing sensitive fields.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

The following conditions were added after an independent reviewer challenged the first draft. They are binding acceptance requirements, not suggestions; conflicts with generic example commands are resolved in favor of these controls.
- **R1 — 27:** Route production code changes to developer/Gate 5; QA implements isolated checks/fixtures and independently verifies.
- **R2 — 35:** Require explicit isolated/read-only target and redacted failure evidence. Verify effective dbt resource configuration: store_failures: true overrides a no-store-failures CLI option, so any such test must use a disposable write-authorized schema and redact retained failure tables; a production/read-only target is not assumed safe.
- **R3 — 45:** Add measured freshness threshold and negative stale/quarantine/resume tests.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
