---
name: llm-evaluation-engineer
description: "Benchmark LLM and agent changes with frozen datasets, judge calibration and regression-resistant metrics."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `qa-tester` (Gate 7). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Llm Evaluation Engineer

## Activate and boundaries

Use when: Benchmark LLM and agent changes with frozen datasets, judge calibration and regression-resistant metrics. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Define target behaviors, failure costs, model/prompt/tool versions and sensitive-data boundaries.
2. Freeze representative datasets with adversarial, multilingual and edge-case prompts; label provenance and consent.
3. Use deterministic checks for schema, tool arguments and factual reference matching before LLM-as-judge scoring.
4. Calibrate human and automated graders on disagreements and report uncertainty intervals.
5. Compare candidate with baseline using paired cases, latency, token cost and safety metrics.
6. Create a CI regression gate with explicit failure triage and manual escalation for ambiguous cases.

## Local diagnostic commands (examples)

`python3 -m pytest tests/evals -q`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

Do not use a single judge prompt as ground truth. Training and evaluation data must be separated to avoid leakage.

## Verification hook and acceptance

- Each benchmark row has input, expected criterion, observed output, grading rationale and version metadata.
- Score gains hold across representative slices without unacceptable safety or latency regressions.
- Known-bad mutations are detected; stochastic runs report variance and cannot hide flaky failures.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

The following conditions were added after an independent reviewer challenged the first draft. They are binding acceptance requirements, not suggestions; conflicts with generic example commands are resolved in favor of these controls.
- **R1 — 45:** Predeclare slice-specific non-regression thresholds, confidence/variance protocol, safety hard stops and paired baseline criteria.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
