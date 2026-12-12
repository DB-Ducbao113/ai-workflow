# agent-skills-dev — specialist source pack

Purpose: codebase navigation, architecture visualization, minimal-change software discipline and developer-platform integrations.

## Included skills

- [Graphify](skills-it/skills/graphify-codebase/SKILL.md): persistent code knowledge graph; Architect Gate 2.
- [Archify](skills-it/skills/archify/SKILL.md): evidence-based interactive architecture diagrams, diagnosis and export; Architect Gate 2.
- [Karpathy guidelines](skills-it/skills/karpathy-guidelines/SKILL.md): minimal, targeted, verifiable coding changes; Developer Gate 5.
- [Meta developer platform](skills-it/skills/meta-developer-platform/SKILL.md): Meta API integration; Integration Gate 6.

Archify requires a pinned upstream runtime, Node.js 18+ and the locally invoked bootstrap script. The full rendering engine is not embedded in this small pack. See [upstream provenance](skills-it/skills/archify/references/upstream.md).

This is a source-only specialist pack, not an independent Agent Company OS installation or a QA-certified release. Integrate with the compatible core on `main`; the Orchestrator and existing gate owners remain authoritative. `pack.json` fixes every file's SHA-256 for the core installer.
