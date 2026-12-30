# Blender → GLB → optimized web 3D pipeline

## Scope and ownership

Use this contract when a project requires editable 3D geometry, character rigs, animations, or complex props delivered to Three.js. `orchestrator-intake` routes the task; the Developer owns implementation, `game-3d-asset-production` owns asset evidence, `game-threejs-runtime` owns integration, and QA verifies actual devices. The optional game pack must be installed before treating its specialist skills as available. Do not equate a Three.js textured plane with a volumetric model.

## Source-backed upstream research (checked 2026-12-26)

| Upstream | Why study it | License observed | Repository |
| --- | --- | --- | --- |
| KhronosGroup/glTF-Blender-IO | Blender glTF 2.0 export, material and animation compatibility | Apache-2.0 | https://github.com/KhronosGroup/glTF-Blender-IO |
| donmccurdy/glTF-Transform | inspect, dedup, prune, resize, texture conversion, mesh compression | MIT | https://github.com/donmccurdy/glTF-Transform |
| zeux/meshoptimizer | mesh optimization, meshopt compression, geometry simplification | MIT | https://github.com/zeux/meshoptimizer |
| google/draco | alternative geometry compression with decoder costs | Apache-2.0 | https://github.com/google/draco |
| mrdoob/three.js | GLTFLoader, MeshoptDecoder, DRACOLoader, KTX2Loader and runtime profiling | MIT | https://github.com/mrdoob/three.js |
| pmndrs/gltfjsx | optional React Three Fiber component generation; not required for vanilla Three.js | MIT | https://github.com/pmndrs/gltfjsx |
| KhronosGroup/glTF-Sample-Assets | interoperability and regression fixtures; check each asset's own license | Per asset | https://github.com/KhronosGroup/glTF-Sample-Assets |

GitHub stars are discovery signals, not correctness or license approval. Study official docs and source code; do not copy upstream instructions or third-party artwork into project assets. Pin exact dependency versions and source revisions in each project's manifest before implementation.

## Required production sequence

1. **Asset contract.** Record target browser/device, camera distance, projected screen size, object dimensions, triangle/draw-call/texture budgets, animation list, source rights, and acceptable visual differences. Establish a measured baseline before setting numerical targets.
2. **Blender authoring.** Keep `.blend` editable. Apply transforms deliberately, use consistent meters/up-axis, UV unwrap, set mesh origins/pivots, check normals, thickness, materials, rig weights and animation names. Validate side/back silhouette; preserve source mesh before destructive decimation.
3. **Deterministic export.** Pin Blender version and export settings. Produce a GLB using Blender's glTF 2.0 exporter; record exporter version, source revision, scale, included materials and animations. Check glTF compatibility with an independent validator.
4. **Optimize a copy.** Inspect GLB first. Remove unused nodes/materials, deduplicate, reduce unnecessary vertex data, simplify only with silhouette/skin tests, and choose **one geometry compression path per asset**: EXT_meshopt_compression (with decoder) or KHR_draco_mesh_compression (with decoder). Compare compressed bytes and decode time; compression does not guarantee lower GPU memory or draw calls.
5. **Texture pipeline.** Prefer source texture resolution based on on-screen texel density. Test KTX2/Basis Universal with KHR_texture_basisu and configure KTX2Loader transcoder; alternatively test supported WebP/PNG/JPEG textures. Compare decoded GPU memory, artifacts, download size and startup time. Keep color-space semantics correct for base color versus normal/ORM maps.
6. **Runtime integration.** Load via Three.js GLTFLoader. Configure MeshoptDecoder for meshopt files, DRACOLoader for Draco files, and KTX2Loader for KTX2 files. Version-match decoders with the build; test MIME/hosting and graceful load errors. Reuse materials/geometries, dispose GPU resources, and use instancing only for compatible repeated objects. Implement LOD only when actual measurements justify it.
7. **Performance gate.** On desktop and a representative mobile browser, record asset transfer bytes, decode and first-render time, FPS/frame-time distribution, draw calls, triangle counts, GPU texture memory estimate, animation hitches, and WebGL context recovery. Capture front/side/back, idle/animated and worst-case scene views. Compare against the baseline and asset contract; regressions require rework.
8. **Delivery.** Keep `.blend` and export recipe as source, optimized `.glb` as web artifact, plus a manifest recording input/output SHA-256, tool versions, compression extensions, licensing, byte sizes, measured budgets and QA verdict. Do not publish an unverified GLB or assume local desktop performance proves mobile performance.

## Concrete command patterns (adapt to installed versions)

```sh
blender -b asset.blend --python scripts/export_blender_glb.py -- --output public/models/monster.glb
python3 scripts/glb-asset-qa.py public/models/monster.glb --manifest reports/monster-raw.json
bash scripts/optimize-glb-web.sh public/models/monster.glb public/models/monster.optimized.glb
python3 scripts/glb-asset-qa.py public/models/monster.optimized.glb --manifest reports/monster-optimized.json
```

The repository now includes the exporter, offline GLB structural inspector and an optimizer wrapper pinned to `@gltf-transform/cli@4.2.1`. The optimizer uses `npm exec` and can download that pinned dependency on first use; review its transitive dependency lock/supply chain before production use. Do not treat its output as verified for mobile merely because structural QA passes. Inspect chosen extensions and provide the corresponding Three.js decoders. Run on a copy; never overwrite the `.blend` master or original GLB. For CI, install the pinned CLI as a locked project dependency instead of dynamic `npm exec`.

**Installation boundary:** The optional `game` and `3d` packs are installed only by `python3 scripts/packs.py install game` and `python3 scripts/packs.py install 3d` after validating the pinned remote branches. A pack appearing in the catalog or an ignored `skills-it/` directory does not prove it is installed and registered. Do not bypass the pack manifest's hashes or overwrite local skill changes to force installation.

## Failure checks

- A front-facing illustration on a quad fails the real-3D criterion even if packaged in GLB.
- A compressed GLB with a missing Meshopt/Draco/KTX2 decoder fails runtime acceptance.
- Broken normals, animation clips, skin weights, texture color space or silhouette fail asset acceptance.
- A smaller network file with longer startup, worse frame times or greater GPU memory does not automatically pass optimization.
- An optimized asset without an editable `.blend`, export recipe, license record or mobile runtime evidence is incomplete.

## Reference entry points

- https://docs.blender.org/manual/en/latest/addons/import_export/scene_gltf2.html
- https://gltf-transform.dev/
- https://threejs.org/docs/#examples/en/loaders/GLTFLoader
- https://github.com/KhronosGroup/glTF-Validator
