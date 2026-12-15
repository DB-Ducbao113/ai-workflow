<p align="center"><img src="https://raw.githubusercontent.com/DB-Ducbao113/ai-workflow/main/assets/readme/design-media.png" alt="Design & Media — AI Workflow specialist pack" width="100%" /></p>

<div align="center">

  <p><strong>Direct coherent stories, cast voices, animate shots, and review the final cut.</strong></p>

  <p><a href="https://github.com/DB-Ducbao113/ai-workflow/tree/packs/design-media"><img src="https://img.shields.io/badge/BRANCH-packs%2Fdesign--media-d96c9d?style=flat-square" alt="Branch packs/design-media" /></a> <img src="https://img.shields.io/badge/SKILLS-09-d96c9d?style=flat-square" alt="9 specialist skills" /> <img src="https://img.shields.io/badge/DISTRIBUTION-source%20only-31415e?style=flat-square" alt="Source-only specialist pack" /> <a href="https://github.com/DB-Ducbao113/ai-workflow"><img src="https://img.shields.io/badge/CORE-AI%20Workflow-284968?style=flat-square" alt="AI Workflow core" /></a></p>

  <p><a href="#overview">Overview</a> · <a href="#use-cases">Use cases</a> · <a href="#skill-atlas">Skills</a> · <a href="#architecture">Architecture</a> · <a href="#install">Install</a> · <a href="#quality--boundaries">Quality</a></p>

</div>

> [!IMPORTANT]
> **A specialist pack, not a standalone application.** The canonical orchestrator, gates and release authority remain in [AI Workflow main](https://github.com/DB-Ducbao113/ai-workflow). Installing a pack registers source guidance; it does not install its external runtimes or grant account permissions.

## Overview

A video production is a chain of explicit creative decisions: script, cast, framing, storyboard, previs, animation, edit, voice, sound and delivery—not simply exporting MP4.

| **Capability** | **Contribution** |
| :--- | :--- |
| **DIRECT** | Story beats, camera grammar, blocking, acting and voice casting. |
| **PRODUCE** | Visible storyboards, animatics, motion/fframes and timed cuts. |
| **FINISH** | Rights, captions, sound, editing, color and export QA. |

## Use cases

Start with a concrete task; select the narrowest skill that supplies the evidence.

| **Use case** | **Recommended skill** |
| :--- | :--- |
| **Design a shot list and cinematic camera path** | [shot-director](skills-it/skills/shot-director/SKILL.md) |
| **Audition Vietnamese/English VO with consent and license checks** | [voice-casting-direction](skills-it/skills/voice-casting-direction/SKILL.md) |
| **Build a source-backed video workflow** | [video-production-pipeline](skills-it/skills/video-production-pipeline/SKILL.md) |

## Skill atlas

**9 source specialists**, with canonical owner/gate. Select only what the task needs.

| **Specialist** | **Focus** | **Primary gate** |
| :--- | :--- | :--- |
| **[direct-video](skills-it/skills/direct-video/SKILL.md)** | Film direction, continuity, shots and review | **G3** · Design |
| **[2d-frame-animation](skills-it/skills/2d-frame-animation/SKILL.md)** | 2D character/object keyframes and temporal animation QA | **G3** · Design |
| **[fframes-video](skills-it/skills/fframes-video/SKILL.md)** | Code-driven video, Rust/SVG motion and audio exports | **G3** · Design |
| **[shot-director](skills-it/skills/shot-director/SKILL.md)** | Framing, lenses, blocking and camera movement | **G3** · Design |
| **[storyboard-animatic](skills-it/skills/storyboard-animatic/SKILL.md)** | Shot panels, timed cut plans and animatic review | **G3** · Design |
| **[director-performance](skills-it/skills/director-performance/SKILL.md)** | Scene beats, actor objectives, gestures and delivery | **G3** · Design |
| **[film-postproduction](skills-it/skills/film-postproduction/SKILL.md)** | Editorial, sound, grade and export QA contract | **G3** · Design |
| **[video-production-pipeline](skills-it/skills/video-production-pipeline/SKILL.md)** | Eleven-stage film production and runnable reference | **G3** · Design |
| **[voice-casting-direction](skills-it/skills/voice-casting-direction/SKILL.md)** | Voice auditions, performance fit, rights and consent | **G3** · Design |

## Architecture

**System blueprint.** The four-stage pipeline and supporting technical layers are tailored to this pack. The image illustrates architecture, not a running application or a completed task.

<p align="center"><img src="https://raw.githubusercontent.com/DB-Ducbao113/ai-workflow/main/assets/readme/architecture/design-media.png" alt="AI Workflow design-media architecture blueprint showing four linked implementation stages and three supporting system layers" width="100%" /></p>

<details>
<summary><strong>Technical flow / Mermaid source</strong></summary>

The output of each stage must be inspectable before the next gate is marked complete.

```mermaid
flowchart LR
    A["Script & casting"]
    B["Shots & animatic"]
    C["Render & edit"]
    D["Listen & deliver"]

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
python3 scripts/packs.py install design-media
python3 scripts/validate-skill-registry.py
```

The installer checks the pinned commit, verifies SHA-256 file digests and refuses conflicting files. Read the [source manifest](pack.json) and the chosen skill before using external tools.

## Quality & boundaries

**Keep evidence, not just a completion claim.** Typical handoff artifacts include:

- Script/shot IDs, visible storyboard and timed animatic.
- Real audition WAVs, listening notes and usage-rights approval for spoken media.
- Decoded final video, sound/caption checks and recorded creative decisions.

> [!CAUTION]
> The reference video renderer is a technical smoke, not a finished film. Voice catalogs do not prove quality. External TTS, fframes Rust/FFmpeg, Blender and mixing tools require separate setup and final human review.

For every task, report **plan complete (YES/NO)**, **PASS/FAIL/BLOCKED/NOT_RUN by item**, **exact stop reason**, and **user support/next action**. See the [Task Closeout Contract](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md).

## Explore the system

- [AI Workflow — architecture, core roles and all 10 packs](https://github.com/DB-Ducbao113/ai-workflow)
- [Pinned pack catalog](https://github.com/DB-Ducbao113/ai-workflow/blob/main/packs/CATALOG.json)
- [Core workflow and gates](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md)
- [Contributing and external-source policy](https://github.com/DB-Ducbao113/ai-workflow/blob/main/CONTRIBUTING.md)

<p align="center"><sub>AI WORKFLOW · SOURCE-ONLY SPECIALIST PACK · EVIDENCE BEFORE PASS</sub></p>
