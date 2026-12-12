# Scenario Blender previs source provenance

- Project: https://github.com/scenario-labs/skills
- Upstream path: `skills/dcc/blender/scenario-blender-previs-storyboard`
- Reviewed Git SHA: `a0dcdb3e8fddec61804d28351c930729b98ea398`
- License: MIT; `upstream-LICENSE.txt`.
- Preserved script `scripts/bx_previs.py` SHA-256: `8fdbcfb77f42bbfaac403bff5a163d0a7f741e2813c671172c5f068f607572ad`.
- Complete upstream skill and technical documents: `references/upstream-SKILL.md`, `procedures.md`, `critique.md`, `expert-notes.md`, `sources.md`.

The source mentions several additional Scenario sibling skills and a Scenario MCP function. Those are **not** automatically installed or invoked by Agent Company OS; the packed helper is usable directly from Blender Python with built-in dependencies. The original author reports tests on Blender 5.2.1; a separate smoke must prove each necessary capability on the actual installed Blender version. Runtime test evidence is specific to tested functions, not all 1,419 lines.
