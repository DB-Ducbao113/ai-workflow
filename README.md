<p align="center"><img src="https://raw.githubusercontent.com/DB-Ducbao113/ai-workflow/main/assets/readme/3d.png" alt="3D & Spatial Production — AI Workflow specialist pack" width="100%" /></p>

<div align="center">

  <p><strong>Model editable assets, stage physical space, direct cameras, and verify the rendered result.</strong></p>

  <p><a href="https://github.com/DB-Ducbao113/ai-workflow/tree/packs/3d"><img src="https://img.shields.io/badge/BRANCH-packs%2F3d-9278d7?style=flat-square" alt="Branch packs/3d" /></a> <img src="https://img.shields.io/badge/SKILLS-08-9278d7?style=flat-square" alt="8 specialist skills" /> <img src="https://img.shields.io/badge/DISTRIBUTION-source%20only-31415e?style=flat-square" alt="Source-only specialist pack" /> <a href="https://github.com/DB-Ducbao113/ai-workflow"><img src="https://img.shields.io/badge/CORE-AI%20Workflow-284968?style=flat-square" alt="AI Workflow core" /></a></p>

  <p><a href="#overview">Overview</a> · <a href="#use-cases">Use cases</a> · <a href="#skill-atlas">Skills</a> · <a href="#architecture">Architecture</a> · <a href="#install">Install</a> · <a href="#quality--boundaries">Quality</a></p>

</div>

> [!IMPORTANT]
> **A specialist pack, not a standalone application.** The canonical orchestrator, gates and release authority remain in [AI Workflow main](https://github.com/DB-Ducbao113/ai-workflow). Installing a pack registers source guidance; it does not install its external runtimes or grant account permissions.

## Overview

From a reference image to a reproducible scene: this pack focuses on real geometry, believable scale, motion, camera intent, and technical evidence—not a single attractive still.

| **Capability** | **Contribution** |
| :--- | :--- |
| **CREATE** | Characters, environments and reconstructed objects with editable geometry. |
| **DIRECT** | Rigging, camera movement, previs, shot markers and scene timing. |
| **VERIFY** | Scale, render settings, visibility, animation and independent 3D QA. |

## Use cases

Start with a concrete task; select the narrowest skill that supplies the evidence.

| **Use case** | **Recommended skill** |
| :--- | :--- |
| **Rebuild a reference as an editable model** | [3d-reconstruction-specialist](skills-it/skills/3d-reconstruction-specialist/SKILL.md) |
| **Block a cinematic scene before final rendering** | [blender-previs-storyboard](skills-it/skills/blender-previs-storyboard/SKILL.md) |
| **Import georeferenced terrain and buildings** | [blendergis-geospatial](skills-it/skills/blendergis-geospatial/SKILL.md) |

## Skill atlas

**8 source specialists**, with canonical owner/gate. Select only what the task needs.

| **Specialist** | **Focus** | **Primary gate** |
| :--- | :--- | :--- |
| **[3d-reconstruction-specialist](skills-it/skills/3d-reconstruction-specialist/SKILL.md)** | Editable mesh reconstruction from images and 3D sources | **G5** · Build |
| **[3d-environment-artist](skills-it/skills/3d-environment-artist/SKILL.md)** | Real-scale environments, rooms and modular spatial scenes | **G5** · Build |
| **[3d-cinematic-production](skills-it/skills/3d-cinematic-production/SKILL.md)** | Camera-driven sequences and reproducible 3D renders | **G5** · Build |
| **[3d-character-artist](skills-it/skills/3d-character-artist/SKILL.md)** | Original character silhouette, anatomy and materials | **G5** · Build |
| **[3d-character-rigger](skills-it/skills/3d-character-rigger/SKILL.md)** | Armatures, skin weights, animation and facial shapes | **G5** · Build |
| **[3d-scene-qa](skills-it/skills/3d-scene-qa/SKILL.md)** | Independent scene, camera and motion verification | **G7** · QA |
| **[blendergis-geospatial](skills-it/skills/blendergis-geospatial/SKILL.md)** | Georeferenced Blender terrain, OSM and GIS imports | **G5** · Build |
| **[blender-previs-storyboard](skills-it/skills/blender-previs-storyboard/SKILL.md)** | 3D shot blocking, camera markers and previs stills | **G5** · Build |

## Architecture

**System blueprint.** The four-stage pipeline and supporting technical layers are tailored to this pack. The image illustrates architecture, not a running application or a completed task.

<p align="center"><img src="https://raw.githubusercontent.com/DB-Ducbao113/ai-workflow/main/assets/readme/architecture/3d.png" alt="AI Workflow 3d architecture blueprint showing four linked implementation stages and three supporting system layers" width="100%" /></p>

<details>
<summary><strong>Technical flow / Mermaid source</strong></summary>

The output of each stage must be inspectable before the next gate is marked complete.

```mermaid
flowchart LR
    A["Reference & scale"]
    B["Model & rig"]
    C["Camera & animation"]
    D["Render & inspect"]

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
python3 scripts/packs.py install 3d
python3 scripts/validate-skill-registry.py
```

The installer checks the pinned commit, verifies SHA-256 file digests and refuses conflicting files. Read the [source manifest](pack.json) and the chosen skill before using external tools.

## Quality & boundaries

**Keep evidence, not just a completion claim.** Typical handoff artifacts include:

- Editable .blend / GLB or source scene and dimensions.
- Scene/camera settings, frame outputs and timing evidence.
- 3D QA review of actual geometry, renders, animation and continuity.

> [!CAUTION]
> BlenderGIS is a separately licensed add-on; the adapter does not bundle/install it. Verify the host Blender version and license before running. A still image cannot PASS a requested animation.

For every task, report **plan complete (YES/NO)**, **PASS/FAIL/BLOCKED/NOT_RUN by item**, **exact stop reason**, and **user support/next action**. See the [Task Closeout Contract](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/TASK-CLOSEOUT-CONTRACT.md).

## Explore the system

- [AI Workflow — architecture, core roles and all 10 packs](https://github.com/DB-Ducbao113/ai-workflow)
- [Pinned pack catalog](https://github.com/DB-Ducbao113/ai-workflow/blob/main/packs/CATALOG.json)
- [Core workflow and gates](https://github.com/DB-Ducbao113/ai-workflow/blob/main/workflow/MASTER-WORKFLOW.md)
- [Contributing and external-source policy](https://github.com/DB-Ducbao113/ai-workflow/blob/main/CONTRIBUTING.md)

<p align="center"><sub>AI WORKFLOW · SOURCE-ONLY SPECIALIST PACK · EVIDENCE BEFORE PASS</sub></p>
