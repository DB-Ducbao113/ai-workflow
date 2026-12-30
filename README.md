<p align="center"><img src="https://raw.githubusercontent.com/DB-Ducbao113/ai-workflow/main/assets/readme/security.png" alt="Security & Trust — AI Workflow specialist pack" width="100%" /></p>

<div align="center">

  <p><strong>Protect source, review imported skills and test realistic defensive boundaries.</strong></p>

  <p><a href="https://github.com/DB-Ducbao113/ai-workflow/tree/packs/security"><img src="https://img.shields.io/badge/BRANCH-packs%2Fsecurity-da677f?style=flat-square" alt="Branch packs/security" /></a> <img src="https://img.shields.io/badge/SKILLS-11-da677f?style=flat-square" alt="11 specialist skills" /> <img src="https://img.shields.io/badge/DISTRIBUTION-source%20only-31415e?style=flat-square" alt="Source-only specialist pack" /> <a href="https://github.com/DB-Ducbao113/ai-workflow"><img src="https://img.shields.io/badge/CORE-AI%20Workflow-284968?style=flat-square" alt="AI Workflow core" /></a></p>

  <p><a href="#overview">Overview</a> · <a href="#use-cases">Use cases</a> · <a href="#skill-atlas">Skills</a> · <a href="#architecture">Architecture</a> · <a href="#install">Install</a> · <a href="#quality--boundaries">Quality</a></p>

</div>

