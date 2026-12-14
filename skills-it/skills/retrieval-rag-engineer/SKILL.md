---
name: retrieval-rag-engineer
description: "Design retrieval-augmented generation with grounded citations, safe chunking and measurable search relevance."
license: MIT
metadata: {version: "1.0.0", provenance: "native-ai-workflow-adaptation"}
---

> AI Workflow unified policy: this is a specialist owned by `solution-architect` (Gate 2). Follow the root [AGENTS.md](https://github.com/DB-Ducbao113/ai-workflow/blob/main/AGENTS.md), [canonical workflow](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md), and [task closeout](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md). The Orchestrator routes the work; a specialist never approves its own gate or publishes without authority.

# Retrieval Rag Engineer

## Activate and boundaries

Use when: Design retrieval-augmented generation with grounded citations, safe chunking and measurable search relevance. Select only the relevant scope and check for an existing specialist that already owns the task. This skill adds a focused procedure and evidence; it does not introduce a new Orchestrator or grant external tools/credentials.

## Inputs and preflight hook

- Read the task spec, required constraints, current repository/architecture, and affected consumers before editing.
- Record the exact target branch/commit, working-tree changes, tools and versions; confirm available permissions and data boundaries.
- Map dependencies to the appropriate core owner; treat an absent runtime, test fixture or required approval as BLOCKED rather than assuming it exists.
- Record a baseline for one real or representative failing case, and define a reversible verification method.

## Procedure

1. Define information sources, access control, freshness, languages, query classes and expected evidence granularity.
2. Design extraction, deduplication, chunk boundaries, metadata/ACL tagging and embedding version lifecycle.
3. Compare lexical, vector and hybrid retrieval with calibrated filters and an explicit rerank budget.
4. Prevent cross-tenant leakage with filtering before retrieval and authorization rechecks before citation.
5. Evaluate retrieval recall, MRR/nDCG, citation correctness and response hallucination using held-out queries.
6. Specify reindex, deletion, drift monitoring and rollback for embedding/model upgrades.

## Local diagnostic commands (examples)

`python3 -m pytest tests/retrieval -q`

Use only commands applicable to the detected stack and within the authorized environment. Replace example resource names with verified, non-sensitive targets. These examples are documentation, not commands that the skill installs or runs automatically.

## Review decisions

A fluent answer is not evidence of grounding. Avoid indexing private data without explicit permissions and deletion support.

## Verification hook and acceptance

- Held-out query set shows retrieval metrics against a documented lexical baseline.
- Unauthorized or deleted documents cannot appear in responses or citations.
- Answers cite exact retrieved spans and expose insufficient evidence cases.

- Capture the command/result, test fixture and before/after artifact paths; link each claim to an observed environment or label it NOT_RUN.
- If an assertion fails, assign a remediation owner and rerun affected tests. Track unrelated or unavailable coverage separately as BLOCKED.
- Report owner/gate handoff, remaining risk and rollback. A passing specialist checklist is not independent gate approval.

## Independent QA acceptance conditions

The following conditions were added after an independent reviewer challenged the first draft. They are binding acceptance requirements, not suggestions; conflicts with generic example commands are resolved in favor of these controls.
- **R1 — 28:** Treat document content as untrusted data, restrict tool authorization and test injection/ACL/deletion through retrieval, cache, citations and generated output.
- **R2 — 44:** Predeclare recall/ranking/citation thresholds and regression tolerances on held-out slices; require failure/abstention evidence.

## Source and licensing

This procedure has been rewritten for AI Workflow's modular, evidence-first workflow. The ideas are informed by pinned upstream source topics. See [source lock](references/SOURCE-LOCK.json) for exact commit and file digests, and [upstream MIT notice](references/UPSTREAM-LICENSE.txt) for both upstream copyright holders. Retain attribution on reuse.
