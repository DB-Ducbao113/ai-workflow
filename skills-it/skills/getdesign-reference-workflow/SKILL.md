---
name: getdesign-reference-workflow
description: Use source-pinned GetDesign DESIGN.md references for web UI research, design systems, typography, colors, layout, motion guidance and verified design-to-code handoff under the existing UI/UX gate.
---

# GetDesign Reference Workflow

> Agent Company OS unified policy: this is a specialist owned by `ui-ux-design` (Gate 3). The root Orchestrator retains all authority. Follow the core project's `AGENTS.md`, `workflow/UNIFIED-SKILLS.md` and required visual QA.

## Pinned source and tool

- Read [the integration guide](references/README.md) and [the 134-item hash catalog](references/catalog.json). Source: VoltAgent/awesome-design-md at `f263c872e7ca1d41581cfee762df0017ce9018cc`, MIT; analyses are third-party research, not official brand specifications.
- The self-contained importer is [getdesign_reference.py](scripts/getdesign_reference.py); it verifies a separately cloned upstream checkout, rejects unexpected revisions and altered hashes, and imports selected references only.
- From a compatible repository after installing the web pack: `python3 skills-it/skills/getdesign-reference-workflow/scripts/getdesign_reference.py list`. See the guide for `verify`, `inspect` and `import --dry-run`.
- Do not execute unreviewed upstream scripts, copy brand art, overwrite project `DESIGN.md`, assume the catalog reflects current production CSS, or claim the hosted GetDesign MCP is authenticated.

## Gate handoffs

1. Gate 0 records requested visual reference, project constraints and rights.
2. Gate 3 chooses a reviewed style and translates only relevant patterns into original project design tokens and component requirements.
3. Developer implements in the approved stack after scope authorization.
4. Independent QA opens the running interface, verifies interactions, accessibility and real screenshots on required viewports. Mark missing evidence NOT_RUN/BLOCKED.

This skill is source guidance and offline tooling; it does not install an external MCP or claim an approved design.
