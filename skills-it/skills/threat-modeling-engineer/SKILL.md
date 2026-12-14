---
name: threat-modeling-engineer
description: "Produce scoped threat models, trust boundaries, STRIDE risks and verifiable mitigations for architecture changes."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `security-engineer` (Gate 4). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Threat Modeling Engineer

## Activate and boundaries

Use when: Produce scoped threat models, trust boundaries, STRIDE risks and verifiable mitigations for architecture changes. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Identify assets, actors, entry points, data flows, secrets and existing control boundaries from real diagrams.
2. Build a data-flow diagram with process/store/external trust boundaries and misuse cases.
3. Enumerate STRIDE threats per element and prioritize by exploitability, impact and current protections.
4. Trace each accepted threat to an owner, requirement and mitigation control; record residual risk.
5. Map verification to automated or manual security checks, including negative authentication/authorization cases.
6. Update the model when flows, privileges or deployment topology change, then confirm resolved findings.

## Local diagnostic commands (examples)

`git diff -- architecture/`
`rg -l "auth|secret|token" src/`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

Do not perform live exploitation against systems without scope authorization. A diagram with no abuse cases is not threat modeling.

## Verification hook and acceptance

- Every external entry and sensitive data flow has a documented trust boundary.
- High-severity threats have accountable treatment or explicit recorded acceptance.
- Control checks demonstrate behavior beyond a checklist declaration.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

The following conditions were added after an independent reviewer challenged the first draft. They are binding acceptance requirements, not suggestions; conflicts with generic example commands are resolved in favor of these controls.
- **R1 — 46:** Require authorized risk-owner decision, expiry and residual-risk evidence; do not convert missing control validation into PASS.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
