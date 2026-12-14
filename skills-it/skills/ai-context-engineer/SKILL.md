---
name: ai-context-engineer
description: "Persist trustworthy agent task context, checkpoints and evidence across interruptions and multi-agent handoffs."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `orchestrator-intake` (Gate 0). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Ai Context Engineer

## Activate and boundaries

Use when: Persist trustworthy agent task context, checkpoints and evidence across interruptions and multi-agent handoffs. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Separate authoritative code/repo evidence from chat summaries, preferences and unverified worker claims.
2. Record task identity, branch and commit, constraints, state, successful checks, pending work and source timestamps.
3. Store concise retrieval indexes to relevant files and graph edges instead of re-reading entire source folders.
4. Validate checkpoint hashes and current branch status before resuming after a broken session.
5. Require worker report IDs and independent acceptance evidence; resume or replace failed agents without double-applying changes.
6. Expire outdated assumptions, minimize sensitive context and report blockers explicitly.

## Local diagnostic commands (examples)

`git status --short`
`git rev-parse HEAD`
`rg --files src/`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

A summary is not a verified fact. Never silently replay previously successful commands or assume a worker completed unseen work.

## Verification hook and acceptance

- A fresh session can recover the exact next step without repeating successful mutations.
- Stored checkpoints distinguish PASS, FAIL, BLOCKED and NOT_RUN with concrete evidence.
- Stale branch, file or worker state is detected before any destructive continuation.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

The following conditions were added after an independent reviewer challenged the first draft. They are binding acceptance requirements, not suggestions; conflicts with generic example commands are resolved in favor of these controls.
- **R1 — 28:** Treat recovered context as untrusted; validate provenance, task identity, permissions and live source before acting.
- **R2 — 46:** Require controlled interruption/resume with persisted checkpoint, exact next step and proof of no repeated mutation.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
