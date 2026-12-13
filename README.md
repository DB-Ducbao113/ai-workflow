<p align="center"><img src="https://raw.githubusercontent.com/DB-Ducbao113/ai-workflow/main/assets/readme/hackathon.png" alt="Hackathon Delivery — AI Workflow specialist pack" width="100%" /></p>

<div align="center">

  <p><strong>A focused 24-hour sprint from challenge rules to a demo-ready MVP.</strong></p>

  <p><a href="https://github.com/DB-Ducbao113/ai-workflow/tree/packs/hackathon"><img src="https://img.shields.io/badge/BRANCH-packs%2Fhackathon-dc9b3b?style=flat-square" alt="Branch packs/hackathon" /></a> <img src="https://img.shields.io/badge/SKILLS-01-dc9b3b?style=flat-square" alt="1 specialist skill" /> <img src="https://img.shields.io/badge/DISTRIBUTION-source%20only-31415e?style=flat-square" alt="Source-only specialist pack" /> <a href="https://github.com/DB-Ducbao113/ai-workflow"><img src="https://img.shields.io/badge/CORE-AI%20Workflow-284968?style=flat-square" alt="AI Workflow core" /></a></p>

  <p><a href="#overview">Overview</a> · <a href="#use-cases">Use cases</a> · <a href="#skill-atlas">Skills</a> · <a href="#architecture">Architecture</a> · <a href="#install">Install</a> · <a href="#quality--boundaries">Quality</a></p>

</div>

> [!IMPORTANT]
> **A specialist pack, not a standalone application.** The canonical orchestrator, gates and release authority remain in [AI Workflow main](https://github.com/DB-Ducbao113/ai-workflow). Installing a pack registers source guidance; it does not install its external runtimes or grant account permissions.

## Overview

Treat tight deadlines as a constrained engineering process: pick the right problem, eliminate scope creep, ship a narrow working path, test the demo and preserve a fallback.

| **Capability** | **Contribution** |
| :--- | :--- |
| **PRIORITIZE** | Translate challenge criteria into a realistic MVP and timebox. |
| **BUILD** | Assign ownership and finish one demonstrable end-to-end path. |
| **PRESENT** | Test the demo, submission artifacts and fallback narrative. |

## Use cases

Start with a concrete task; select the narrowest skill that supplies the evidence.

| **Use case** | **Recommended skill** |
| :--- | :--- |
| **Plan a bounded 24-hour MVP sprint** | [hackathon-delivery](skills-it/skills/hackathon-delivery/SKILL.md) |
| **Create a resilient demo and submission checklist** | [hackathon-delivery](skills-it/skills/hackathon-delivery/SKILL.md) |
| **Record risks, checkpoints and next decisions** | [hackathon-delivery](skills-it/skills/hackathon-delivery/SKILL.md) |

## Skill atlas

**1 source specialist**, with canonical owner/gate. Select only what the task needs.

| **Specialist** | **Focus** | **Primary gate** |
| :--- | :--- | :--- |
| **[hackathon-delivery](skills-it/skills/hackathon-delivery/SKILL.md)** | 24-hour MVP scope, checkpoints, demo and submission | **G0** · Intake |

## Architecture

**System blueprint.** The four-stage pipeline and supporting technical layers are tailored to this pack. The image illustrates architecture, not a running application or a completed task.

<p align="center"><img src="https://raw.githubusercontent.com/DB-Ducbao113/ai-workflow/main/assets/readme/architecture/hackathon.png" alt="AI Workflow hackathon architecture blueprint showing four linked implementation stages and three supporting system layers" width="100%" /></p>

<details>
<summary><strong>Technical flow / Mermaid source</strong></summary>

The output of each stage must be inspectable before the next gate is marked complete.

```mermaid
flowchart LR
    A["Challenge & scope"]
    B["Prototype"]
    C["Demo & QA"]
    D["Submit & reflect"]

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
python3 scripts/packs.py install hackathon
python3 scripts/validate-skill-registry.py
```

The installer checks the pinned commit, verifies SHA-256 file digests and refuses conflicting files. Read the [source manifest](pack.json) and the chosen skill before using external tools.

## Quality & boundaries

**Keep evidence, not just a completion claim.** Typical handoff artifacts include:

- Selected judging requirements and ranked MVP scope.
- Working demo artifact and backup plan.
- Submission checklist, tested path and ownership notes.

> [!CAUTION]
> The skill supplies a planning playbook; it cannot guarantee judging results, automatic submission or continuous background execution. Publishing requires authorization.

For every task, report **plan complete (YES/NO)**, **PASS/FAIL/BLOCKED/NOT_RUN by item**, **exact stop reason**, and **user support/next action**. See the [Task Closeout Contract](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md).

## Explore the system

- [AI Workflow — architecture, core roles and all 10 packs](https://github.com/DB-Ducbao113/ai-workflow)
- [Pinned pack catalog](https://github.com/DB-Ducbao113/ai-workflow/blob/main/packs/CATALOG.json)
- [Core workflow and gates](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md)
- [Contributing and external-source policy](https://github.com/DB-Ducbao113/ai-workflow/blob/main/CONTRIBUTING.md)

<p align="center"><sub>AI WORKFLOW · SOURCE-ONLY SPECIALIST PACK · EVIDENCE BEFORE PASS</sub></p>
