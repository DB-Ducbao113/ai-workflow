# 3D skill capability and failure audit — 2026-12-27

Scope: local installed `game-3d-asset-production`, `threejs-3d-generator` and `/ai-workflow` GLB tooling. Tests were offline; no paid API task submitted.

## Observed results

| Check | Result | Evidence |
| --- | --- | --- |
| Repository structure | PASS | `python3 scripts/validate-repo.py` |
| Skill registry | PASS | `python3 scripts/validate-skill-registry.py` (10 core, 9 tools, 22 specialists) |
| Tripo CLI command parsing | PASS | `threejs_3d_asset.py --help` listed probe, text, image, status, download, resume, postprocess, validate-rig, validate-animation, character-pipeline |
| Tripo helper syntax | PASS | `python3 -m py_compile scripts/threejs_3d_asset.py` |
| Rig validator rejects garbage | PASS | `validate-rig bad.glb` returned 1 with invalid_artifact |
| Animation validator rejects garbage | PASS | `validate-animation bad.glb` returned 1 with invalid_artifact |
| GLB QA rejects fake mesh | FAIL | `glb-asset-qa.py` returned 0 for a minimal GLB with `meshes:[{primitives:[{}]}]` |
| GLB QA rejects broken accessor reference | FAIL | `glb-asset-qa.py` returned 0 for `POSITION:999` with no accessors |
| Actual Blender export / animation | NOT_RUN | No representative licensed `.blend` asset tested in this audit |
| Tripo paid generation, rigging, retargeting | NOT_RUN | No remote paid tasks authorized/executed |
| MCP tool execution and permissions | NOT_RUN | MCP connection not verified |
| Web/mobile rendering and performance | NOT_RUN | No completed animated asset tested |

## Defect: false positive in structural QA

`scripts/glb-asset-qa.py` checks that a `primitives` list is nonempty, but never checks primitive attributes, accessor indices, bufferViews, buffer bounds, mesh topology or glTF schema. Its success code is **not** evidence of valid geometry. Severity: high for release gating, because invalid assets can be accepted. Fix by running the Khronos glTF Validator as a required gate, and add explicit negative fixtures for empty primitives, missing POSITION, invalid accessor indices, truncated buffers and invalid skin/animation references. Keep structural script labelled preliminary only until fixed.

## Capability boundary

`game-3d-asset-production` is a workflow/acceptance skill, not an implementation engine. `threejs-3d-generator` contains a substantial CLI and guards for checkpoints, rig validation and animation validation; offline syntax/negative tests establish only those narrow behaviors. Actual generation quality, deformation, rig type support, costs, rate limits and browser FPS remain unproven.

## Security review limits

Source inspection searched the Tripo helper for command execution, `eval`, `pickle`, TLS bypass, HTTP calls and credential handling. No obvious shell execution path appeared in that targeted scan; this is **not** a comprehensive security audit. API-key CLI arguments can appear in local process listings; prefer environment credentials. Remote model URLs and outputs should be treated as untrusted, with download size and destination controls reviewed before production use.

## Next acceptance gate

Repair GLB validation and rerun the negative fixtures; then create one licensed creature in Blender, export a rigged GLB, run both rig/animation validators, play all clips in Three.js, and profile on mobile. Only after those checks should the end-to-end skill be marked PASS.

## Remediation update

`scripts/glb-asset-qa.py` now rejects empty primitives, invalid accessor references, truncated embedded buffers, invalid skin joints and animation sampler references. Regression tests are in `scripts/test-glb-asset-qa.py`. The structural gate remains preliminary: it does not replace Khronos glTF Validator or live animation/render tests.
