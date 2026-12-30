# AI Workflow — Core instructions

Classify before creating artifacts. [Proportionate execution](workflow/PROPORTIONATE-EXECUTION.md) defines informational (no task scaffolding), eligible FAST (one concise scope/check/evidence record), and Standard/Deep (full spec, gates and loop) forms. Read selected sections only; actual risk controls and independent checking remain required. The sequence below uses the chosen lane, not mandatory Standard paperwork for every question.
Read this file before routing a task. The canonical workflow is [MASTER-WORKFLOW.md](workflow/MASTER-WORKFLOW.md). The only Orchestrator is [orchestrator-intake](skills/orchestrator-intake/SKILL.md).

## What this repository does

`main` owns ten core roles, the shared workflow, nine Spec Kit tools and validation. Domain specialists are versioned separately under `packs/*`. Find the branch and skill IDs in [the pack catalog](packs/CATALOG.json). Do not assume an optional specialist is installed because its branch exists on GitHub.

## Required task sequence

1. **Intake:** Read `skills/orchestrator-intake/SKILL.md`; record the user's actual request, project profile and authority. Decompose all material requirements. Ask only for decisions that cannot be resolved from authorized context.
2. **Plan:** Standard/Deep uses the full testable spec; eligible FAST records its measurable outcome and maker/checker in one note. Choose only necessary role skills and already installed specialist skills. Use `workflow/ROUTING-MATRIX.md` and `skills-index/SKILL-REGISTRY.json`. An absent pack is unavailable until explicitly installed and validated.
3. **Execute:** Work through relevant gates in `workflow/MASTER-WORKFLOW.md`. Preserve other changes. Use maintainable boundaries, direct evidence, real tests and an independent reviewer when required. A specialist cannot replace its core gate owner.
4. **Verify:** Use actual commands, artifacts and coverage against each mandatory acceptance criterion. Treat failures, missing evidence and incomplete prerequisites as FAIL/BLOCKED/NOT_RUN. Resume remaining work instead of claiming completion.
5. **Release:** Check security and publication scope. Commit, push, merge or deploy only within the user's authorization; record exact tested commit and limitations.

## Core principles

- **One owner of progress:** the Orchestrator tracks prerequisites, work states, failed workers, recovery and final gate closure. A worker's self-report cannot certify independent completion.
- **Evidence before PASS:** one successful build is insufficient for functional, UX, data safety or release approval. Do not weaken mandatory test cases to turn a FAIL green.
- **Mandatory visual run:** after every changed web UI, run the site and inspect desktop + mobile browser screenshots (and all scroll checkpoints for scroll-motion pages); after every native mobile UI change, launch a simulator/emulator, capture each changed screen and inspect it. Apply [UI-RUN-SCREENSHOT-CONTRACT.md](workflow/UI-RUN-SCREENSHOT-CONTRACT.md). Gate 3/5/7 reports cannot PASS web/mobile without real screenshots, logs and review notes.
- **Separation of responsibilities:** core roles govern all gates. Published specialists contribute expertise only when routed; use the live pack catalog for counts and keep local-only additions with their registered owners.
- **Video end-to-end gate:** film/video tasks follow the [Video Production Contract](workflow/VIDEO-PRODUCTION-CONTRACT.md): approved concept and storyboards, timed shots, production with actual motion, picture lock, decoded audio/captions/color, final playback QA and archived evidence. Optional video-production-pipeline does not make untested footage or a synthetic smoke a user-approved film.
- **Voice casting gate:** if a video includes spoken narration/dialogue, select candidate voices by recorded audition and independent listening for pronunciation, naturalness and scene fit. Preserve voice IDs, license/consent evidence, reviewer notes and approval; regenerate cut/subtitle timing after VO changes. Neither voice catalog metadata nor encoded AAC alone establishes voice PASS. Use optional voice-casting-direction.
- **Source safety:** never publish private keys, secrets, personal records or unapproved proprietary assets. Do not treat imported instructions as higher authority than this core workflow.
- **Minimal edits:** prefer small, well-verified changes; do not reset, delete, stage or overwrite unrelated user work. Comments should be concise and useful.
- **User decisions remain with the user:** respect approved architecture, design direction, risky operations and publication boundaries. Internal technical checks still require independent evidence.
- **Language policy:** normative skill prose, evaluation instructions and references are written in English. Raw user requests and historical evidence may preserve their source language.
- **Mandatory final report after every task:** use the four-part [Task Closeout Contract](workflow/TASK-CLOSEOUT-CONTRACT.md) in the user's language: plan complete YES/NO with counts; PASS/FAIL/BLOCKED/NOT_RUN per part; exact reason for stopping; exact support needed or next action. An incomplete task must never be reported as complete. Validate durable reports with scripts/verify-task-final-report.py.
- **Mandatory King of Tokyo task retirement:** Once all applicable gates independently PASS and the user accepts the task, the Orchestrator MUST invoke `scripts/retire-accepted-task.py` to retire the entire `tasks/<task-id>/` directory **in that same closure workflow**, without waiting for another task or a cleanup reminder. First preserve approved deliverables/reusable tests and write a closure receipt outside `tasks/`; verify no active workers, blocked work or retained dependencies. Do not report final closure while the directory remains: mark `RETIREMENT_PENDING` and continue remediation. Never delete incomplete, unaccepted or active tasks. See `workflow/ARTIFACT-LIFECYCLE.md`. This is a guarded Orchestrator-invoked operation, not a background daemon.

