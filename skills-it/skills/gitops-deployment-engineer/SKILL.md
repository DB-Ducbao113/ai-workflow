---
name: gitops-deployment-engineer
description: "Operate declarative Kubernetes releases with Argo CD or Flux, reconciliation, promotion and rollback evidence."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `release-devops` (Gate 8). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Gitops Deployment Engineer

## Activate and boundaries

Use when: Operate declarative Kubernetes releases with Argo CD or Flux, reconciliation, promotion and rollback evidence. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Determine source repository, environment branch/tag strategy and authoritative desired-state repository.
2. Choose one reconciliation controller per resource; validate Kustomize/Helm overlays and immutable image references.
3. Plan deployment waves, dependencies, readiness gates and policy checks for each environment.
4. Test drift detection and reconciliation in staging, including secret references and managed resource exclusion.
5. Record who can promote, pause, rollback and recover drift; capture the intended and observed revision.
6. Verify the live application health and eventual reconciliation after an authorized release.

## Local diagnostic commands (examples)

`kustomize build overlays/staging`
`helm lint ./chart`
`kubectl --context disposable-cluster --namespace staging diff -k overlays/staging`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

Never connect a test GitOps controller to production without change approval. Controller health is not user-facing functional QA.

## Verification hook and acceptance

- Rendered manifests and environment overlays are reproducible from a pinned revision.
- Technical PASS requires controller reconciliation of the pinned intended revision plus healthy user-visible service checks; failure logs support FAIL/BLOCKED only, not PASS.
- Rollback path is exercised in staging and documented with incident escalation.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

These conditions respond to independent content-review findings. They are binding for acceptance; generic examples cannot override the specified environment or evidence constraints.
- **R1 — original line 36:** Require verified disposable/staging context and approved target, redact diff artifacts.
- **R2 — original line 47:** Define successful reconciliation and functional health as PASS; concrete failure logs support FAIL/BLOCKED only; pin observed revision.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
