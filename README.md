<p align="center"><img src="assets/readme/main.png" alt="AI Workflow — one orchestrator, clear ownership and evidence before PASS" width="100%" /></p>

<div align="center">

  <p><strong>A modular engineering workflow for agents that must finish, verify and explain their work.</strong></p>

  <p><a href="https://github.com/DB-Ducbao113/ai-workflow/actions/workflows/ci.yml"><img src="https://github.com/DB-Ducbao113/ai-workflow/actions/workflows/ci.yml/badge.svg?branch=main" alt="Core CI" /></a> <img src="https://img.shields.io/badge/CORE%20ROLES-10-38bdf8?style=flat-square" alt="10 core roles" /> <img src="https://img.shields.io/badge/TOOLS-09-6c9ad5?style=flat-square" alt="9 Spec Kit tools" /> <img src="https://img.shields.io/badge/SPECIALISTS-116-5dcba5?style=flat-square" alt="116 optional specialist skills" /> <a href="LICENSE"><img src="https://img.shields.io/badge/CORE%20LICENSE-MIT-97a4c5?style=flat-square" alt="Core license MIT" /></a></p>

  <p><a href="#quick-start">Quick start</a> · <a href="#architecture">Architecture</a> · <a href="#specialist-packs">Specialist packs</a> · <a href="#core-roles">Core roles</a> · <a href="#proof--quality">Quality</a> · <a href="#documentation">Documentation</a></p>

</div>

> [!IMPORTANT]
> **One canonical orchestrator, ten core roles, ten optional source packs.** Specialists contribute expertise to an existing gate; they do not create independent authority to merge, deploy or publish. A tool output and a completed worker message are not acceptance evidence on their own.

## Why AI Workflow?

For the published document-conversion and Blender/GLB commands and their CI
coverage, see [offline source tooling](docs/SOURCE-TOOLING.md).

| **Capability** | **What it delivers** |
| :--- | :--- |
| **PLAN** | Turn a request into a traceable specification, choose owners and identify relevant specialists. |
| **EXECUTE** | Make controlled changes, preserve unrelated work, test the real behavior and resolve failures. |
| **VERIFY** | Verify every required outcome, surface blockers honestly and produce a four-part closeout report. |

The goal is a **repeatable development process**, not a larger collection of prompts. The core system defines handoffs and test gates; domain packs are optional capabilities selected only when a task requires them.

## Quick start

Clone the main branch and inspect the system before adding a pack:

```bash
git clone https://github.com/DB-Ducbao113/ai-workflow.git
cd ai-workflow

python3 scripts/validate-repo.py
python3 scripts/validate-skill-registry.py
python3 scripts/packs.py list
```

Install only the specialist pack you need:

```bash
python3 scripts/packs.py install web
python3 scripts/validate-skill-registry.py
```

The installer pins a reviewed Git commit, checks every specialist file against SHA-256, and refuses conflicting files. **Pack installation does not install third-party frameworks, cloud SDKs, Blender add-ons or API credentials.** See [getting started](docs/GETTING-STARTED.md) for other hosts and integration modes.

### Design references from GetDesign