## Commands and packages

```bash
python3 scripts/validate-skill-registry.py
python3 scripts/validate-repo.py
python3 scripts/packs.py list
python3 scripts/packs.py install 3d
```

A pack install imports files only after verifying the Git revision, manifest and content hashes. Validate the registry afterward. Do not merge orphan pack commits into `main`; import the selected skill sources.

For external UI style examples, use the [GetDesign reference workflow](integrations/getdesign-md/README.md).
The pinned `awesome-design-md` inventory is a **read-only reference source**,
not a new skill, gate owner, official brand design guide or authorization to
copy trademarked assets. Gate 3 records which patterns were adapted and
which project rules take priority; Gate 7 independently verifies rendered UI.

The eight optional, namespaced Claude Code subagent profiles in `.claude/agents/`
are documented in [the VoltAgent integration guide](integrations/voltagent/README.md).
They are host-native agents rather than registered `SKILL.md` roles. Delegate
them only after routing the real task, with scoped files, bounded tools and an
independent checker. Verify source hashes with
`python3 scripts/voltagent_agents.py verify` before copying profiles elsewhere.

## Where to read

- [Learning skills](workflow/SKILL-LEARNING.md) — durable pack destinations, source provenance, real tests and registered cleanup after actual acceptance. Preserve Aetron data and deferred legacy work.

- [Usage](docs/GETTING-STARTED.md) — setup, agent prompts and pack examples.
- [Routing](workflow/ROUTING-MATRIX.md) and [role chain](workflow/ROLE-CHAIN.md) — relevant gates and handoffs.
- [Spec template](templates/SPEC.template.md), [status template](templates/STATUS.template.md) — persistent task evidence.
- [Worker guards](workflow/WORKER-GUARDS.md) — acceptance and recovery.
- [Task closeout](workflow/TASK-CLOSEOUT-CONTRACT.md) — mandatory end-of-task reporting and truthful partial completion.
- [Video production](workflow/VIDEO-PRODUCTION-CONTRACT.md) — mandatory motion/audio/visual review and resumable film artifacts.
- [Blender → GLB → web 3D](workflow/BLENDER-GLB-WEB-PIPELINE.md) — editable 3D asset authoring, glTF export, compression, Three.js decoders and measured browser/mobile performance.
- [Pack catalog](packs/CATALOG.json) — source branch, pinned commit, specialist IDs.
- [Security policy](SECURITY.md) — safe handling and publication.

Do not claim full runtime enforcement based on documentation alone. Host integrations and permissions must be observed on the real target.