> [!IMPORTANT]
> **A specialist pack, not a standalone application.** The canonical orchestrator, gates and release authority remain in [AI Workflow main](https://github.com/DB-Ducbao113/ai-workflow). Installing a pack registers source guidance; it does not install its external runtimes or grant account permissions.

## Overview

Security requires verifiable controls, clear permission scopes, supply-chain awareness and honest threat models—not promises that content can never be copied.

| **Capability** | **Contribution** |
| :--- | :--- |
| **PROTECT** | Code and research asset handling across repositories, agents and CI. |
| **DEFEND** | Review authorization, web asset delivery and leakage boundaries. |
| **AUDIT** | External skills, MCP/plugins, provenance and licensing risks. |

## Use cases

Start with a concrete task; select the narrowest skill that supplies the evidence.

| **Use case** | **Recommended skill** |
| :--- | :--- |
| **Threat-model proprietary code workflows** | [source-code-protection-specialist](skills-it/skills/source-code-protection-specialist/SKILL.md) |
| **Review website asset exposure and access control** | [web-asset-security-specialist](skills-it/skills/web-asset-security-specialist/SKILL.md) |
| **Audit a third-party agent skill before adoption** | [enterprise-skill-security](skills-it/skills/enterprise-skill-security/SKILL.md) |
| **Protect game asset delivery and distribution rights** | [web-asset-protection](skills-it/skills/web-asset-protection/SKILL.md) |
| **Verify server-owned game actions and state** | [server-authoritative-security](skills-it/skills/server-authoritative-security/SKILL.md) |
| **Measure scraping and resource-abuse limits** | [anti-scraping-abuse](skills-it/skills/anti-scraping-abuse/SKILL.md) |
| **Reconcile security evidence before release** | [secure-release-gate](skills-it/skills/secure-release-gate/SKILL.md) |

## Skill atlas

**11 source specialists**, with canonical owner/gate. Select only what the task needs.

| **Specialist** | **Focus** | **Primary gate** |
| :--- | :--- | :--- |
| **[source-code-protection-specialist](skills-it/skills/source-code-protection-specialist/SKILL.md)** | Proprietary code, repo and CI protection | **G4** · Security |
| **[web-asset-security-specialist](skills-it/skills/web-asset-security-specialist/SKILL.md)** | Frontend assets, sessions and CDN security | **G4** · Security |
| **[enterprise-skill-security](skills-it/skills/enterprise-skill-security/SKILL.md)** | External skill, supply-chain and prompt-injection review | **G4** · Security |
| **[threat-modeling-engineer](skills-it/skills/threat-modeling-engineer/SKILL.md)** | STRIDE, trust boundaries and mitigation evidence | **G4** · Security |
| **[software-supply-chain-engineer](skills-it/skills/software-supply-chain-engineer/SKILL.md)** | Dependencies, SBOMs, SAST and provenance | **G4** · Security |
| **[identity-secrets-engineer](skills-it/skills/identity-secrets-engineer/SKILL.md)** | Authentication, access control and secret rotation | **G4** · Security |
| **[container-platform-security-engineer](skills-it/skills/container-platform-security-engineer/SKILL.md)** | RBAC, container hardening and policy controls | **G4** · Security |
| **[web-asset-protection](skills-it/skills/web-asset-protection/SKILL.md)** | Private masters, permitted derivatives, origin/CDN access and rights | **G4** · Security |
| **[server-authoritative-security](skills-it/skills/server-authoritative-security/SKILL.md)** | Server-owned rules/state, replay, idempotency and concurrency | **G4** · Security |
| **[anti-scraping-abuse](skills-it/skills/anti-scraping-abuse/SKILL.md)** | Measured identity/global budgets and legitimate-traffic fairness | **G4** · Security |
| **[secure-release-gate](skills-it/skills/secure-release-gate/SKILL.md)** | Exact-artifact security and rights evidence for canonical owners | **G4** · Security |

Choose one asset reviewer for a shared deliverable: web-asset-security-specialist and web-asset-protection overlap and must not receive duplicate ownership. Source/repository/secrets work remains with source-code-protection-specialist. Specialists contribute evidence; Core Security, independent QA, the Orchestrator and Release retain their existing authority.

## Architecture

**System blueprint.** The four-stage pipeline and supporting technical layers are tailored to this pack. The image illustrates architecture, not a running application or a completed task.

<p align="center"><img src="https://raw.githubusercontent.com/DB-Ducbao113/ai-workflow/main/assets/readme/architecture/security.png" alt="AI Workflow security architecture blueprint showing four linked implementation stages and three supporting system layers" width="100%" /></p>

<details>
<summary><strong>Technical flow / Mermaid source</strong></summary>

The output of each stage must be inspectable before the next gate is marked complete.

```mermaid
flowchart LR
    A["Assets & threats"]
    B["Trust boundaries"]
    C["Controls"]
    D["Adversarial review"]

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
python3 scripts/packs.py install security
python3 scripts/validate-skill-registry.py
```

Version 0.3.0 requires a compatible current core with the shared game/web protection contract (introduced in core commit d406a83) and the matching security pin in its catalog. Update an existing main checkout before installing this version. Shared relative links resolve after installation into core; this source-only branch does not duplicate core files.

The installer checks the pinned commit, verifies SHA-256 file digests and refuses conflicting files. It preserves modified local sources instead of silently overwriting them. Read the [source manifest](pack.json) and the chosen skill before using external tools.

## Quality & boundaries

**Keep evidence, not just a completion claim.** Typical handoff artifacts include:

- Assets/threats register and exact applicable trust boundaries.
- Reviewed permissions and tested preventive/detective controls.
- Residual risks, licensing findings and remediation verification.

> [!CAUTION]
> No watermark, JavaScript anti-copy mechanism or public frontend technique can guarantee prevention of redistribution. Security controls must be tested against specific threats; do not claim absolute protection.

For every task, report **plan complete (YES/NO)**, **PASS/FAIL/BLOCKED/NOT_RUN by item**, **exact stop reason**, and **user support/next action**. See the [Task Closeout Contract](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md).

## Explore the system

- [AI Workflow — architecture, core roles and all 10 packs](https://github.com/DB-Ducbao113/ai-workflow)
- [Pinned pack catalog](https://github.com/DB-Ducbao113/ai-workflow/blob/main/packs/CATALOG.json)
- [Core workflow and gates](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md)
- [Contributing and external-source policy](https://github.com/DB-Ducbao113/ai-workflow/blob/main/CONTRIBUTING.md)

<p align="center"><sub>AI WORKFLOW · SOURCE-ONLY SPECIALIST PACK · EVIDENCE BEFORE PASS</sub></p>

### Reviewed specialist additions

4 newly authored AI Workflow procedures, adapted from pinned rmyndharis/antigravity-skills topics. These are peer-reviewed source instructions published with this pack. Real cloud, database and device provider end-to-end operations remain separately BLOCKED until exercised. Licensing notices and per-skill source locks are kept in the reference directories.

### Game and web security procedures — 0.3.0

Four authored procedures add asset-delivery/rights review, server-authoritative game integrity, measured abuse control and secure-release evidence reconciliation. Their source publication does not certify any game, deploy enforcement or establish asset distribution rights. Core Security plans mandatory tests before implementation; independent final-build verification remains required for applicable product releases.
