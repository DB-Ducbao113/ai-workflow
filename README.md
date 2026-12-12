# Agent Company OS

**One orchestration core. Ten focused skill branches. Install only what your task needs.**

Agent Company OS routes an AI coding task through requirements, design, implementation, independent verification, and release decisions. The `main` branch contains the workflow, ten core roles, nine Spec Kit commands, templates, and validation tools. Specialized skills live in separate, independently versioned `packs/*` branches.

## Start in three commands

```bash
git clone https://github.com/DB-Ducbao113/agent-company-os.git
cd agent-company-os
python3 scripts/validate-skill-registry.py
```

Give an agent this instruction:

> Read `AGENTS.md` and follow `skills/orchestrator-intake/SKILL.md`. Use only the roles and installed specialist packs relevant to my task. My request is: [describe the task].

### Add a specialist pack

```bash
python3 scripts/packs.py list
python3 scripts/packs.py install 3d
python3 scripts/validate-skill-registry.py
```

The installer fetches the pinned branch, checks every file against its SHA-256 manifest, and registers the skills locally. It refuses conflicting files and invalid metadata. It never merges a pack into `main` or updates the remote repository.

## Choose a branch

| Branch | Scope | Skills |
| --- | --- | ---: |
| [`packs/dev`](https://github.com/DB-Ducbao113/agent-company-os/tree/packs/dev) | Graphify, Archify, Karpathy-inspired coding discipline and integrations | 4 |
| [`packs/3d`](https://github.com/DB-Ducbao113/ai-workflow/tree/packs/3d) | Characters, BlenderGIS real-terrain mapping, environments and 3D QA | 8 |
| [`packs/design-media`](https://github.com/DB-Ducbao113/agent-company-os/tree/packs/design-media) | Video direction, voice casting/TTS auditions, fframes motion and audio | 8 |
| [`packs/web`](https://github.com/DB-Ducbao113/ai-workflow/tree/packs/web) | Web, Scrolltide scroll animation, responsive design and accessibility | 10 |
| [`packs/mobile`](https://github.com/DB-Ducbao113/agent-company-os/tree/packs/mobile) | Flutter, iOS, mobile QA | 7 |
| [`packs/backend-data`](https://github.com/DB-Ducbao113/agent-company-os/tree/packs/backend-data) | Backend, data and API integrations | 4 |
| [`packs/cloud`](https://github.com/DB-Ducbao113/agent-company-os/tree/packs/cloud) | Cloud platforms, SRE | 5 |
| [`packs/security`](https://github.com/DB-Ducbao113/agent-company-os/tree/packs/security) | Source and application security | 3 |
| [`packs/ai-research`](https://github.com/DB-Ducbao113/agent-company-os/tree/packs/ai-research) | Scientific verification and AI engineering | 10 |
| [`packs/hackathon`](https://github.com/DB-Ducbao113/agent-company-os/tree/packs/hackathon) | Time-limited challenge delivery | 1 |

**60 domain specialists** are distributed across these branches. Every skill has exactly one domain owner. The `packs/CATALOG.json` file pins the reviewed commits. Pack branches are source distributions, not independent Agent Company OS applications.

**Required UI verification:** all designed or changed web interfaces must be run and reviewed via desktop/mobile browser screenshots; all native mobile interfaces must be run on simulator/emulator and visually reviewed. A Gate 3/5/7 report is rejected without the evidence bundle specified in [UI run and screenshot contract](workflow/UI-RUN-SCREENSHOT-CONTRACT.md). Structural checks do not replace an independent view of the captured images.

Install `web` for the Scrolltide AI Studio patterns and browser screenshot helper. The nine original full-source Scrolltide project prompts are separately licensed and **not redistributed** as skill templates; use the pinned upstream source privately under its terms. Install `3d` for the BlenderGIS integration skill; this does not itself install the separate GPL-3.0 Blender add-on.

Archify is available through `python3 scripts/packs.py install dev`. Its rendering CLI is a separate pinned Apache-2.0 upstream runtime; read the installed `skills-it/skills/archify/SKILL.md` for the verified bootstrap procedure and Node.js prerequisites.

Use `python3 scripts/packs.py install design-media` for `direct-video` and `fframes-video` (Rust/FFmpeg video production). Use `python3 scripts/packs.py install dev` for `karpathy-guidelines` (minimal, surgical, verified coding changes). Both are adaptations with pinned upstream references; toolchains and host activation are separate from skill installation.

**Film directing:** install design-media for shot-director, storyboard-animatic, director-performance and film-postproduction, alongside direct-video/fframes. Install 3d to use blender-previs-storyboard with a locally tested Blender runtime. ANVEAI audio/animatic dependencies and DenisHumen planned editing/color/sound engines are not bundled or claimed working.

**Mandatory closeout report:** every task answer reports (1) plan complete YES/NO; (2) PASS/FAIL/BLOCKED/NOT_RUN per part; (3) exact reason for stopping; (4) user support or next action. See [Task Closeout Contract](workflow/TASK-CLOSEOUT-CONTRACT.md), [template](templates/TASK-FINAL-REPORT.template.md) and validation tool.

**Full video workflow:** install the `design-media` pack for `video-production-pipeline`, a 11-stage process from brief/story/shot list/animatic through capture/animation, picture lock, audio, color, captions and delivery QA. Its small Python+Pillow+FFmpeg reference outputs an original 6-second video and machine-verifiable evidence; it is **not** a complete NLE, sound studio or approval of a user film. See [Video Production Contract](workflow/VIDEO-PRODUCTION-CONTRACT.md).

**Voice direction and auditions:** install `design-media` for `voice-casting-direction`. The documented voice shortlist covers FPT regional Vietnamese voices, Azure/Google `vi-VN` voices and English-oriented alternatives. Run recorded A/B auditions for every narrator/character, then independently listen for Vietnamese tones, technical-word pronunciation, phrasing, warmth and emotional delivery. The project voice gate is BLOCKED until actual rights/consent and user approval are recorded; an audio waveform or automatic score is not a creative endorsement. See [Video Production Contract](workflow/VIDEO-PRODUCTION-CONTRACT.md).

## Core responsibilities

| Role | Responsibility |
| --- | --- |
| Orchestrator | Intake, scope, assignment, progress and recovery |
| Business Analyst | Requirements and acceptance criteria |
| Architect | Architecture, interfaces and decision records |
| UI/UX | Interaction and design review |
| Security | Threat analysis and data protection |
| Developer | Implementation and verification |
| Code Review | Independent code review |
| Integration | Contract and end-to-end integration |
| QA | Traceable test evidence |
| Release | Rollout, monitoring and rollback |

The Orchestrator selects only the required stages. A completed test, an agent message, or a build passing does not establish readiness for untested work. Publication requires authorization.

## Repository layout

```text
AGENTS.md               Entry policy for agents
skills/                 10 core role instructions
skills-it/.github/      9 Spec Kit command skills
skills-it/.specify/     Spec Kit templates and workflow support
workflow/               Canonical gates, routing and handoffs
templates/              Reusable task and evidence formats
skills-index/            Active skill registry
packs/CATALOG.json      Domain packs, pinned Git revisions, skill ownership
scripts/packs.py        Install a selected pack safely
scripts/               Core verification utilities
docs/                   Usage and policies
```

## Installation options

**Claude Code:** From the Claude Code plugin interface, use `/plugin marketplace add DB-Ducbao113/agent-company-os`, then `/plugin install agent-company-os@agent-company-os` for the core plugin. Specialist packs installed locally are additional source skills; reload or re-register the local plugin catalog in the host if needed.

**Codex, Cursor or another coding agent:** Clone the repository and instruct the agent to read `AGENTS.md`. To use a domain, install that pack and point your agent at its installed `SKILL.md` files.

**Chat without filesystem access:** Provide `AGENTS.md`, the relevant core skill and any specialist skill files as attachments or accessible links. The chat cannot execute local validation commands unless connected to a capable tool.

See [Getting started](docs/GETTING-STARTED.md), [Workflow](workflow/MASTER-WORKFLOW.md), [Security](SECURITY.md) and [Contributing](CONTRIBUTING.md).

## Maintenance policy

Update specialized material on its owning `packs/*` branch. Review the remote commit and advance its pin in `packs/CATALOG.json` when publishing a new core version. Keep `main` focused on orchestration, shared contracts, tooling and navigation. Historical demos and obsolete copies are available in prior Git revisions, not in the active core.

MIT licensed; see [LICENSE](LICENSE).
