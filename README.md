<div align="center">

# AI Workflow

**Clear scope. Focused agents. Verified delivery.**

A practical workflow for coding agents: plan the task, choose the right skills, build within scope, and verify the result before calling it done.

[![Core CI](https://github.com/DB-Ducbao113/ai-workflow/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/DB-Ducbao113/ai-workflow/actions/workflows/ci.yml) ![10 core roles](https://img.shields.io/badge/CORE%20ROLES-10-38bdf8?style=flat-square) ![9 Spec Kit tools](https://img.shields.io/badge/SPEC%20KIT-9-6c9ad5?style=flat-square) ![116 optional specialists](https://img.shields.io/badge/SPECIALISTS-116-5dcba5?style=flat-square) [![Core license MIT](https://img.shields.io/badge/LICENSE-MIT-97a4c5?style=flat-square)](LICENSE)

[**Quick start**](#quick-start) · [Explore the packs](#specialist-packs) · [How it works](#architecture) · [Documentation](#documentation)

</div>

---

## Quick start

### 1. Clone and verify the core

```bash
git clone https://github.com/DB-Ducbao113/ai-workflow.git
cd ai-workflow
python3 scripts/validate-repo.py
python3 scripts/validate-skill-registry.py
```

The clone includes **10 core roles** and **9 Spec Kit tools**. Specialist packs are optional.

### 2. Give your agent a task

Open your target project in your coding agent and provide this prompt. Replace the paths and task with your own.

```text
Use /absolute/path/to/ai-workflow as the workflow root.
Read its AGENTS.md and skills/orchestrator-intake/SKILL.md.
Work in /absolute/path/to/my-project.
Choose only the roles this task needs. Preserve uncommitted work.
Run the relevant checks and report what passed or remains blocked.

My request: improve the settings screen without changing authentication.
```

### 3. Add a pack when you need it

```bash
python3 scripts/packs.py list
python3 scripts/packs.py install web
python3 scripts/validate-skill-registry.py
```

Pack installation verifies pinned source and file checksums. It does not install frameworks, Blender add-ons, cloud SDKs or credentials. For host setup and examples, read [Getting started](docs/GETTING-STARTED.md).


## Why AI Workflow?

One orchestrator owns progress. Each selected role owns a clear part of the work. Independent checks decide whether the result is ready.

| **Capability** | **What it delivers** |
| :--- | :--- |
| **PLAN** | Turn a request into a traceable specification, choose owners and identify relevant specialists. |
| **EXECUTE** | Make controlled changes, preserve unrelated work, test the real behavior and resolve failures. |
| **VERIFY** | Verify every required outcome, surface blockers honestly and produce a four-part closeout report. |

Use the smallest set of roles the task needs. Specialists add expertise within existing gates; publication, deployment and other reserved decisions still require the user's authority.

## Architecture

<p align="center"><picture><source media="(max-width: 780px)" srcset="assets/readme/architecture-mobile/main.png" /><img src="assets/readme/architecture/main.png" alt="AI Workflow architecture: intake and specification, orchestration, scoped implementation, independent review and controlled release; lower layers for governance, pinned specialist packs and evidence" width="100%" /></picture></p>

**System view.** The image is a designed architecture schematic, not a runtime screenshot. The exact role ownership, loops and gates remain in the editable flow below.

<details>
<summary><strong>Technical flow / Mermaid source</strong></summary>

```mermaid
flowchart TD
    Task["Task & approved scope"]
    O["Orchestrator · spec + checkpoint"]
    R["Relevant core role / gate"]
    S["Optional pinned specialist pack"]
    I["Real implementation + evidence"]
    V{"Independent checks pass?"}
    F["Fix, retest or record blocker"]
    D["Authorized delivery / release"]
    C["Four-part completion report"]

    Task --> O
    O --> R
    R <--> S
    R --> I
    I --> V
    V -->|No| F
    F --> R
    V -->|Yes| D
    D --> C
```

</details>

See the [master workflow](workflow/MASTER-WORKFLOW.md) and [role chain](workflow/ROLE-CHAIN.md) for gate transitions and handoffs.

## Specialist packs

**10 optional packs · 116 specialist skills.** Select the pack that matches your work; browse its README for individual skills. Each pack is a separate source distribution pinned by the [catalog](packs/CATALOG.json).

| **Pack** | **Focus** | **Skills** | **Install** |
| :--- | :--- | ---: | :--- |
| **[3D & Spatial](https://github.com/DB-Ducbao113/ai-workflow/tree/packs/3d)** | Editable geometry, rigging, BlenderGIS, cinematic previs and 3D QA | **8** | `python3 scripts/packs.py install 3d` |
| **[AI & Research](https://github.com/DB-Ducbao113/ai-workflow/tree/packs/ai-research)** | Scientific methods, numerical validation, agent systems and model APIs | **14** | `python3 scripts/packs.py install ai-research` |
| **[Backend & Data](https://github.com/DB-Ducbao113/ai-workflow/tree/packs/backend-data)** | Service architecture, API delivery, databases and Stripe workflows | **9** | `python3 scripts/packs.py install backend-data` |
| **[Cloud & Reliability](https://github.com/DB-Ducbao113/ai-workflow/tree/packs/cloud)** | AWS, Azure, GCP, Cloudflare and SRE practices | **12** | `python3 scripts/packs.py install cloud` |
| **[Design & Media](https://github.com/DB-Ducbao113/ai-workflow/tree/packs/design-media)** | Direction, 2D frame animation, storyboard, fframes, voice casting and video QA | **9** | `python3 scripts/packs.py install design-media` |
| **[Developer Tools](https://github.com/DB-Ducbao113/ai-workflow/tree/packs/dev)** | Graphify, Archify, clean coding, humanizer and Meta APIs | **11** | `python3 scripts/packs.py install dev` |
| **[Game Design & 3D](https://github.com/DB-Ducbao113/ai-workflow/tree/packs/game)** | GDD, rules, 3D cards/assets, Three.js, camera, HUD, VFX, manual playtests | **13** | `python3 scripts/packs.py install game` |
| **[Mobile](https://github.com/DB-Ducbao113/ai-workflow/tree/packs/mobile)** | Flutter, iOS design, simulator testing, accessibility and stability | **8** | `python3 scripts/packs.py install mobile` |
| **[Security & Trust](https://github.com/DB-Ducbao113/ai-workflow/tree/packs/security)** | Source protection, web assets and external skill/supply-chain review | **7** | `python3 scripts/packs.py install security` |
| **[Web Experiences](https://github.com/DB-Ducbao113/ai-workflow/tree/packs/web)** | React, browser QA, Stitch, Scrolltide, motion and accessibility | **25** | `python3 scripts/packs.py install web` |

<details>
<summary><strong>How specialist packaging is kept safe</strong></summary>

- Pack metadata lives in [`packs/CATALOG.json`](packs/CATALOG.json), including exact SHA-1 Git commits and specialist ownership.
- Each branch provides `pack.json`, `README.md`, and source skill files with SHA-256 checksums. External upstream software or licensed media is not silently bundled.
- For web revision `f4c575d`, the installer verifies the original files, aligns the trigger and gate header of `frontend-design-system` with the manifest, then checks a separate SHA-256 digest before writing. This compatibility step applies only to the installer.
- Changing a pack requires updating the pinned commit in the core catalog and rerunning the core validators. A branch may have source work newer than the version approved by the catalog.
- The [28 reviewed Antigravity-informed specialists](docs/reviews/antigravity-28-integration.md) include independent source QA with 55 resolved findings. Production/provider end-to-end validation remains separately BLOCKED.
- The installer rejects unsafe Git entries, unexpected files, duplicated skills, incorrect IDs and conflicting local content.

</details>

## Core roles

The core defines responsibilities from intake to release. A task uses only applicable gates; required failures return to their owner for repair.

<details>
<summary><strong>Explore the 10 roles and their source instructions</strong></summary>

| **Gate** | **Core role** | **Primary responsibility** |
| :--- | :--- | :--- |
| **00** | [orchestrator-intake](skills/orchestrator-intake/SKILL.md) | Scope, routing, checkpoints and progress ownership |
| **01** | [business-analyst](skills/business-analyst/SKILL.md) | Requirements, acceptance criteria and traceability |
| **02** | [solution-architect](skills/solution-architect/SKILL.md) | System contracts, architecture and decisions |
| **03** | [ui-ux-design](skills/ui-ux-design/SKILL.md) | Design research, prototypes and interaction review |
| **04** | [security-engineer](skills/security-engineer/SKILL.md) | Threats, permissions and protective requirements |
| **05** | [developer](skills/developer/SKILL.md) | Implementation, unit tests and dev evidence |
| **05b** | [code-review](skills/code-review/SKILL.md) | Independent code review and revision loop |
| **06** | [integration-engineer](skills/integration-engineer/SKILL.md) | Combined contract and real integration verification |
| **07** | [qa-tester](skills/qa-tester/SKILL.md) | Independent acceptance tests and evidence |
| **08** | [release-devops](skills/release-devops/SKILL.md) | Authorized release, monitoring and rollback |

The **9 Spec Kit tools** support these roles; they are not additional gate owners. Registered tools live in [the skill registry](skills-index/SKILL-REGISTRY.json).

</details>

## Proof & quality

A completion claim must point to evidence for the actual work. A green CI run does not certify a browser, provider or device check that was never executed.

<details>
<summary><strong>What each kind of work must prove</strong></summary>

| **Work type** | **Evidence required before PASS** |
| :--- | :--- |
| **Coding / integration** | Actual commands, logs, reproducible tests, scoped code diff and integration evidence. |
| **Web design / motion** | Live browser session, desktop and mobile screenshots, changed states, scroll checkpoints and visual review. |
| **Native mobile UI** | A running simulator/emulator, screenshots of changed screens, lifecycle and interaction checks. |
| **Video / 3D** | Actual viewed storyboard/frames, moving shots, decoded sound, timeline/captions and final export review; synthetic smoke is not film approval. |
| **Voice-over** | Comparable real auditions, independent listening, pronunciation/scene fit, usage permission/consent and owner approval. |
| **Release** | Independent QA, explicit authority, exact commit/artifact, rollout plan and rollback path. |

Every closeout states: **plan complete YES/NO; each part PASS/FAIL/BLOCKED/NOT_RUN; why work stopped; and the next action or user support needed.** See the [closeout contract](workflow/TASK-CLOSEOUT-CONTRACT.md).

</details>

<details>
<summary><strong>Run the repository checks</strong></summary>

```bash
python3 -m unittest discover -s scripts/tests -v
python3 scripts/validate-repo.py
python3 scripts/validate-skill-registry.py
python3 scripts/validate-core-links.py
python3 scripts/validate-readme-visuals.py
```

The [CI workflow](.github/workflows/ci.yml) runs core tests, Archify smoke, and offline Blender/GLB and real-document checks on pushes. The four browser/media suites have manual triggers; a skipped job is not a passed test. Details: [Source tooling and runtime coverage](docs/SOURCE-TOOLING.md).

</details>

## Documentation

- **Start:** [Getting started](docs/GETTING-STARTED.md) · [Operating rules](AGENTS.md) · [Contribution guide](CONTRIBUTING.md).
- **Plan and coordinate:** [Master workflow](workflow/MASTER-WORKFLOW.md) · [Routing](workflow/ROUTING-MATRIX.md) · [Role chain](workflow/ROLE-CHAIN.md) · [Deep work](workflow/DEEP-WORK-PROTOCOL.md).
- **Design and build:** [Playable 3D games](docs/game/PLAYABLE-3D-GAME-DESIGN.md) · [Blender → GLB → web](workflow/BLENDER-GLB-WEB-PIPELINE.md) · [Offline source tooling](docs/SOURCE-TOOLING.md).
- **Verify:** [UI screenshots](workflow/UI-RUN-SCREENSHOT-CONTRACT.md) · [Video production](workflow/VIDEO-PRODUCTION-CONTRACT.md) · [Harness engineering](workflow/HARNESS-ENGINEERING.md) · [Skill evaluations](workflow/SKILL-BEHAVIOR-EVALUATION.md).
- **Maintain:** [README visual standard](workflow/README-VISUAL-STANDARD.md) · [Security policy](SECURITY.md) · [License](LICENSE).

<details>
<summary><strong>Optional integrations: GetDesign and VoltAgent</strong></summary>

### Design references from GetDesign

AI Workflow supports the [VoltAgent GetDesign catalog](https://getdesign.md/)
as optional, pinned `DESIGN.md` reference material for UI/UX research.
The canonical distribution is the `getdesign-reference-workflow` specialist
in `packs/web` (installed via `python3 scripts/packs.py install web` using the reviewed catalog pin).
The [GetDesign integration guide](integrations/getdesign-md/README.md)
documents design-reference selection, provenance and Gate 3 handoffs.
The offline catalog covers 134 designs without copying third-party brand
assets, replacing a project's design system, or enabling a paid service.

```bash
python3 scripts/getdesign_reference.py list
# See integrations/getdesign-md/README.md for a pinned source checkout and import.
```

### Claude Code subagents from VoltAgent

The repository also includes **eight curated, namespaced Claude Code subagents**
adapted from [VoltAgent/awesome-claude-code-subagents](https://github.com/VoltAgent/awesome-claude-code-subagents).
The `voltagent-subagent-profiles` specialist is distributed in
`packs/ai-research` (installed via `python3 scripts/packs.py install ai-research` using the reviewed catalog pin). Its installer copies only approved
profiles into the selected Claude Code project.
They help with task context, worker coordination, test automation, security,
performance, production incidents, networking and Flutter. Their upstream
definitions are MIT-licensed, pinned and SHA-256 verified. These subagents
remain delegated contributors to the existing AI Workflow gate owners.

```bash
python3 scripts/voltagent_agents.py verify
python3 scripts/voltagent_agents.py list
python3 scripts/voltagent_agents.py install --target /path/to/project --agents test-automator flutter-expert --dry-run
```

The profiles are available in [`.claude/agents/`](.claude/agents/) when
Claude Code opens this repository. Install selected profiles into another
project with the command above (remove `--dry-run` to copy). See the
[VoltAgent integration guide](integrations/voltagent/README.md) for provenance,
scope limits and host compatibility.

</details>

## Repository map

<details>
<summary><strong>Browse the source layout</strong></summary>

```text
AGENTS.md               Core operating rules and permission boundaries
skills/                 10 canonical role skills
skills-it/.github/      9 Spec Kit integration tools
skills-index/           Active role/tool registry
workflow/               Routing, handoffs, Gate evidence and closeout contracts
templates/              Plans, task records and verification reports
packs/CATALOG.json      Pin and integrity inventory for 10 specialist branches
scripts/packs.py        Safe specialist installer and SHA verifier
integrations/getdesign-md/  Pinned reference inventory and design QA handoff
scripts/getdesign_reference.py  Offline catalog and safe reference importer
.claude/agents/          Eight scoped Claude Code subagent profiles
integrations/voltagent/  Pinned source manifest and usage guide
vendor/voltagent-subagents/  Selected MIT-licensed source definitions
scripts/voltagent_agents.py  Verified subagent installer
scripts/tests/          Core unit and regression tests
assets/readme/          Self-hosted original README illustrations
docs/                   Getting started and operating references
```

The specialist pack branches are separate source distributions, not folders installed by the core clone.

</details>

## Using the skills with different agents

The repository ships the canonical core instructions in Git and a [Claude plugin marketplace descriptor](.claude-plugin/marketplace.json). Codex, Cursor and other agent environments can also work from a clone by reading [AGENTS.md](AGENTS.md) and the selected installed skill. **Compatibility with any specific host's current plugin UX or a third-party runtime should be verified on that host.**

## License and boundaries

The core is [MIT licensed](LICENSE), © 2026 Nguyen Duc Bao. External adaptations and utilities may have their own licenses, distribution limits and service terms; inspect each specialist's source attribution. Installing a skill does not grant credentials or authorize deployment.

---

<p align="center"><strong>Plan deliberately. Build within scope. Verify before PASS.</strong></p>
