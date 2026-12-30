# 3D integrations: local Blender, AI generation and MCP

Status: local Blender → GLB → structural QA → pinned Khronos glTF Validator is executable and tested, including an animated skinned GLB. Blender MCP is a separate local integration; paid Tripo/Meshy generation is excluded.

## Free-only policy for this workspace

The user requires **zero paid services** for 3D production. The default pipeline is Blender (local modeling, procedural geometry, retopology, Rigify/manual rigs, animation) → GLB → offline structural QA → Khronos glTF Validator → Three.js. Blender MCP is an optional free/open-source local automation bridge; it requires a running Blender addon and MCP-capable client, not an external paid 3D API. All AI-driven modeling/rigging remains subject to actual mesh, deformation and browser QA.

Do not submit Tripo or Meshy tasks, purchase credits, request their API keys, or assume that trial credits/free tiers guarantee unrestricted free use. Those providers are **excluded** from the zero-cost default. Do not automatically install or run cloud-hosted model generators that require paid compute. Open-source image-to-3D alternatives may have significant hardware requirements and are not assumed to work on this Mac.

## 1. Local pipeline (no account or download needed)

```sh
cd /path/to/ai-workflow
python3 scripts/doctor-3d-integrations.py
python3 scripts/test-blender-glb-pipeline.py
python3 scripts/test-glb-asset-qa.py
python3 scripts/test-khronos-rigged-glb.py
```

Install the pinned, free Khronos validator dependency once before running the pipeline:

```sh
npm ci --prefix tooling/gltf-validator --ignore-scripts --no-audit --no-fund
```

The smoke test authors a triangle mesh in a temporary Blender scene, saves an editable `.blend`, exports a GLB, and requires **both** the structural and Khronos conformance gates. The separate rigged regression authors a three-bone skinned mesh with four animation keyframes, checks that the evaluated mesh actually deforms, requires zero Khronos errors, and checks that a truncated GLB is rejected. All generated assets are temporary and deleted. These tests do not certify realistic character animation or Three.js/mobile playback.

## 2. Blender MCP (optional)

Upstream community project: https://github.com/ahujasid/mcp-for-blender . Follow its current README for the matching Blender addon and MCP server installation; verify the exact repository revision and dependencies first. The Blender addon must be installed/enabled and its socket server started in Blender. The MCP client must have the matching server entry. For a client supporting `uvx`, the upstream pattern is an MCP server command invoking `uvx blender-mcp` (confirm current upstream arguments before enabling). The client and addon must both be running for the connection to work.

Security: Blender MCP can execute Blender Python commands and potentially modify local files. Run only with trusted projects, review permissions, avoid exposing the socket to untrusted networks, and do not allow unreviewed reference material to become executable code. Do not install MCP globally or alter a user's client configuration without inspecting the existing configuration and confirming the intended client.

## 3. Tripo v3 generation (optional, may incur charges)

An optional external `threejs-3d-generator` skill may provide a provider helper;
it is not bundled or assumed installed in a clean core checkout. Resolve its
actual registered local path and read its contract before proposing any use.
Provider probing, credentials and generation require a separately authorized
scope consistent with project policy. No paid generation task is submitted by
the local smoke test.

**Free-only mode:** skip this section entirely. No Tripo credential is required.

## 4. Meshy (alternative, not required)

API documentation: https://docs.meshy.ai/en/api/rigging . Meshy is a separate provider, not a prerequisite for Tripo. Choose one generator for the first asset and check anatomy/rigging compatibility before incurring animation costs.

**Free-only mode:** skip this section entirely. No Meshy credential is required.

## 5. Khronos validator and acceptance

Upstream: https://github.com/KhronosGroup/glTF-Validator . The pinned npm dependency is `gltf-validator@2.0.0-dev.3.10`, locked in `tooling/gltf-validator/package-lock.json`. The local gate is:

```sh
node scripts/validate-glb-khronos.cjs path/to/asset.glb
```

It exits nonzero on any validation error, and prints warnings separately. The existing Python structural inspector remains a preliminary complementary check, not a substitute for Khronos. The Blender smoke test now **requires** the Khronos gate. Run this gate on every release GLB; passing a single generated test fixture does not validate other assets. Independently test playback in Three.js and on mobile, including textures, skinning and animation.

## Status interpretation

`doctor-3d-integrations.py` reports only local executable presence and credential **presence**, never credential values. `NOT_TESTED` is not PASS. The Blender MCP addon and client connection are not inferred from package presence alone.
