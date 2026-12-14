---
name: infrastructure-as-code-engineer
description: "Design and validate Terraform/OpenTofu modules, remote state, drift control and safe infrastructure plans."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `release-devops` (Gate 8). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Infrastructure As Code Engineer

## Activate and boundaries

Use when: Design and validate Terraform/OpenTofu modules, remote state, drift control and safe infrastructure plans. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Identify cloud provider, workspace, state backend, identities, existing modules and environment ownership; record drift baseline.
2. Define module inputs/outputs, stable resource addresses, state isolation, version constraints and secret references.
3. Run formatting, static validation and provider/plugin checks without exposing credentials; review proposed resource deletion and replacement.
4. Generate a scoped plan with state lock and documented cost/security side effects; distinguish config drift from external changes.
5. Define rollout ordering, migration/import steps, rollback/restore and approval for state moves or destructive actions.
6. After an authorized apply, verify resource IDs, health, drift and least privilege against the plan.

## Local diagnostic commands (examples)

`terraform fmt -check -recursive`
`terraform validate`
`terraform plan -out=/path/to/restricted-private-tmp/plan.tfplan`
`git diff -- .terraform.lock.hcl`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

Do not perform apply, destroy, import or state surgery under a read-only review. Never commit plan files or secrets.

## Verification hook and acceptance

- Formatting and validate succeed using pinned providers and modules.
- Plan shows zero unexplained destructive changes; create it only in an approved workspace with umask 077 and restricted temporary storage, redact summaries, then securely remove local plan data according to retention policy.
- State backup/locking, apply approval and post-change verification are separately evidenced.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

These conditions respond to independent content-review findings. They are binding for acceptance; generic examples cannot override the specified environment or evidence constraints.
- **R1 — original line 36:** Use an explicit approved workspace/backend, restricted temporary artifact permissions, redacted plan summary and controlled deletion.
- **R2 — original line 37:** Separate authorized lockfile mutation from read-only review; verify existing pinned lockfile and review intentional changes.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