AI Workflow supports the [VoltAgent GetDesign catalog](https://getdesign.md/)
as optional, pinned `DESIGN.md` reference material for UI/UX research.
The canonical distribution is the `getdesign-reference-workflow` specialist
in `packs/web` (installed via `python3 scripts/packs.py install web` after
the catalog's pinned pack commit is published).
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
`packs/ai-research` (installed via `python3 scripts/packs.py install ai-research`
after the pinned pack commit is published). Its installer copies only approved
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

**Gate ownership is stable.** Work follows the applicable subset of [the role chain](workflow/ROLE-CHAIN.md), with cross-gate handoffs and independent QA. Unneeded stages can be deliberately skipped with reasons; required failures cannot be marked PASS.

## Specialist packs

Install a pack only when its skill applies. Each branch is a **self-contained source distribution** with a skill index and QA expectations, not another core application.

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

The **10 canonical roles** are deliberately separate from the **9 Spec Kit tools** and **116 optional specialists**.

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

## Proof & quality

The system distinguishes **process completion** from **verified correctness**:

| **Work type** | **Evidence required before PASS** |
| :--- | :--- |
| **Coding / integration** | Actual commands, logs, reproducible tests, scoped code diff and integration evidence. |
| **Web design / motion** | Live browser session, desktop and mobile screenshots, changed states, scroll checkpoints and visual review. |
| **Native mobile UI** | A running simulator/emulator, screenshots of changed screens, lifecycle and interaction checks. |
| **Video / 3D** | Actual viewed storyboard/frames, moving shots, decoded sound, timeline/captions and final export review; synthetic smoke is not film approval. |
| **Voice-over** | Comparable real auditions, independent listening, pronunciation/scene fit, usage permission/consent and owner approval. |
| **Release** | Independent QA, explicit authority, exact commit/artifact, rollout plan and rollback path. |

> [!NOTE]
> Every task response must state **(1) full plan YES/NO, (2) each part PASS/FAIL/BLOCKED/NOT_RUN, (3) why work stopped, and (4) what user support or next action remains.** See the [closeout contract](workflow/TASK-CLOSEOUT-CONTRACT.md). CI success alone is never proof for a test that was not run.

### Verify the core locally

```bash
python3 -m unittest discover -s scripts/tests -v
python3 scripts/validate-repo.py
python3 scripts/validate-skill-registry.py
python3 scripts/validate-core-links.py
python3 scripts/validate-readme-visuals.py
```

The [CI workflow](.github/workflows/ci.yml) runs core tests on pushes. Extra runtime smoke jobs (web, video, film and others) have separate triggers/dependencies; skipped jobs must not be described as passed.

## Repository map

```text
AGENTS.md               Core operating rules and permission boundaries
skills/                 10 canonical role skills
skills-it/.github/      9 Spec Kit integration tools
skills-index/           Active role/tool registry
workflow/               Routing, handoffs, Gate evidence and closeout contracts
templates/              Plans, task records and verification reports
packs/CATALOG.json      Pin and integrity inventory for 10 specialist branches
scripts/packs.py        Safe specialist installer and SHA verifier
packs/web               Pinned GetDesign reference workflow specialist
packs/ai-research       Pinned VoltAgent subagent profiles specialist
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

## Documentation

- **[AGENTS.md](AGENTS.md)** — read first; authorization, scope, core ownership and reporting requirements.
- **[Getting started](docs/GETTING-STARTED.md)** — supported repository/agent setup and practical commands.
- **[Design a playable 3D game](docs/game/PLAYABLE-3D-GAME-DESIGN.md)** — GDD, real mesh/cards, controls, HUD/VFX and real-player QA.
- **[GetDesign references](integrations/getdesign-md/README.md)** — select and verify DESIGN.md guidance without altering project-owned design decisions.
- **[VoltAgent subagents](integrations/voltagent/README.md)** — vetted source, delegated roles, checksum verification and safe installation.
- **[Master workflow](workflow/MASTER-WORKFLOW.md)** and **[role chain](workflow/ROLE-CHAIN.md)** — gate transitions and handoff evidence.
- **[Harness engineering contract](workflow/HARNESS-ENGINEERING.md)** and **[skill behavioral evaluation](workflow/SKILL-BEHAVIOR-EVALUATION.md)** — three-plane control/execution/evidence mapping, and how to prepare, run and independently review skill behavioral evals with `scripts/skill-evals.py` and the fail-closed preflight in `scripts/harness-policy.py`.
- **[Deep-work protocol](workflow/DEEP-WORK-PROTOCOL.md)** — recoverable multi-step work and checkpoints.
- **[UI screenshot contract](workflow/UI-RUN-SCREENSHOT-CONTRACT.md)** — required real web/mobile visual proof.
- **[README visual standard](workflow/README-VISUAL-STANDARD.md)** — the 37-table GFM system and arrow/callout rules across all 12 READMEs.
- **[Video production contract](workflow/VIDEO-PRODUCTION-CONTRACT.md)** — story, casting, animatic, picture lock, audio/video QA.
- **[Contribution guide](CONTRIBUTING.md)** and **[security policy](SECURITY.md)** — source integrity and responsible change management.

## Using the skills with different agents

The repository ships the canonical core instructions in Git and a [Claude plugin marketplace descriptor](.claude-plugin/marketplace.json). Codex, Cursor and other agent environments can also work from a clone by reading [AGENTS.md](AGENTS.md) and the selected installed skill. **Compatibility with any specific host's current plugin UX or a third-party runtime should be verified on that host.**

## License and boundaries

The **core repository** is [MIT licensed](LICENSE). External-source adaptations and separate utilities may have their **own upstream license, distribution limits and service terms**; inspect each specialist's `SOURCE.md` and the linked upstream project. No plugin install silently grants credentials, authorizes a deployment or guarantees an absolute protection against copying.

---

<p align="center"><strong>AI WORKFLOW</strong><br /><sub>Plan deliberately · Execute within scope · Verify before PASS</sub></p>
