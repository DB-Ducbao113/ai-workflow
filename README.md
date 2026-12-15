<p align="center"><img src="https://raw.githubusercontent.com/DB-Ducbao113/ai-workflow/main/assets/readme/ai-research.png" alt="AI & Research — AI Workflow specialist pack" width="100%" /></p>

<div align="center">

  <p><strong>Turn papers, datasets and model APIs into traceable, testable engineering decisions.</strong></p>

  <p><a href="https://github.com/DB-Ducbao113/ai-workflow/tree/packs/ai-research"><img src="https://img.shields.io/badge/BRANCH-packs%2Fai--research-34b583?style=flat-square" alt="Branch packs/ai-research" /></a> <img src="https://img.shields.io/badge/SKILLS-13-34b583?style=flat-square" alt="13 specialist skills" /> <img src="https://img.shields.io/badge/DISTRIBUTION-source%20only-31415e?style=flat-square" alt="Source-only specialist pack" /> <a href="https://github.com/DB-Ducbao113/ai-workflow"><img src="https://img.shields.io/badge/CORE-AI%20Workflow-284968?style=flat-square" alt="AI Workflow core" /></a></p>

  <p><a href="#overview">Overview</a> · <a href="#use-cases">Use cases</a> · <a href="#skill-atlas">Skills</a> · <a href="#architecture">Architecture</a> · <a href="#install">Install</a> · <a href="#quality--boundaries">Quality</a></p>

</div>

