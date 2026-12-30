# AI-assisted 3D asset production: research and integration decision

Research date: 2026-12-27. Status: researched; external integrations and end-to-end asset production NOT_RUN.

## Current production default and historical research

The workspace's later [free-only integration policy](3D-INTEGRATION-SETUP.md)
supersedes the paid-provider recommendation below. Use local Blender modeling,
rigging and animation, then offline GLB/Khronos checks. The provider comparisons
and proof-of-concept below are historical research for a separately authorized
future paid experiment, not permission to submit paid jobs or request credentials.

### Historical paid-provider proposal (inactive)

Reference art (with rights and front/side/back references) -> Tripo v3 or Meshy generation -> preserve source mesh -> Blender cleanup/retopology/UV/baking -> rig compatibility check -> auto-rig where compatible, manual rig where not -> idle/attack/hit/victory animations -> Blender editable master -> glTF/GLB export -> existing `BLENDER-GLB-WEB-PIPELINE.md` structural/runtime/mobile QA.

Keep Three.js as the King of Tokyo runtime. Unity is optional only for projects already using Unity. Do not install both engines to produce a web asset.

## Candidate tools and evidence

| Tool | Role | Decision / limitation | Source |
| --- | --- | --- | --- |
| ahujasid/mcp-for-blender | AI-controlled Blender scene and Python operations | Preferred experimental MCP bridge; community GPL-3.0 project, not official Blender. Audit execution privileges before connecting. | https://github.com/ahujasid/mcp-for-blender |
| Tripo v3 | image/multiview/text-to-model, mesh processing, rig-check, rig, retarget | Primary API candidate for nonhuman creatures; test each anatomy; API credentials and paid tasks required. Its `mesh/decimate` endpoint is labelled retopology but does not by itself prove animation-ready edge loops. | https://developers.tripo3d.ai/en/docs/introduction ; https://developers.tripo3d.com/en/models/rig |
| Meshy | image-to-3D, rigging, animation | Alternative; API rigging has explicit humanoid/quadruped limits, while web-app Smart Rig describes wider support. Verify chosen endpoint and model type, not merely product marketing. | https://docs.meshy.ai/en/api/rigging ; https://docs.meshy.ai/en/api/animation ; https://docs.meshy.ai/en/webapp/guides/3d-model/rigging |
| Blender Rigify | Procedural armature generation from metarigs | Good fallback for compatible bodies; requires correct bone placement and skin-weight validation. | https://docs.blender.org/manual/en/latest/addons/rigify/index.html |
| alros/blender-retopology | QuadriFlow-based retopology extension | Candidate for Blender 5.3; review output edge flow, UV and deformation. | https://github.com/alros/blender-retopology |
| CurioMesh | Retopo and game asset cleanup | Candidate only after compatibility verification: README lists Blender 3.6–5.2, while local Blender was 5.3. | https://github.com/CurioCrafter/CurioMesh |
| Microsoft TRELLIS.2 | Open-source image-to-3D generator | Research alternative; official repo requires Linux/NVIDIA CUDA and at least 24 GB GPU VRAM, not a native Mac-first production route. | https://github.com/microsoft/TRELLIS.2 |

## Orchestration and gates

Load only relevant skills: `orchestrator-intake` for routing; `game-3d-asset-production` for geometry/rig evidence; `game-threejs-runtime` for browser integration; `game-performance-gate` for device profiling. Resolve pack availability before using a specialist. Use Blender's local Python API for deterministic edits even if MCP is unavailable.

1. **Intake:** record reference images, license, intended screen size, animation actions, expected silhouette, and target device. No copyrighted character asset may be assumed licensed for redistribution.
2. **Generation:** select one API per test asset, retain input, task ID, model version, raw mesh and textures. Never put API keys into Git.
3. **Geometry gate:** verify closed/intentional open surfaces, normals, UVs, distinct front/side/back, usable joints, triangle count and deformation loops. Preserve original before remesh/decimate.
4. **Rig gate:** call rig-check where available; validate skeleton hierarchy, bind pose, weight deformation, tails/wings and accessory attachments. Failed auto-rig routes to Blender manual/custom rig.
5. **Animation gate:** confirm named clips (`Idle`, `Attack`, `Hit`, `Victory`) play and loop appropriately; inspect extreme poses and foot sliding. Retargeting alone does not prove correct animation.
6. **Delivery:** editable `.blend`, source metadata, exported `.glb`, structural QA manifest, browser playback, desktop/mobile timing and licensing record. Follow the existing GLB pipeline.

## First proof-of-concept acceptance

Use one original or licensed nonhuman creature with a tail or unusual limbs. Run one generator, import into Blender 5.3, validate or repair topology, rig, produce four animation clips, export GLB and play all clips in Three.js. Record failures and cost per task. Compare against a manual Blender fallback. Do not claim automated end-to-end PASS until this actual test completes.

## Current status

Research: PASS (source-backed candidates). Local Blender 5.3 command availability: previously verified. Blender MCP connectivity: NOT_RUN. Tripo/Meshy authentication and paid generation: NOT_RUN. Auto-retopo/rig/animation: NOT_RUN. Browser and mobile acceptance: NOT_RUN.
