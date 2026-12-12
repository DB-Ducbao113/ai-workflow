# agent-skills-design-media — source-only skill branch

**Purpose:** Video scripts, shot direction, storyboards, frame-based code animation, real 2D imagery, sound and edit review.

## Included skills

- [`direct-video`](skills-it/skills/direct-video/SKILL.md) — owner `ui-ux-design`, Gate 3
- [`fframes-video`](skills-it/skills/fframes-video/SKILL.md) — owner `ui-ux-design`, Gate 3: programmable Rust/SVG video and audio production

Start with `direct-video` for narrative and shot approval; route to `fframes-video` only when the project needs frame-accurate code-rendered video. Fframes requires a separately installed Rust/Cargo and FFmpeg toolchain; the pack provides verified source guidance and five MIT-licensed upstream references, not the complete runtime. See [source provenance](skills-it/skills/fframes-video/references/SOURCE.md). Core test cases and release gates are mandatory despite differing upstream shortcuts.

These are source snapshots for Agent Company OS, not a separate
Orchestrator or a QA-approved release. Publishing a Git branch does
not establish production readiness.

Import into a compatible core checkout, preserving original skill
IDs, owners and Gates. Verify the assembled registry, policy links,
scripts and tests. Relative links to core AGENTS.md / workflow can
be unresolved here by design. `pack.json` pins each exported file's
SHA-256 hash. The core remains the only workflow authority. A Git
branch is not an automatically loaded skill module.
