---
name: container-platform-security-engineer
description: "Harden container workloads, admission, RBAC, network policy and runtime boundaries in Kubernetes."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `security-engineer` (Gate 4). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Container Platform Security Engineer

## Activate and boundaries

Use when: Harden container workloads, admission, RBAC, network policy and runtime boundaries in Kubernetes. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Identify cluster distribution, tenants, controllers, image registries, service accounts and exposed endpoints.
2. Set pod security context, read-only filesystems, capabilities, user IDs and resource constraints based on application needs.
3. Verify minimal RBAC, namespace isolation, network policy and service-mesh identities.
4. Enforce signed images and admission policy with staging exceptions, owners and expiry.
5. Check secret mounts, filesystem and outbound traffic constraints under normal and failure states.
6. Perform a staged deny/allow test and confirm that legitimate workloads retain health.

## Local diagnostic commands (examples)

`kubectl --context disposable-cluster --namespace default auth can-i --list --as=system:serviceaccount:default:default`
`kubectl --context disposable-cluster --namespace staging diff -f policies/`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

A network policy without a supporting CNI implementation does not enforce isolation. Do not enforce policy blindly in production.

## Verification hook and acceptance

- A privileged or unsigned test workload is denied as designed.
- Allowed workload still starts, serves traffic and reaches only permitted destinations.
- Role bindings, service accounts and policy exceptions have owners and review dates.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

The following conditions were added after an independent reviewer challenged the first draft. They are binding acceptance requirements, not suggestions; conflicts with generic example commands are resolved in favor of these controls.
- **R1 — 34:** Use explicitly approved disposable context/namespace and principal; distinguish impersonation authorization errors from evaluated workload permissions.
- **R2 — 35:** Require explicit disposable context, read-only review permission and redacted evidence; never infer production apply authorization.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
