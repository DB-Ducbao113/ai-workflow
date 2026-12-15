<p align="center"><img src="https://raw.githubusercontent.com/DB-Ducbao113/ai-workflow/main/assets/readme/dev.png" alt="Developer Tools — AI Workflow specialist pack" width="100%" /></p>

<div align="center">

  <p><strong>Understand the codebase before editing; communicate architecture with evidence.</strong></p>

  <p><a href="https://github.com/DB-Ducbao113/ai-workflow/tree/packs/dev"><img src="https://img.shields.io/badge/BRANCH-packs%2Fdev-7282d6?style=flat-square" alt="Branch packs/dev" /></a> <img src="https://img.shields.io/badge/SKILLS-11-7282d6?style=flat-square" alt="11 specialist skills" /> <img src="https://img.shields.io/badge/DISTRIBUTION-source%20only-31415e?style=flat-square" alt="Source-only specialist pack" /> <a href="https://github.com/DB-Ducbao113/ai-workflow"><img src="https://img.shields.io/badge/CORE-AI%20Workflow-284968?style=flat-square" alt="AI Workflow core" /></a></p>

  <p><a href="#overview">Overview</a> · <a href="#use-cases">Use cases</a> · <a href="#skill-atlas">Skills</a> · <a href="#architecture">Architecture</a> · <a href="#install">Install</a> · <a href="#quality--boundaries">Quality</a></p>

</div>

> [!IMPORTANT]
> **A specialist pack, not a standalone application.** The canonical orchestrator, gates and release authority remain in [AI Workflow main](https://github.com/DB-Ducbao113/ai-workflow). Installing a pack registers source guidance; it does not install its external runtimes or grant account permissions.

## Overview

A compact toolbox for finding code relationships, visualizing architecture and making minimal, testable changes while keeping external API integration within scope.

| **Capability** | **Contribution** |
| :--- | :--- |
| **DISCOVER** | Graphify for code relationships and change-impact navigation. |
| **EXPLAIN** | Archify for architecture, sequence and data-flow diagrams. |
| **CHANGE** | Karpathy-inspired surgical coding and authorized API integration. |

## Use cases

Start with a concrete task; select the narrowest skill that supplies the evidence.

| **Use case** | **Recommended skill** |
| :--- | :--- |
| **Map code ownership, calls and dependency paths** | [graphify-codebase](skills-it/skills/graphify-codebase/SKILL.md) |
| **Generate and validate an architecture diagram** | [archify](skills-it/skills/archify/SKILL.md) |
| **Keep a refactor scoped and independently tested** | [karpathy-guidelines](skills-it/skills/karpathy-guidelines/SKILL.md) |

## Skill atlas

**11 source specialists**, with canonical owner/gate. Select only what the task needs.

| **Specialist** | **Focus** | **Primary gate** |
| :--- | :--- | :--- |
| **[graphify-codebase](skills-it/skills/graphify-codebase/SKILL.md)** | Code knowledge graph and change-impact queries | **G2** · Architecture |
| **[humanizer](skills-it/skills/humanizer/SKILL.md)** | Source-faithful writing and reporting clarity | **G0** · Intake |
| **[meta-developer-platform](skills-it/skills/meta-developer-platform/SKILL.md)** | Meta/WhatsApp/Instagram API integration | **G6** · Integration |
| **[archify](skills-it/skills/archify/SKILL.md)** | Architecture, sequence and interactive diagram outputs | **G2** · Architecture |
| **[karpathy-guidelines](skills-it/skills/karpathy-guidelines/SKILL.md)** | Minimal, evidence-led coding discipline | **G5** · Build |
| **[repository-topology-engineer](skills-it/skills/repository-topology-engineer/SKILL.md)** | Dependency graphs, ownership and module boundaries | **G2** · Architecture |
| **[clean-refactoring-engineer](skills-it/skills/clean-refactoring-engineer/SKILL.md)** | Clean code refactoring with behavior preservation | **G5** · Build |
| **[automated-test-strategist](skills-it/skills/automated-test-strategist/SKILL.md)** | Unit, integration, contract and E2E evidence | **G7** · QA |
| **[ci-pipeline-engineer](skills-it/skills/ci-pipeline-engineer/SKILL.md)** | GitHub/GitLab CI and controlled delivery gates | **G8** · Release |
| **[safe-shell-engineer](skills-it/skills/safe-shell-engineer/SKILL.md)** | Portable scripts, ShellCheck and failure-safe execution | **G5** · Build |
| **[developer-experience-engineer](skills-it/skills/developer-experience-engineer/SKILL.md)** | Reproducible tooling and developer onboarding | **G5** · Build |

## Architecture

**System blueprint.** The four-stage pipeline and supporting technical layers are tailored to this pack. The image illustrates architecture, not a running application or a completed task.

<p align="center"><img src="https://raw.githubusercontent.com/DB-Ducbao113/ai-workflow/main/assets/readme/architecture/dev.png" alt="AI Workflow dev architecture blueprint showing four linked implementation stages and three supporting system layers" width="100%" /></p>

<details>
<summary><strong>Technical flow / Mermaid source</strong></summary>

The output of each stage must be inspectable before the next gate is marked complete.

```mermaid
flowchart LR
    A["Map the system"]
    B["Review the change"]
    C["Implement narrowly"]
    D["Verify & explain"]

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
python3 scripts/packs.py install dev
python3 scripts/validate-skill-registry.py
```

The installer checks the pinned commit, verifies SHA-256 file digests and refuses conflicting files. Read the [source manifest](pack.json) and the chosen skill before using external tools.

## Quality & boundaries

**Keep evidence, not just a completion claim.** Typical handoff artifacts include:

- Rooted code symbols or diagrams with an explicit source revision.
- Small, auditable diff tied to the requested behavior.
- Measured test results and unhidden assumptions/limitations.

> [!CAUTION]
> Graphify/Archify runtime setup is separate from installing these source skills. The Karpathy-inspired guidance is methodology—not a software generator. Meta API actions require legitimate credentials and scoped permission.

For every task, report **plan complete (YES/NO)**, **PASS/FAIL/BLOCKED/NOT_RUN by item**, **exact stop reason**, and **user support/next action**. See the [Task Closeout Contract](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md).

## Explore the system

- [AI Workflow — architecture, core roles and all 10 packs](https://github.com/DB-Ducbao113/ai-workflow)
- [Pinned pack catalog](https://github.com/DB-Ducbao113/ai-workflow/blob/main/packs/CATALOG.json)
- [Core workflow and gates](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md)
- [Contributing and external-source policy](https://github.com/DB-Ducbao113/ai-workflow/blob/main/CONTRIBUTING.md)

<p align="center"><sub>AI WORKFLOW · SOURCE-ONLY SPECIALIST PACK · EVIDENCE BEFORE PASS</sub></p>

### Reviewed specialist additions

6 newly authored AI Workflow procedures, adapted from pinned rmyndharis/antigravity-skills topics. These are peer-reviewed source instructions published with this pack. Real cloud, database and device provider end-to-end operations remain separately BLOCKED until exercised. Licensing notices and per-skill source locks are kept in the reference directories.
