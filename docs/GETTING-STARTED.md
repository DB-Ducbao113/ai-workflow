# Getting started with AI Workflow

## 1. Install the core

```bash
git clone https://github.com/DB-Ducbao113/ai-workflow.git
cd ai-workflow
python3 scripts/validate-skill-registry.py
```

This installs no specialist pack by default. The core includes ten role skills and the nine Spec Kit command skills.

## 2. Start a task

In your coding agent, use:

> Read `AGENTS.md`, then `skills/orchestrator-intake/SKILL.md`. Review the actual project and route my task through only the required gates. Preserve uncommitted work. My request: improve the settings screen without modifying authentication.

The Orchestrator loads additional core roles when the task requires them. Keep the target project's own source and evidence separate from this framework repository.

## 3. Select a pack

```bash
python3 scripts/packs.py list
python3 scripts/packs.py install web
python3 scripts/validate-skill-registry.py
```

For a 3D cinematic sequence, install `3d`. For video scripts, sound and illustrated narration, install `design-media` as well. For a web product, select `web`, and add `security` only if its specific expertise is needed. The pack manager verifies the exact commit in `packs/CATALOG.json` and checks each file's SHA-256 before copying it.

For playable games, install `game` for GDD, core rules, balance, real-time 3D card/material construction, Three.js, camera input, compact game HUD, event/VFX reactions and independent manual playtests. Add `3d` only when you need asset/character modeling or rigging and `web` only when frontend integration actually requires it. Follow the [playable 3D game design workflow](game/PLAYABLE-3D-GAME-DESIGN.md). A source pack is not a substitute for an installed engine or a real match played on target devices. Each research reference is pinned, license-preserved and never executes an upstream installer.

For a scroll-driven website, use `python3 scripts/packs.py install web`. The `scrolltide-ai-studio` specialist includes MIT-licensed animation patterns and the `scrollshot.mjs` Chromium/Playwright capture tool. The nine complete website references stay in the pinned upstream checkout for authorized private use under separate no-redistribution terms; they are not copied to the public skill pack.

For design research, the optional
[`GetDesign workflow`](../integrations/getdesign-md/README.md) provides
a pinned, read-only inventory of 134 public `DESIGN.md` analyses from
VoltAgent's `awesome-design-md`. Run `python3 scripts/getdesign_reference.py list`
to discover sources and use the guide's `verify` / `inspect` / `import`
commands with a separately cloned, pinned upstream revision. Imported
references live under `design-references/`; they never overwrite the
project's own `DESIGN.md`. The hosted getdesign.md MCP requires a separate
user sign-in and is not enabled automatically.

For a pack-scoped installation, select `web` to install
`getdesign-reference-workflow`. Its self-contained CLI lives at
`skills-it/skills/getdesign-reference-workflow/scripts/getdesign_reference.py`,
so a consumer checkout does not depend on legacy root integration scripts.

For georeferenced terrain, use `python3 scripts/packs.py install 3d` and its `blendergis-geospatial` skill. BlenderGIS is a separate GPLv3 add-on requiring a compatible installed Blender and any necessary optional geospatial Python dependencies; a successful source-pack install does not verify live GIS import functions.

**Mandatory design loop**: a web UI must actually run, be captured at desktop and mobile browser sizes and be visually reviewed; a native mobile UI must actually run in a simulator/emulator, with screenshots of each changed screen. For scroll-linked animation, check scroll positions 0/25/50/75/100 on both viewports. Use `workflow/UI-RUN-SCREENSHOT-CONTRACT.md` and `scripts/verify-ui-evidence.py` to prepare a report. Missing runtime, image or visual review evidence blocks Gate 3/5/7, even when unit tests pass.

For video production with timecoded SVG/Rust motion and real 2D assets, install `design-media` to use `direct-video` for story direction and `fframes-video` for code-rendered frames and audio. The official fframes engine requires an independently provisioned Rust/Cargo and FFmpeg toolchain. The skill references are pinned to an audited upstream Git revision; installing a pack does not install or compile fframes.

For software changes, install `dev` to use `karpathy-guidelines` alongside Graphify and Archify. This skill applies minimal-change coding practices under the canonical Developer, Code Review and QA gates; it does not disable tests or override scope decisions. It is a community adaptation of Andrej Karpathy's public coding observations, not an official skill by Karpathy.

For a source-backed interactive architecture map, install `dev`:

```bash
python3 scripts/packs.py install dev
python3 scripts/validate-skill-registry.py
python3 skills-it/skills/archify/scripts/bootstrap_archify.py --destination /absolute/cache/archify
```

`graphify-codebase` provides a persistent symbol/dependency graph. `archify` authors interactive diagrams and architecture explanations. Archify's renderer requires Node.js 18+ and an upstream source checkout. The bootstrap pins and checks the source before use; it does not automatically install Node or execute downloaded code. See `skills-it/skills/archify/references/upstream.md` after installing `dev`.

**Install location:** `skills-it/skills/<skill-id>/SKILL.md`. The active registry and local plugin skill list are updated to include the installed skill. Newly installed skills require your host to reload or re-discover them. Running the command does not automatically install or activate tools in a separate ChatGPT or Claude account.

**Uncommitted files:** local pack installation modifies the registry and plugin configuration. Keep installed domain sources out of a clean core commit. For shared deployments, create a dedicated checkout for the desired pack combination.

