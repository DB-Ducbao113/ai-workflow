<p align="center"><img src="https://raw.githubusercontent.com/DB-Ducbao113/ai-workflow/main/assets/readme/backend-data.png" alt="Backend & Data — AI Workflow specialist pack" width="100%" /></p>

<div align="center">

  <p><strong>Design dependable service boundaries and test the data lifecycle end to end.</strong></p>

  <p><a href="https://github.com/DB-Ducbao113/ai-workflow/tree/packs/backend-data"><img src="https://img.shields.io/badge/BRANCH-packs%2Fbackend--data-22b8a5?style=flat-square" alt="Branch packs/backend-data" /></a> <img src="https://img.shields.io/badge/SKILLS-09-22b8a5?style=flat-square" alt="9 specialist skills" /> <img src="https://img.shields.io/badge/DISTRIBUTION-source%20only-31415e?style=flat-square" alt="Source-only specialist pack" /> <a href="https://github.com/DB-Ducbao113/ai-workflow"><img src="https://img.shields.io/badge/CORE-AI%20Workflow-284968?style=flat-square" alt="AI Workflow core" /></a></p>

  <p><a href="#overview">Overview</a> · <a href="#use-cases">Use cases</a> · <a href="#skill-atlas">Skills</a> · <a href="#architecture">Architecture</a> · <a href="#install">Install</a> · <a href="#quality--boundaries">Quality</a></p>

</div>

> [!IMPORTANT]
> **A specialist pack, not a standalone application.** The canonical orchestrator, gates and release authority remain in [AI Workflow main](https://github.com/DB-Ducbao113/ai-workflow). Installing a pack registers source guidance; it does not install its external runtimes or grant account permissions.

## Overview

The focus is not just endpoints: transaction safety, migration plans, authentication, retries, integrations and observability must survive realistic failure modes.

| **Capability** | **Contribution** |
| :--- | :--- |
| **ARCHITECT** | Service contracts, schemas, permissions, transactions and queues. |
| **ENGINEER** | APIs, workers, jobs, persistence and database performance. |
| **INTEGRATE** | Payment/webhook workflows with idempotency and recovery. |

## Use cases

Start with a concrete task; select the narrowest skill that supplies the evidence.

| **Use case** | **Recommended skill** |
| :--- | :--- |
| **Design APIs and consistency boundaries** | [backend-system-design](skills-it/skills/backend-system-design/SKILL.md) |
| **Implement a safe schema migration** | [database-engineer](skills-it/skills/database-engineer/SKILL.md) |
| **Verify Stripe webhooks and billing flow** | [stripe-payments-integration](skills-it/skills/stripe-payments-integration/SKILL.md) |

## Skill atlas

**9 source specialists**, with canonical owner/gate. Select only what the task needs.

| **Specialist** | **Focus** | **Primary gate** |
| :--- | :--- | :--- |
| **[backend-developer](skills-it/skills/backend-developer/SKILL.md)** | APIs, auth, jobs, queues and persistence | **G5** · Build |
| **[backend-system-design](skills-it/skills/backend-system-design/SKILL.md)** | Service boundaries, traffic, transactions and contracts | **G2** · Architecture |
| **[database-engineer](skills-it/skills/database-engineer/SKILL.md)** | Schema, migrations, query plans and recovery | **G5** · Build |
| **[stripe-payments-integration](skills-it/skills/stripe-payments-integration/SKILL.md)** | Billing, payments, webhook and refund integration | **G6** · Integration |
| **[api-contract-engineer](skills-it/skills/api-contract-engineer/SKILL.md)** | Versioned OpenAPI contracts and compatibility | **G2** · Architecture |
| **[postgresql-performance-engineer](skills-it/skills/postgresql-performance-engineer/SKILL.md)** | Query plans, indexes, locks and regressions | **G5** · Build |
| **[schema-migration-engineer](skills-it/skills/schema-migration-engineer/SKILL.md)** | Expand-contract data migrations and rollbacks | **G5** · Build |
| **[event-driven-systems-engineer](skills-it/skills/event-driven-systems-engineer/SKILL.md)** | Outbox, CQRS, saga and replay-safe consumers | **G2** · Architecture |
| **[data-pipeline-quality-engineer](skills-it/skills/data-pipeline-quality-engineer/SKILL.md)** | Data freshness, lineage and quality verification | **G7** · QA |

## Architecture

**System blueprint.** The four-stage pipeline and supporting technical layers are tailored to this pack. The image illustrates architecture, not a running application or a completed task.

<p align="center"><img src="https://raw.githubusercontent.com/DB-Ducbao113/ai-workflow/main/assets/readme/architecture/backend-data.png" alt="AI Workflow backend-data architecture blueprint showing four linked implementation stages and three supporting system layers" width="100%" /></p>

<details>
<summary><strong>Technical flow / Mermaid source</strong></summary>

The output of each stage must be inspectable before the next gate is marked complete.

```mermaid
flowchart LR
    A["Contract & threat review"]
    B["Code & migrations"]
    C["Integration tests"]
    D["Recovery evidence"]

    A --> B
    B --> C
    C --> D
```

</details>

## Install

Run these commands **from a clone of the `main` branch**, not from this source-only branch:

```bash
git clone https://github.com/DB-Ducbao113/ai-workflow.git
cd ai-workflow
python3 scripts/packs.py list
python3 scripts/packs.py install backend-data
python3 scripts/validate-skill-registry.py
```

The installer checks the pinned commit, verifies SHA-256 file digests and refuses conflicting files. Read the [source manifest](pack.json) and the chosen skill before using external tools.

## Quality & boundaries

**Keep evidence, not just a completion claim.** Typical handoff artifacts include:

- Versioned API contracts and schema/permission decisions.
- Migration forward/rollback plan with repeatable test fixtures.
- Integration logs and failure/retry or idempotency test evidence.

> [!CAUTION]
> Stripe keys, webhooks and payment actions require scoped authorization. A green unit test does not prove production billing or data migration safety.

For every task, report **plan complete (YES/NO)**, **PASS/FAIL/BLOCKED/NOT_RUN by item**, **exact stop reason**, and **user support/next action**. See the [Task Closeout Contract](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md).

## Explore the system

- [AI Workflow — architecture, core roles and all 10 packs](https://github.com/DB-Ducbao113/ai-workflow)
- [Pinned pack catalog](https://github.com/DB-Ducbao113/ai-workflow/blob/main/packs/CATALOG.json)
- [Core workflow and gates](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md)
- [Contributing and external-source policy](https://github.com/DB-Ducbao113/ai-workflow/blob/main/CONTRIBUTING.md)

<p align="center"><sub>AI WORKFLOW · SOURCE-ONLY SPECIALIST PACK · EVIDENCE BEFORE PASS</sub></p>

### Reviewed specialist additions

5 newly authored AI Workflow procedures, adapted from pinned rmyndharis/antigravity-skills topics. These are peer-reviewed source instructions published with this pack. Real cloud, database and device provider end-to-end operations remain separately BLOCKED until exercised. Licensing notices and per-skill source locks are kept in the reference directories.
