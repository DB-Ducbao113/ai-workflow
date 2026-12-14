---
name: cloud-cost-engineer
description: "Analyze cloud cost drivers and choose reversible savings without violating availability or security budgets."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `solution-architect` (Gate 2). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Cloud Cost Engineer

## Activate and boundaries

Use when: Analyze cloud cost drivers and choose reversible savings without violating availability or security budgets. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Collect invoices and usage by account, service, region, owner, tags and time period; separate credits from gross costs.
2. Calculate baseline workload demand, unit economics and idle/overprovisioned resource distribution.
3. Identify savings levers for instances, network egress, object storage, database and reservations; note commitments and lock-in.
4. Model optimistic/base/worst demand with explicit price dates and assumptions.
5. Propose reversible rightsizing or scheduling trials with latency/availability guardrails; actual changes need separately authorized Gate 5 implementation, Gate 8 release and Gate 7 performance verification.
6. Verify cost changes over a meaningful billing interval and compare measured service outcomes.

## Local diagnostic commands (examples)

`aws ce get-cost-and-usage --profile approved-readonly-cost --time-period Start=2026-11-01,End=2026-12-01 --granularity MONTHLY --metrics UnblendedCost`
`gcloud billing accounts list`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

Do not claim a discount from list prices as realized spend. Reserved commitments require explicit financial owner approval.

## Verification hook and acceptance

- Savings estimates are traceable to usage/price source and time window.
- Potential regressions in capacity, egress, retention or security have quantitative guardrails.
- Post-change billing and performance are measured against the same baseline.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

These conditions respond to independent content-review findings. They are binding for acceptance; generic examples cannot override the specified environment or evidence constraints.
- **R1 — original line 34:** Require an authorized redacted cost export or scoped read-only cost query with explicit account/period/currency and price assumptions.
- **R2 — original line 29:** Require separate Gate 5/8 authorization for real rightsizing and Gate 7 performance verification; architectural estimates stay separate from realized spend.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
