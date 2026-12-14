---
name: incident-slo-engineer
description: "Define SLOs, error budgets, incident response and evidence-based postmortem recovery workflows."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `release-devops` (Gate 8). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Incident Slo Engineer

## Activate and boundaries

Use when: Define SLOs, error budgets, incident response and evidence-based postmortem recovery workflows. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Name the customer-facing service, SLI numerator/denominator and measurement window; define explicit zero-request, missing, late and invalid telemetry states, never interpreting absent data as healthy.
2. Set time windows, SLO targets and burn-rate thresholds tied to impact, excluding planned maintenance only by policy.
3. Specify paging thresholds, ownership, handoff and status communication using source-of-truth telemetry.
4. During incidents preserve a timestamped impact timeline, hypothesis log, mitigation approvals and rollback state.
5. Verify recovery via SLI and functional smoke tests, not silence of alerts alone.
6. Produce a blameless postmortem with contributing factors, actionable prevention work, owners and due dates.

## Local diagnostic commands (examples)

`promtool check rules slo-alerts.yml`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

Avoid labeling an incident resolved before service restoration is observed. Do not invent timestamps or causes.

## Verification hook and acceptance

- SLIs are independently recomputed with no-traffic/missing-data cases; positive/negative burn-rate threshold tests, actual paging and sustained functional recovery across predeclared windows are evidenced.
- Incident timeline distinguishes event time, discovery time and mitigation time.
- Follow-up actions include evidence of implementation and a measurable regression check.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

These conditions respond to independent content-review findings. They are binding for acceptance; generic examples cannot override the specified environment or evidence constraints.
- **R1 — original line 25:** Define zero denominator, missing/late measurements and window semantics; never report absent data as success.
- **R2 — original line 44:** Add actual positive/negative threshold evaluation, paging evidence and predeclared recovery windows with service smoke checks.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