> [!IMPORTANT]
> **A specialist pack, not a standalone application.** The canonical orchestrator, gates and release authority remain in [AI Workflow main](https://github.com/DB-Ducbao113/ai-workflow). Installing a pack registers source guidance; it does not install its external runtimes or grant account permissions.

## Overview

Research becomes useful when hypotheses, equations, experiments, assumptions and implementation are linked to verifiable sources and repeatable checks.

| **Capability** | **Contribution** |
| :--- | :--- |
| **RESEARCH** | Retrieve and compare primary literature, methods and reference values. |
| **IMPLEMENT** | Translate reviewed scientific methods and model interfaces into code. |
| **EVALUATE** | Use golden cases, numerical invariants, agent evals and reproducible evidence. |

## Use cases

Start with a concrete task; select the narrowest skill that supplies the evidence.

| **Use case** | **Recommended skill** |
| :--- | :--- |
| **Validate a research equation before production** | [scientific-method-reviewer](skills-it/skills/scientific-method-reviewer/SKILL.md) |
| **Build agent behavior with resumable state** | [agent-runtime-architecture](skills-it/skills/agent-runtime-architecture/SKILL.md) |
| **Test an LLM workflow with regression cases** | [ai-agent-evaluation](skills-it/skills/ai-agent-evaluation/SKILL.md) |

## Skill atlas

**14 source specialists**, with canonical owner/gate. Select only what the task needs.

| **Specialist** | **Focus** | **Primary gate** |
| :--- | :--- | :--- |
| **[scientific-algorithm-engineer](skills-it/skills/scientific-algorithm-engineer/SKILL.md)** | Source-backed equations translated into code | **G5** · Build |
| **[scientific-literature-researcher](skills-it/skills/scientific-literature-researcher/SKILL.md)** | Primary papers, datasets and implementation references | **G1** · Requirements |
| **[scientific-method-reviewer](skills-it/skills/scientific-method-reviewer/SKILL.md)** | Assumption, unit and model-method review | **G2** · Architecture |
| **[scientific-model-validator](skills-it/skills/scientific-model-validator/SKILL.md)** | Numerical invariants and independent reference checks | **G7** · QA |
| **[academic-publication-standard](skills-it/skills/academic-publication-standard/SKILL.md)** | Research writing, evidence and publication QA | **G7** · QA |
| **[agent-runtime-architecture](skills-it/skills/agent-runtime-architecture/SKILL.md)** | Resumable, observable and permission-bounded agent systems | **G2** · Architecture |
| **[ai-agent-evaluation](skills-it/skills/ai-agent-evaluation/SKILL.md)** | Golden cases, LLM/agent regression and quality metrics | **G7** · QA |
| **[gemini-model-development](skills-it/skills/gemini-model-development/SKILL.md)** | Gemini APIs, multimodal calls and SDK integration | **G5** · Build |
| **[claude-model-development](skills-it/skills/claude-model-development/SKILL.md)** | Claude API, agent SDK and tool-use integration | **G5** · Build |
| **[openai-platform-development](skills-it/skills/openai-platform-development/SKILL.md)** | OpenAI API, tools, agents and realtime workflows | **G5** · Build |
| **[retrieval-rag-engineer](skills-it/skills/retrieval-rag-engineer/SKILL.md)** | Retrieval, hybrid search and grounded citation checks | **G2** · Architecture |
| **[llm-evaluation-engineer](skills-it/skills/llm-evaluation-engineer/SKILL.md)** | Frozen datasets, grader calibration and LLM regression | **G7** · QA |
| **[ai-context-engineer](skills-it/skills/ai-context-engineer/SKILL.md)** | Agent checkpoints, retrieval context and safe resumption | **G0** · Intake |
| **[voltagent-subagent-profiles](skills-it/skills/voltagent-subagent-profiles/SKILL.md)** | Verified, scoped Claude Code subagent profiles | **G2** · Architecture |

## Architecture

**System blueprint.** The four-stage pipeline and supporting technical layers are tailored to this pack. The image illustrates architecture, not a running application or a completed task.

<p align="center"><img src="https://raw.githubusercontent.com/DB-Ducbao113/ai-workflow/main/assets/readme/architecture/ai-research.png" alt="AI Workflow ai-research architecture blueprint showing four linked implementation stages and three supporting system layers" width="100%" /></p>

<details>
<summary><strong>Technical flow / Mermaid source</strong></summary>

The output of each stage must be inspectable before the next gate is marked complete.

```mermaid
flowchart LR
    A["Source discovery"]
    B["Method review"]
    C["Implementation"]
    D["Independent validation"]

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
python3 scripts/packs.py install ai-research
python3 scripts/validate-skill-registry.py
```

The installer checks the pinned commit, verifies SHA-256 file digests and refuses conflicting files. Read the [source manifest](pack.json) and the chosen skill before using external tools.

## Quality & boundaries

**Keep evidence, not just a completion claim.** Typical handoff artifacts include:

- Citation inventory, selected variant, assumptions and unit conventions.
- Datasets, experimental method, test fixtures and numerical error.
- Limitations, reproducible evaluation and a documented result matrix.

> [!CAUTION]
> Model API access, paid capacity, datasets and external services are separate. Never label a paper-derived algorithm correct because its code compiles or the model answered confidently.

For every task, report **plan complete (YES/NO)**, **PASS/FAIL/BLOCKED/NOT_RUN by item**, **exact stop reason**, and **user support/next action**. See the [Task Closeout Contract](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md).

## Explore the system

- [AI Workflow — architecture, core roles and all 11 packs](https://github.com/DB-Ducbao113/ai-workflow)
- [Pinned pack catalog](https://github.com/DB-Ducbao113/ai-workflow/blob/main/packs/CATALOG.json)
- [Core workflow and gates](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md)
- [Contributing and external-source policy](https://github.com/DB-Ducbao113/ai-workflow/blob/main/CONTRIBUTING.md)

<p align="center"><sub>AI WORKFLOW · SOURCE-ONLY SPECIALIST PACK · EVIDENCE BEFORE PASS</sub></p>

### Reviewed specialist additions

3 newly authored AI Workflow procedures, adapted from pinned rmyndharis/antigravity-skills topics. These are peer-reviewed source instructions published with this pack. Real cloud, database and device provider end-to-end operations remain separately BLOCKED until exercised. Licensing notices and per-skill source locks are kept in the reference directories.

## VoltAgent subagent adapter

The `voltagent-subagent-profiles` specialist installs eight independently verified Claude Code profiles on demand. The skill keeps the existing canonical Orchestrator and role gate owners.
