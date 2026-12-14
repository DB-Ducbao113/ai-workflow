---
name: ci-pipeline-engineer
description: "Build reproducible GitHub Actions or GitLab CI pipelines with least privilege, caches and release gates."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `release-devops` (Gate 8). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Ci Pipeline Engineer

## Activate and boundaries

Use when: Build reproducible GitHub Actions or GitLab CI pipelines with least privilege, caches and release gates. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Map each pipeline job to its requirements, secrets, source refs and execution privileges.
2. Use pinned runner/tool versions and safe cache keys; pin third-party actions, includes and build images to reviewed immutable SHAs/digests; avoid untrusted checkout contexts.
3. Run lint, unit, integration, SAST and artifact checks in the least costly reliable order.
4. Verify branch protection, required checks, workflow concurrency and rollback semantics.
5. Produce content-addressed artifacts with provenance and environment-specific promotion authorization.
6. Reproduce one failed and one successful pipeline path; ensure failure blocks merge/deployment as specified.

## Local diagnostic commands (examples)

`actionlint`
`git diff -- .github/workflows/`
`git diff -- .gitlab-ci.yml`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

A green CI badge is not end-to-end application QA. Never auto-deploy from an untrusted PR context.

## Verification hook and acceptance

- Invalid configuration or failed test reliably fails CI with useful diagnostics.
- Secrets cannot leak to untrusted forks, artifacts or logs.
- Deploy jobs require the gate verdict AND separate explicit environment/publication authorization; record the reviewed release SHA and all prerequisite checks.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

The following conditions were added after an independent reviewer challenged the first draft. They are binding acceptance requirements, not suggestions; conflicts with generic example commands are resolved in favor of these controls.
- **R1 — 26:** Pin external actions/includes and build images to reviewed immutable references; preserve version-update review.
- **R2 — 48:** Require explicit environment authorization, reviewed release SHA and verified gate prerequisites; separate technical verdict from publication permission.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
