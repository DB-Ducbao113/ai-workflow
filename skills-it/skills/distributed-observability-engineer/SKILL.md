---
name: distributed-observability-engineer
description: "Design measurable logs, metrics and traces that diagnose cross-service latency and failure paths."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `qa-tester` (Gate 7). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Distributed Observability Engineer

## Activate and boundaries

Use when: Design measurable logs, metrics and traces that diagnose cross-service latency and failure paths. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Select a concrete user journey and enumerate service hops, request IDs, queue boundaries and external dependencies.
2. Define RED/USE metrics, stable labels, log retention and trace/span context propagation; set cardinality limits.
3. Gate 5 developer implements production structured errors and latency histograms; Gate 7 may instrument isolated fixtures and independently verify propagation, sampling and privacy constraints.
4. Correlate trace IDs across ingress, application, worker and database; validate clocks and context across async boundaries.
5. Gate 5 developer/operator implements production dashboards and alerts based on user-impact SLIs; Gate 7 validates symptoms, causes, thresholds and paging independently in isolated QA.
6. Inject a controlled failure or slow dependency in a test environment and verify end-to-end observability.

## Local diagnostic commands (examples)

`promtool check rules alerts.yml`
`curl -fsS http://localhost:9090/-/healthy`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

Avoid user IDs as metric labels and sensitive request bodies in traces. A pretty dashboard is not evidence of detection.

## Verification hook and acceptance

- A known failing request can be followed through service spans and logs without exposing credentials or personal data.
- Metric labels remain bounded and dashboards distinguish error/latency from saturation.
- Alert rules pass positive and negative time-series evaluation and demonstrate delivery and recovery against a controlled SLI violation, with a working diagnostic/runbook link; syntax and health endpoint alone are insufficient.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

These conditions respond to independent content-review findings. They are binding for acceptance; generic examples cannot override the specified environment or evidence constraints.
- **R1 — original line 27:** Route product instrumentation changes through Gate 5; Gate 7 may instrument isolated test fixtures and independently verify.
- **R2 — original line 34:** Require rule evaluation on positive/negative time series and actual controlled alert delivery with runbook and recovery evidence.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
