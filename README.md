<p align="center"><img src="https://raw.githubusercontent.com/DB-Ducbao113/ai-workflow/main/assets/readme/game.png" alt="Game Development — AI Workflow skill pack" width="100%" /></p>

<div align="center">

  <p><strong>Design playable game loops, build true 3D worlds, and verify what players actually experience.</strong></p>

  <p><a href="https://github.com/DB-Ducbao113/ai-workflow/tree/packs/game"><img src="https://img.shields.io/badge/BRANCH-packs%2Fgame-6e8bc5?style=flat-square" alt="Branch packs/game" /></a> <img src="https://img.shields.io/badge/SKILLS-13-6e8bc5?style=flat-square" alt="13 specialist skills" /> <img src="https://img.shields.io/badge/DISTRIBUTION-source%20only-31415e?style=flat-square" alt="Source-only specialist pack" /> <a href="https://github.com/DB-Ducbao113/ai-workflow"><img src="https://img.shields.io/badge/CORE-AI%20Workflow-284968?style=flat-square" alt="AI Workflow core" /></a></p>

  <p><a href="#overview">Overview</a> · <a href="#use-cases">Use cases</a> · <a href="#skill-atlas">Skills</a> · <a href="#architecture">Architecture</a> · <a href="#install">Install</a> · <a href="#quality--boundaries">Quality</a></p>

</div>

> [!IMPORTANT]
> **Game specialists are not a standalone game engine, an orchestrator, or a source of licensed art.** The AI Workflow core controls gates, review and publication. No upstream installer, remote provider or third-party brand asset is executed or bundled.

## Overview

A complete game is a feedback loop. These thirteen source-backed specialist capabilities cover **player decisions → authoritative rules → actual 3D/presentation → live manual playtests**. Existing `3d` pack skills are for modeling/character/environment; the new `game` pack fills gameplay design, engine control and runtime QA gaps without duplicating them.

| **Capability** | **Contribution** |
| :--- | :--- |
| **DESIGN** | Player goals, core loop, decision rules, game balance, pacing and GDD. |
| **IMPLEMENT** | Deterministic gameplay, genuine 3D assets/cards, Three.js, camera and event reactions. |
| **VERIFY** | Actual game sessions, state correctness, accessibility, motion and target-device performance. |

## Use cases

Choose the smallest set of skills that solves the observed problem; the Orchestrator retains ownership of routing and verification.

| **Use case** | **Recommended skill** |
| :--- | :--- |
| **Convert a rough game idea into a testable design** | [game-design-director](skills-it/skills/game-design-director/SKILL.md) |
| **Build editable 3D cards instead of flat textures** | [game-3d-card-system](skills-it/skills/game-3d-card-system/SKILL.md) |
| **Press V for immediate camera cycle and use WASD correctly** | [game-camera-input](skills-it/skills/game-camera-input/SKILL.md) |
| **Prove live damage/evolution/HUD feedback** | [game-feedback-vfx](skills-it/skills/game-feedback-vfx/SKILL.md) and [game-manual-playtest](skills-it/skills/game-manual-playtest/SKILL.md) |

## Skill atlas

**13 source specialists** are owned by the existing core gate roles, with no new independent coordinator.

| **Specialist** | **Focus** | **Primary gate** |
| :--- | :--- | :--- |
| **[game-design-director](skills-it/skills/game-design-director/SKILL.md)** | Goals, core loop, GDD and playtest hypotheses | **G1** · Analysis |
| **[game-balance-design](skills-it/skills/game-balance-design/SKILL.md)** | Dice/card resources, fairness and exploits | **G1** · Analysis |
| **[game-level-encounter-design](skills-it/skills/game-level-encounter-design/SKILL.md)** | Graybox spaces, readability and encounter pacing | **G3** · Design |
| **[game-ui-hud-design](skills-it/skills/game-ui-hud-design/SKILL.md)** | Compact game HUD, responsive touch and focus | **G3** · Design |
| **[game-feedback-vfx](skills-it/skills/game-feedback-vfx/SKILL.md)** | Damage, victory, evolution, readable event VFX | **G3** · Design |
| **[game-state-rules-engine](skills-it/skills/game-state-rules-engine/SKILL.md)** | Deterministic rules, turns and event resolution | **G5** · Developer |
| **[game-threejs-runtime](skills-it/skills/game-threejs-runtime/SKILL.md)** | Three.js scene, GLB, materials and game loop | **G5** · Developer |
| **[game-3d-asset-production](skills-it/skills/game-3d-asset-production/SKILL.md)** | Actual mesh depth, rig, UV, GLB, PBR and provenance | **G5** · Developer |
| **[game-3d-card-system](skills-it/skills/game-3d-card-system/SKILL.md)** | Physically 3D card geometry and game interactions | **G5** · Developer |
| **[game-camera-input](skills-it/skills/game-camera-input/SKILL.md)** | Immediate view cycle, WASD, orbit and focus safety | **G5** · Developer |
| **[game-ai-encounters](skills-it/skills/game-ai-encounters/SKILL.md)** | NPC/enemy behavior states, telegraphs and fair combat | **G5** · Developer |
| **[game-manual-playtest](skills-it/skills/game-manual-playtest/SKILL.md)** | Live input-to-outcome playtests and visual QA | **G7** · QA |
| **[game-performance-gate](skills-it/skills/game-performance-gate/SKILL.md)** | Target hardware budgets, GPU frames and memory | **G7** · QA |

## Architecture

<p align="center"><picture><source media="(max-width: 780px)" srcset="https://raw.githubusercontent.com/DB-Ducbao113/ai-workflow/main/assets/readme/architecture-mobile/game.png" /><img src="https://raw.githubusercontent.com/DB-Ducbao113/ai-workflow/main/assets/readme/architecture/game.png" alt="Game development: design, 3D implementation, interaction feedback, playtest and performance gates" width="100%" /></picture></p>

<details>
<summary><strong>Technical flow / Mermaid source</strong></summary>

```mermaid
flowchart LR
    A["DESIGN & RULES"]
    B["3D SCENE & CONTROL"]
    C["PRESENTATION"]
    D["REAL PLAYTEST"]
    A --> B
    B --> C
    C --> D
```

</details>

Every skill routes through the canonical core role chain. **No visual event may mutate game state**, and a static screenshot or a successful unit test does not certify the 3D game experience.

## Install

From a compatible core checkout after its catalog has pinned this branch:

```bash
python3 scripts/packs.py install game
python3 scripts/validate-skill-registry.py
```

For 3D mesh/character production also install `3d`; for web motion or frontend integration install `web` where needed. This pack does not install Godot, Unity, Unreal, Blender or Three.js. Existing host-specific runtime skills remain separate.

## Quality & boundaries

- **Crawl and provenance:** [pinned upstream source manifest](skills-it/skills/game-design-director/references/SOURCE-CATALOG.json) records 30 read-only guide snapshots from three independently licensed repositories; SHA-256 locks each source and the pack manifest hashes each distributed file.
- **Rights:** Apache-2.0 and MIT original licenses/attribution accompany archived research. No game artwork, card scans, engine executables, credential probes or upstream installers are imported. Art/model rights remain separate for private previews and public distribution.
- **True 3D:** geometry and normal/material evidence must show depth from off-axis views; a 4K render or an upsample does not make flat source imagery a 4K-native model.
- **Manual QA:** prove full input-to-outcome playtests on the actual engine, with desktop/mobile evidence and real feedback states; classify any absent GPU hardware or user research as NOT_RUN.
- **Source-only:** copying this branch does not automatically load skills, register new gate authorities, install dependencies or claim game functionality is complete.
