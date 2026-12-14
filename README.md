<p align="center"><img src="https://raw.githubusercontent.com/DB-Ducbao113/ai-workflow/main/assets/readme/cloud.png" alt="Cloud & Reliability — AI Workflow specialist pack" width="100%" /></p>

<div align="center">

  <p><strong>Deploy with least privilege, measure what matters, and plan for failure.</strong></p>

  <p><a href="https://github.com/DB-Ducbao113/ai-workflow/tree/packs/cloud"><img src="https://img.shields.io/badge/BRANCH-packs%2Fcloud-628fe6?style=flat-square" alt="Branch packs/cloud" /></a> <img src="https://img.shields.io/badge/SKILLS-12-628fe6?style=flat-square" alt="12 specialist skills" /> <img src="https://img.shields.io/badge/DISTRIBUTION-source%20only-31415e?style=flat-square" alt="Source-only specialist pack" /> <a href="https://github.com/DB-Ducbao113/ai-workflow"><img src="https://img.shields.io/badge/CORE-AI%20Workflow-284968?style=flat-square" alt="AI Workflow core" /></a></p>

  <p><a href="#overview">Overview</a> · <a href="#use-cases">Use cases</a> · <a href="#skill-atlas">Skills</a> · <a href="#architecture">Architecture</a> · <a href="#install">Install</a> · <a href="#quality--boundaries">Quality</a></p>

</div>

> [!IMPORTANT]
> **A specialist pack, not a standalone application.** The canonical orchestrator, gates and release authority remain in [AI Workflow main](https://github.com/DB-Ducbao113/ai-workflow). Installing a pack registers source guidance; it does not install its external runtimes or grant account permissions.

## Overview

Provider-specific cloud skills meet service reliability: architecture is only ready when identity, secrets, cost, logs, rollback and production safety have been tested.

| **Capability** | **Contribution** |
| :--- | :--- |
| **BUILD** | AWS, Azure, Google Cloud and Cloudflare workload integration. |
| **OBSERVE** | SLIs/SLOs, telemetry, alerting and incident response readiness. |
| **OPERATE** | Capacity, IAM, recovery paths and evidence-based delivery. |

## Use cases

Start with a concrete task; select the narrowest skill that supplies the evidence.

| **Use case** | **Recommended skill** |
| :--- | :--- |
| **Implement a serverless cloud workload** | [aws-platform-engineering](skills-it/skills/aws-platform-engineering/SKILL.md) |
| **Integrate Workers and Durable Objects** | [cloudflare-edge-engineering](skills-it/skills/cloudflare-edge-engineering/SKILL.md) |
| **Set up an SLO and rollback review** | [site-reliability-engineer](skills-it/skills/site-reliability-engineer/SKILL.md) |

## Skill atlas

**12 source specialists**, with canonical owner/gate. Select only what the task needs.

| **Specialist** | **Focus** | **Primary gate** |
| :--- | :--- | :--- |
| **[google-cloud-engineering](skills-it/skills/google-cloud-engineering/SKILL.md)** | GCP managed workloads, IAM and cloud AI integration | **G5** · Build |
| **[microsoft-azure-engineering](skills-it/skills/microsoft-azure-engineering/SKILL.md)** | Azure applications, Functions and managed AI | **G5** · Build |
| **[aws-platform-engineering](skills-it/skills/aws-platform-engineering/SKILL.md)** | AWS application services and security boundaries | **G5** · Build |
| **[cloudflare-edge-engineering](skills-it/skills/cloudflare-edge-engineering/SKILL.md)** | Workers, Durable Objects, D1/R2 and edge APIs | **G5** · Build |
| **[site-reliability-engineer](skills-it/skills/site-reliability-engineer/SKILL.md)** | SLOs, observability, incidents, capacity and rollback | **G8** · Release |
| **[network-diagnostics-engineer](skills-it/skills/network-diagnostics-engineer/SKILL.md)** | DNS, DHCP, Wi-Fi, VPN and TLS fault isolation | **G6** · Integration |
| **[infrastructure-as-code-engineer](skills-it/skills/infrastructure-as-code-engineer/SKILL.md)** | Terraform/OpenTofu state, drift and plans | **G8** · Release |
| **[kubernetes-platform-engineer](skills-it/skills/kubernetes-platform-engineer/SKILL.md)** | Kubernetes workloads, multi-tenancy and capacity | **G2** · Architecture |
| **[gitops-deployment-engineer](skills-it/skills/gitops-deployment-engineer/SKILL.md)** | Declarative reconciliation, promotion and rollback | **G8** · Release |
| **[distributed-observability-engineer](skills-it/skills/distributed-observability-engineer/SKILL.md)** | Cross-service tracing, SLI metrics and alerting | **G7** · QA |
| **[incident-slo-engineer](skills-it/skills/incident-slo-engineer/SKILL.md)** | SLOs, error budgets, recovery and postmortems | **G8** · Release |
| **[cloud-cost-engineer](skills-it/skills/cloud-cost-engineer/SKILL.md)** | Cloud spend, demand and saving guardrails | **G2** · Architecture |

## Architecture

**System blueprint.** The four-stage pipeline and supporting technical layers are tailored to this pack. The image illustrates architecture, not a running application or a completed task.

<p align="center"><img src="https://raw.githubusercontent.com/DB-Ducbao113/ai-workflow/main/assets/readme/architecture/cloud.png" alt="AI Workflow cloud architecture blueprint showing four linked implementation stages and three supporting system layers" width="100%" /></p>

<details>
<summary><strong>Technical flow / Mermaid source</strong></summary>

The output of each stage must be inspectable before the next gate is marked complete.

```mermaid
flowchart LR
    A["Workload design"]
    B["IAM & config"]
    C["Deployment checks"]
    D["SLO & recovery"]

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
python3 scripts/packs.py install cloud
python3 scripts/validate-skill-registry.py
```

The installer checks the pinned commit, verifies SHA-256 file digests and refuses conflicting files. Read the [source manifest](pack.json) and the chosen skill before using external tools.

## Quality & boundaries

**Keep evidence, not just a completion claim.** Typical handoff artifacts include:

- Infrastructure/change diff and permission inventory.
- Dry-run, environment-specific build and deployment logs.
- SLOs, failure-mode/rollback evidence and cost limits.

> [!CAUTION]
> Skill files are not cloud credentials or installed provider SDKs. Never claim deployment, availability or reduced cost without environment-specific evidence and user-authorized production access.

For every task, report **plan complete (YES/NO)**, **PASS/FAIL/BLOCKED/NOT_RUN by item**, **exact stop reason**, and **user support/next action**. See the [Task Closeout Contract](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md).

## Explore the system

- [AI Workflow — architecture, core roles and all 10 packs](https://github.com/DB-Ducbao113/ai-workflow)
- [Pinned pack catalog](https://github.com/DB-Ducbao113/ai-workflow/blob/main/packs/CATALOG.json)
- [Core workflow and gates](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md)
- [Contributing and external-source policy](https://github.com/DB-Ducbao113/ai-workflow/blob/main/CONTRIBUTING.md)

<p align="center"><sub>AI WORKFLOW · SOURCE-ONLY SPECIALIST PACK · EVIDENCE BEFORE PASS</sub></p>

### Reviewed specialist additions

7 newly authored AI Workflow procedures, adapted from pinned rmyndharis/antigravity-skills topics. These are peer-reviewed source instructions published with this pack. Real cloud, database and device provider end-to-end operations remain separately BLOCKED until exercised. Licensing notices and per-skill source locks are kept in the reference directories.
