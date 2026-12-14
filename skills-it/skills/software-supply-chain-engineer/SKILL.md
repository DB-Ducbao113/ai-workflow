---
name: software-supply-chain-engineer
description: "Audit dependencies, build provenance, SBOMs and CI security gates without unreviewed supply-chain changes."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `security-engineer` (Gate 4). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Software Supply Chain Engineer

## Activate and boundaries

Use when: Audit dependencies, build provenance, SBOMs and CI security gates without unreviewed supply-chain changes. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Inventory direct/transitive dependencies, registries, lockfiles, build images, actions and artifact signing paths.
2. Confirm package provenance, checksums, licenses, advisory applicability and supported version lines.
3. Configure SAST/dependency scans with deduplicated findings and paths to source-level context.
4. Build SBOM and attestation artifacts tied to commit, builder identity and reproducible build inputs.
5. Prioritize reachable vulnerabilities and least-disruptive upgrades with compatibility and regression testing.
6. Block untrusted build steps and secret exposure; retain explicit policy exceptions with expiry and owner.

## Local diagnostic commands (examples)

`npm audit --json`
`pip-audit -r requirements.txt`
`cosign verify --key trusted.pub registry.example.invalid/app@sha256:REPLACE_WITH_REVIEWED_DIGEST`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

Never execute a downloaded install script blindly. Scanner PASS does not prove the artifact is trustworthy.

## Verification hook and acceptance

- SBOM, source commit and build provenance are cross-linked with tamper-resistant digests.
- Unresolved critical reachable findings remain FAIL/BLOCKED unless an authorized risk owner documents a time-bounded exception; never convert an exception into technical PASS.
- License notices and checksums survive dependency replacement.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

The following conditions were added after an independent reviewer challenged the first draft. They are binding acceptance requirements, not suggestions; conflicts with generic example commands are resolved in favor of these controls.
- **R1 — 36:** Specify verification against approved artifact digest, expected signer identity/issuer and attestation policy; retain actual outcome.
- **R2 — 47:** Mark unresolved critical findings BLOCKED/FAIL, preserve exception authority separately; require scan freshness and actual provenance verification.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