**Conflicts:** the installer refuses files that differ from the pinned published source. It does not reset or silently overwrite them. When upstream branch commits change, the catalog pin must first be reviewed and updated in a core version.

## 4. Use as a Claude Code plugin

From Claude Code:

```text
/plugin marketplace add DB-Ducbao113/ai-workflow
/plugin install ai-workflow@ai-workflow
```

This installs the core plugin published on `main`. The earlier repository name was `agent-company-os`; installations using that older Claude marketplace/plugin ID may require reconfiguration under the new `ai-workflow` identity. Core role and specialist skill IDs remain unchanged. Optional pack specialists require separate installation and host re-discovery. The GitHub skill branches are source snapshots, so using them requires a compatible core workflow.

### Selected VoltAgent subagents

AI Workflow keeps eight adapted Claude Code subagent profiles under
`.claude/agents/`. These are **subagents, not additional registered skills**,
and they remain subordinate to the canonical `orchestrator-intake`. They can
be used directly by Claude Code when opened in this repository. For a different
project, verify and copy only the needed profiles:

```bash
python3 scripts/voltagent_agents.py verify
python3 scripts/voltagent_agents.py list
python3 scripts/voltagent_agents.py install --target /path/to/project --agents context-manager security-auditor --dry-run
python3 scripts/voltagent_agents.py install --target /path/to/project --agents context-manager security-auditor
```

The installer does not execute upstream commands or overwrite modified
profiles. Read-only agents cannot edit; `test-automator` and `flutter-expert`
have edit/test tools but must receive an authorized file-level assignment.
These profiles are source-pinned adaptations, not a full import of 161+ upstream
agents. See [source inventory and limitations](../integrations/voltagent/README.md).
The pack-scoped entry is `voltagent-subagent-profiles` in `packs/ai-research`.
Installing that pack adds one specialist with eight vendored profile templates
and its own verified installation script; profiles are installed to a
target project's `.claude/agents/` only after explicitly selecting them.
The canonical GitHub repository, plugin ID and install URL are all
`DB-Ducbao113/ai-workflow` / `ai-workflow`.

## 5. Verify a task

Use the actual gates the Orchestrator selected. The repository includes validators for specs, gate reports, worker evidence and skill metadata:

```bash
python3 scripts/validate-repo.py
python3 scripts/validate-skill-registry.py
python3 scripts/verify-spec.py --help
python3 scripts/verify-gate.py --help
```

A correct file structure does not substitute for independent functional, visual, security and integration tests of the actual application. Approval for a design decision does not certify the associated implementation.

## 6. Maintain or contribute

For new learning sources, follow the [skill learning workflow](../workflow/SKILL-LEARNING.md) and [learning receipt](../templates/SKILL-LEARNING-RECEIPT.template.md). Separate curated pack sources from registered research/QA scratch and clean only after actual task acceptance and the next-task transition.

Develop new domain skill content in its own `packs/<domain>` branch. The branches are separate source histories and must **not** be merged directly into the core. Include `SKILL.md`, optional references/tests and the refreshed `pack.json`. Review, pin and validate the new branch revision in `packs/CATALOG.json`. Only core orchestration, shared policy, templates, and installation logic belong on `main`.

Run the repository checks before proposing changes and retain exact file and commit evidence.

## Film directing and truthful closeout

Install `design-media` for film shot grammar, storyboard/animatic guidance, actor performance direction and postproduction QA; install `3d` for an executable Blender 3D previs helper. Source-only guidance is not a fully provisioned video/voice/color runtime; review each external dependency before claiming a functional PASS.

Every completed, partially completed or blocked task requires four explicit statements: full plan YES/NO; per-item PASS/FAIL/BLOCKED/NOT_RUN and evidence; the exact reason work stopped; and user action or next executable step. See `workflow/TASK-CLOSEOUT-CONTRACT.md` and `templates/TASK-FINAL-REPORT.template.md`. Validate durable reports with `python3 scripts/verify-task-final-report.py report.md`.

## Complete video workflow (source-only skill)

After `python3 scripts/packs.py install design-media`, read the installed `skills-it/skills/video-production-pipeline/SKILL.md`. Use the brief/story/shotlist/boards/animatic/source/version/edit/picture-lock/sound/color/captions/delivery gates in `workflow/VIDEO-PRODUCTION-CONTRACT.md`. The optional demo CLI requires Pillow, FFmpeg (libx264/AAC) and ffprobe. Run the original 3-shot smoke only as technical evidence, not user movie acceptance. For actual films play and inspect the complete export with sound and collect timecoded review notes and real user approval.

## Voice casting for narrated film

Install `design-media` and read `skills-it/skills/voice-casting-direction/SKILL.md`. It includes a source-cited voice catalog, fixed 20–40-second Vietnamese audition text, role/voice selection and license/consent gate, and the standard-library `scripts/voice_cast.py` verifier. Use `init` to create an unapproved A/B audition plan, `lint` for schema/catalog checks, `verify` for strict WAV/audio checksum, listened scorecard and user authorization evidence. Synthesizing a voice or passing PCM checks does not make it natural or permitted for commercial video. Actual voice production requires an authorized provider or contracted voice actor, replay and independent QA, and reconforming subtitles/timing after any voice or script change.
