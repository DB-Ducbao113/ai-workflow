# agent-skills-3d — source-only skill branch

**Purpose:** 3D geometry, environments, characters, rigging, cinematics and independent scene QA.

## Included skills

- [`3d-reconstruction-specialist`](skills-it/skills/3d-reconstruction-specialist/SKILL.md) — owner `developer`, Gate 5
- [`3d-environment-artist`](skills-it/skills/3d-environment-artist/SKILL.md) — owner `developer`, Gate 5
- [`3d-cinematic-production`](skills-it/skills/3d-cinematic-production/SKILL.md) — owner `developer`, Gate 5
- [`3d-character-artist`](skills-it/skills/3d-character-artist/SKILL.md) — owner `developer`, Gate 5
- [`3d-character-rigger`](skills-it/skills/3d-character-rigger/SKILL.md) — owner `developer`, Gate 5
- [`3d-scene-qa`](skills-it/skills/3d-scene-qa/SKILL.md) — owner `qa-tester`, Gate 7

These are source snapshots for Agent Company OS, not a separate
Orchestrator or a QA-approved release. Publishing a Git branch does
not establish production readiness.

Import into a compatible core checkout, preserving original skill
IDs, owners and Gates. Verify the assembled registry, policy links,
scripts and tests. Relative links to core AGENTS.md / workflow can
be unresolved here by design. `pack.json` pins each exported file's
SHA-256 hash. The core remains the only workflow authority. A Git
branch is not an automatically loaded skill module.

## Real-world geospatial scenes

- [BlenderGIS geospatial](skills-it/skills/blendergis-geospatial/SKILL.md) — `developer`, Gate 5. Pinned GPLv3 Blender add-on integration for OSM, Shapefile, DEM/GeoTIFF and georeferenced terrain. The actual external add-on is not embedded in this source-only pack; host installation, optional dependencies and each importer must be tested separately.

## Cinematic previsualization

- [Blender Previs & Storyboard](skills-it/skills/blender-previs-storyboard/SKILL.md): pinned MIT Scenario `bx_previs.py` helper to build real camera shots, proxy characters, Workbench renders, contact sheets and editable Blender projects. Run `blender -b --python skills-it/skills/blender-previs-storyboard/scripts/smoke_previs.py -- --out /absolute/path` before claiming a compatible Blender runtime.
