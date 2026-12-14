<p align="center"><img src="https://raw.githubusercontent.com/DB-Ducbao113/ai-workflow/main/assets/readme/mobile.png" alt="Mobile Engineering — AI Workflow specialist pack" width="100%" /></p>

<div align="center">

  <p><strong>Ship responsive native-feeling screens and verify behavior on real simulators.</strong></p>

  <p><a href="https://github.com/DB-Ducbao113/ai-workflow/tree/packs/mobile"><img src="https://img.shields.io/badge/BRANCH-packs%2Fmobile-dc855e?style=flat-square" alt="Branch packs/mobile" /></a> <img src="https://img.shields.io/badge/SKILLS-08-dc855e?style=flat-square" alt="8 specialist skills" /> <img src="https://img.shields.io/badge/DISTRIBUTION-source%20only-31415e?style=flat-square" alt="Source-only specialist pack" /> <a href="https://github.com/DB-Ducbao113/ai-workflow"><img src="https://img.shields.io/badge/CORE-AI%20Workflow-284968?style=flat-square" alt="AI Workflow core" /></a></p>

  <p><a href="#overview">Overview</a> · <a href="#use-cases">Use cases</a> · <a href="#skill-atlas">Skills</a> · <a href="#architecture">Architecture</a> · <a href="#install">Install</a> · <a href="#quality--boundaries">Quality</a></p>

</div>

> [!IMPORTANT]
> **A specialist pack, not a standalone application.** The canonical orchestrator, gates and release authority remain in [AI Workflow main](https://github.com/DB-Ducbao113/ai-workflow). Installing a pack registers source guidance; it does not install its external runtimes or grant account permissions.

## Overview

A good mobile experience respects platform navigation, accessibility, permissions, lifecycle and performance—not only a pleasing static mockup.

| **Capability** | **Contribution** |
| :--- | :--- |
| **DESIGN** | iOS-native interaction, scalable touch and accessible semantics. |
| **BUILD** | Flutter application changes within the existing architecture. |
| **VERIFY** | Emulator/simulator screenshots, deterministic tests and device health. |

## Use cases

Start with a concrete task; select the narrowest skill that supplies the evidence.

| **Use case** | **Recommended skill** |
| :--- | :--- |
| **Build a Flutter feature without breaking state** | [flutter-developer](skills-it/skills/flutter-developer/SKILL.md) |
| **Review iPhone screen layout and navigation** | [ios-mobile-design](skills-it/skills/ios-mobile-design/SKILL.md) |
| **Test permissions, lifecycle and accessibility** | [mobile-qa-engineer](skills-it/skills/mobile-qa-engineer/SKILL.md) |

## Skill atlas

**8 source specialists**, with canonical owner/gate. Select only what the task needs.

| **Specialist** | **Focus** | **Primary gate** |
| :--- | :--- | :--- |
| **[flutter-developer](skills-it/skills/flutter-developer/SKILL.md)** | Flutter features within the current app architecture | **G5** · Build |
| **[ios-mobile-design](skills-it/skills/ios-mobile-design/SKILL.md)** | Native-feeling iPhone UX and Human Interface Guidelines | **G3** · Design |
| **[mobile-accessibility-auditor](skills-it/skills/mobile-accessibility-auditor/SKILL.md)** | VoiceOver/TalkBack semantics, scaling and focus | **G7** · QA |
| **[mobile-incident-responder](skills-it/skills/mobile-incident-responder/SKILL.md)** | Crash/ANR triage and rollback coordination | **G0** · Intake |
| **[mobile-performance-engineer](skills-it/skills/mobile-performance-engineer/SKILL.md)** | Startup, memory, frame pacing, battery and thermals | **G7** · QA |
| **[mobile-qa-engineer](skills-it/skills/mobile-qa-engineer/SKILL.md)** | Device lifecycle, permissions and end-to-end QA | **G7** · QA |
| **[mobile-test-automation-engineer](skills-it/skills/mobile-test-automation-engineer/SKILL.md)** | Deterministic Android/iOS test harnesses | **G7** · QA |
| **[mobile-release-quality-engineer](skills-it/skills/mobile-release-quality-engineer/SKILL.md)** | Mobile lifecycle, permissions, offline and release QA | **G7** · QA |

## Architecture

**System blueprint.** The four-stage pipeline and supporting technical layers are tailored to this pack. The image illustrates architecture, not a running application or a completed task.

<p align="center"><img src="https://raw.githubusercontent.com/DB-Ducbao113/ai-workflow/main/assets/readme/architecture/mobile.png" alt="AI Workflow mobile architecture blueprint showing four linked implementation stages and three supporting system layers" width="100%" /></p>

<details>
<summary><strong>Technical flow / Mermaid source</strong></summary>

The output of each stage must be inspectable before the next gate is marked complete.

```mermaid
flowchart LR
    A["User journey"]
    B["Platform design"]
    C["App implementation"]
    D["Simulator/device QA"]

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
python3 scripts/packs.py install mobile
python3 scripts/validate-skill-registry.py
```

The installer checks the pinned commit, verifies SHA-256 file digests and refuses conflicting files. Read the [source manifest](pack.json) and the chosen skill before using external tools.

## Quality & boundaries

**Keep evidence, not just a completion claim.** Typical handoff artifacts include:

- Working app build, platform-specific interaction and change notes.
- Actual simulator/emulator screenshots of changed screens.
- Lifecycle, permissions, accessibility and performance evidence as applicable.

> [!CAUTION]
> A simulator visual PASS is not a physical-device sensor or performance PASS. Run real simulator/emulator tests and inspect screenshots after any UI change.

For every task, report **plan complete (YES/NO)**, **PASS/FAIL/BLOCKED/NOT_RUN by item**, **exact stop reason**, and **user support/next action**. See the [Task Closeout Contract](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md).

## Explore the system

- [AI Workflow — architecture, core roles and all 10 packs](https://github.com/DB-Ducbao113/ai-workflow)
- [Pinned pack catalog](https://github.com/DB-Ducbao113/ai-workflow/blob/main/packs/CATALOG.json)
- [Core workflow and gates](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md)
- [Contributing and external-source policy](https://github.com/DB-Ducbao113/ai-workflow/blob/main/CONTRIBUTING.md)

<p align="center"><sub>AI WORKFLOW · SOURCE-ONLY SPECIALIST PACK · EVIDENCE BEFORE PASS</sub></p>

### Reviewed specialist additions

1 newly authored AI Workflow procedures, adapted from pinned rmyndharis/antigravity-skills topics. These are peer-reviewed source instructions published with this pack. Real cloud, database and device provider end-to-end operations remain separately BLOCKED until exercised. Licensing notices and per-skill source locks are kept in the reference directories.
