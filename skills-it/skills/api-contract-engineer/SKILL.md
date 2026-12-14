---
name: api-contract-engineer
description: "Design and test versioned HTTP API contracts, OpenAPI schemas and consumer-compatible changes."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `solution-architect` (Gate 2). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Api Contract Engineer

## Activate and boundaries

Use when: Design and test versioned HTTP API contracts, OpenAPI schemas and consumer-compatible changes. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. List clients and operations with request semantics, error handling, authentication and idempotency needs.
2. Design resource URIs, pagination, filtering, rate behavior and stable identifiers; distinguish 4xx from 5xx failures.
3. Create OpenAPI 3.1 schemas with nullable/required rules, examples, auth scopes and problem details.
4. Compare new contracts to the previously released version and flag removals, type changes and response compatibility.
5. Generate schema/contract tests with negative cases, authorization boundaries and real provider behavior.
6. Document deprecation, version negotiation and consumer migration support.

## Local diagnostic commands (examples)

`./node_modules/.bin/redocly lint openapi.yaml`
`./node_modules/.bin/spectral lint openapi.yaml`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

Schema generation alone does not prove response behavior or authorization. Do not silently rename consumer fields.

## Verification hook and acceptance

- OpenAPI validates and each public operation has positive, negative and boundary examples.
- Backward-compatibility diff is attached; breaking changes have a migration decision.
- Real-provider contract tests must exercise actual responses, negative cases and authorization. Mock-only tests are component evidence; real-provider coverage remains BLOCKED until executed.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

The following conditions were added after an independent reviewer challenged the first draft. They are binding acceptance requirements, not suggestions; conflicts with generic example commands are resolved in favor of these controls.
- **R1 — 34:** Use the repository-pinned Redocly CLI with no implicit install, or require explicit install/version approval.
- **R2 — 29:** Make mock evidence component-only and mark real contract behavior BLOCKED until actual provider cases run.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
