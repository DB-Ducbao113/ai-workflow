---
name: kubernetes-platform-engineer
description: "Design Kubernetes namespaces, controllers, resource budgets, upgrades and multi-tenant platform boundaries."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `solution-architect` (Gate 2). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Kubernetes Platform Engineer

## Activate and boundaries

Use when: Design Kubernetes namespaces, controllers, resource budgets, upgrades and multi-tenant platform boundaries. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Profile clusters, workloads, topology, traffic and compliance constraints; inventory existing controllers and policies.
2. Map deployments, stateful workloads, autoscaling, disruption budgets and storage to explicit availability goals.
3. Define namespace, RBAC, network, quota and admission boundaries; minimize cluster-scope privileges.
4. Review version compatibility of CRDs, Helm charts, Ingress and API deprecations before scheduling upgrades.
5. Prototype changes against a disposable cluster or static manifest render; exercise failure and rollout behavior.
6. Supply architecture decision, migration phases and measurable capacity/security acceptance criteria to Gate 8.

## Local diagnostic commands (examples)

`kubectl --context disposable-cluster api-resources`
`kubectl --context disposable-cluster --namespace staging diff -f manifests/`
`helm template example ./chart`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

A Helm template is not proof that a live cluster can schedule or run the workload. Architecture approval precedes rollout.

## Verification hook and acceptance

- Manifests pass version-matched schema and admission checks, have required resources/probes/affinity/disruption budgets, and pass an authorized disposable rollout/isolation test when in scope; unavailable runtime coverage is BLOCKED.
- Cross-namespace access and storage failure modes are reviewed with owner evidence.
- A staged rollback and owner responsibilities are documented; no implicit production apply.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

These conditions respond to independent content-review findings. They are binding for acceptance; generic examples cannot override the specified environment or evidence constraints.
- **R1 — original line 35:** Require named authorized test context/namespace; keep offline render checks distinct.
- **R2 — original line 46:** Use version-matched schema/admission checks and actual disposable rollout/isolation tests when in scope; preserve missing runtime as BLOCKED.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
