# Capability roster — one Orchestrator, 10 canonical roles, routed specialists

Research and repository audit: **2026-12-11**. Source of truth:
[`SKILL-REGISTRY.json`](../skills-index/SKILL-REGISTRY.json). This document
describes **competencies**, not a literal headcount or an obligation to spawn
all experts. A role is a functional responsibility; specialists contribute to
its current Gate and cannot independently approve it. A selected specialist
gets a distinct bounded worker slot only when the actual task warrants it.

For an exact, always-current inventory (including skill paths and triggers),
run `python3 scripts/role-capabilities.py --role developer` or
`python3 scripts/role-capabilities.py --json`. **Catalog presence is not proof
that a Claude, Codex, Antigravity or ChatGPT host installed the skill.**

## Role → competence families → packaged skills

| Gate / role | Main skills required by real scope | Existing capabilities retained | Newly filled gap |
| --- | --- | --- | --- |
| 0 — Orchestrator / Delivery Manager | Intake, spec coverage, selective routing, incident/hackathon mode, recovery and worker control | `orchestrator-intake`, `hackathon-delivery`, `web-incident-responder`, `mobile-incident-responder`, relevant Spec Kit tools | None; a second Orchestrator is prohibited. |
| 1 — Business Analyst / Product | User research, process and state modelling, acceptance criteria, literature/dataset research when needed | `business-analyst`, `scientific-literature-researcher` | None for currently defined work. |
| 2 — Solution / Data / Backend Architect | System design, codebase impact, database/contracts, scientific model review, agent runtime | `solution-architect`, `backend-system-design`, `graphify-codebase`, `scientific-method-reviewer`, `agent-runtime-architecture`, Spec Kit planning tools | None for architecture; DB **implementation** belongs to Gate 5. |
| 3 — UI/UX, Art Direction & Storyboarding | Product design, iOS presentation, moving-image story and shot approval | `ui-ux-design`, `ios-mobile-design`, `stitch-design-integration`, `direct-video` | None: don't duplicate `direct-video` when adding 3D rendering. |
| 4 — Security / AppSec / Privacy | Threat modelling, security checks, app/asset/source controls, imported skill supply chain | `security-engineer`, `web-asset-security-specialist`, `source-code-protection-specialist`, `enterprise-skill-security` | No new security skill; it remains independent of Developers. |
| 5 — Development / Engineering | FE, React, BE, Flutter, database, algorithms, 3D reconstruction/interiors/films/**characters**, documentation, AI provider and cloud integration | `developer`, `frontend-developer`, `react-production-engineering`, `backend-developer`, `flutter-developer`, `3d-reconstruction-specialist`, `frontend-reconstruction-specialist`, `scientific-algorithm-engineer`, `docusaurus-documentation`, `gemini-model-development`, `claude-model-development`, `openai-platform-development`, `google-cloud-engineering`, `microsoft-azure-engineering`, `aws-platform-engineering`, `cloudflare-edge-engineering` | **`database-engineer`, `3d-environment-artist`, `3d-cinematic-production`, `3d-character-artist`, `3d-character-rigger`** |
| 5b — Independent Code Review | Design/correctness/security-sensitive code review, contract/test coverage | `code-review` | None; no self-review. |
| 6 — Integration / External Services | API + FE-BE integration, Meta/WhatsApp and payments adapters | `integration-engineer`, `meta-developer-platform`, `stripe-payments-integration` | None until a new provider is actually chosen. |
| 7 — QA / Test Architecture | Web/mobile QA, automation, performance, accessibility, algorithm/agent evaluation, academic claim review | `qa-tester`, `web-test-automation-engineer`, `mobile-qa-engineer`, `mobile-test-automation-engineer`, `web-performance-engineer`, `mobile-performance-engineer`, `web-accessibility-auditor`, `mobile-accessibility-auditor`, `scientific-model-validator`, `ai-agent-evaluation`, `academic-publication-standard` | **`3d-scene-qa`** for geometry, frame continuity and 3D artifact validation. |
| 8 — Release / Operations | CI/CD, release gates, cloud operations, uptime, alerting, disaster recovery | `release-devops` plus provider-specific cloud skills selected with the owning Developer role when applicable | **`site-reliability-engineer`** for SLO/error budget/incident/readiness evidence. |

### Developer is not one all-powerful worker

For a FE+BE+DB feature, the Developer Gate 5 owner coordinates the **needed**
skill scopes separately: FE work uses `frontend-developer`, backend contracts
use `backend-developer`, and a new database migration uses
`database-engineer`; architectural decisions remain with Gate 2 and data
security with Gate 4. An unmodified UI, data store or network stack does not
trigger its specialist. Security must not silently become a developer-owned
skill simply because the developer checks input validation. Independent
Code Review and QA are separate roles and verified handoffs.

## 3D production pipeline — choose selectively

| Need | Authority / specialist | Proof |
| --- | --- | --- |
| Cinematic script, storyboard, shot rhythm, creative direction | Gate 3 `direct-video` | Approved shots, continuity/cut plan and prototype. |
| Import/repair a supplied vehicle, rig, model from GLB/images/3D website | Gate 5 `3d-reconstruction-specialist` | Topology/UV/rig/scale inventory and export parity. |
| **Build a dimensioned room, gallery, house interior or garage** | Gate 5 **`3d-environment-artist`** | `.blend` source; meter dimensions, wall/door/window clearances, material/camera views, optional `.glb`. |
| **Animate a virtual camera and render a 3D video** | Gate 5 **`3d-cinematic-production`** | Shot/frame/fps contract, rendered frame sequence or encoded MP4 on a compatible host. |
| **Sculpt an original human/creature** | Gate 5 **`3d-character-artist`** | Editable anatomy, face, hair, costume/gear, proportion turnaround, source provenance. |
| **Bind, pose and animate a humanoid rig** | Gate 5 **`3d-character-rigger`** | Skeleton + normalized skin weights, actual deforming mesh, facial Blink morphs, exported skin/animations. |
| Test a 3D scene, interactive website or video before release | Gate 7 **`3d-scene-qa`** | Distinct real checker, geometry+visual+performance+licensing+motion matrix. |

Blender 5.3.0 was available on this workstation. The original scripts support
a no-download procedural room and a detailed 10 × 14 × 4.6 m showroom with
frame-by-frame cinematic review. This Blender build did not accept the native
`FFMPEG` output format; however, a **macOS system AVFoundation** encoder was
implemented and verified by decoding an actual H.264 MP4. On non-macOS hosts,
an authorized installed FFmpeg remains an alternative. Realistic lighting,
asset fidelity, browser performance and visual parity still need independent
QA; a valid MP4 is not automatically a creative pass.

## Deferred — real gaps, no speculative package installation

- **Native Swift/Kotlin feature implementation:** Flutter + iOS design and
  mobile QA are present; no dedicated cross-project native Swift/Kotlin
  implementation specialist yet. Activate only when the actual codebase needs
  native platform ownership.
- **Data engineering / ETL / analytics warehouse:** database CRUD/transactions
  are addressed by `database-engineer`; distributed ETL, streaming ingestion
  and warehouse modelling are not currently separately staffed. Add only for
  a real data platform scope.
- **Advanced production characters / VFX:** the original `3d-character-artist`
  and `3d-character-rigger` now produce a true 23-bone humanoid skeleton,
  skinned meshes and Blink morphs. **Photoreal anatomy/skin, full FACS face,
  speech synchronization, IK foot locking, mocap retarget, strand-hair
  simulation, cloth physics, USD film interchange and AAA ready animations**
  are still unverified beyond this stylized demonstration.
- **Dedicated network operations and observability**, beyond cloud provider
  specialists and SRE, would be appropriate only for explicit LAN/VLAN/VPN,
  routing appliance, packet-level or NOC duties.

No missing specialty is automatically installed, scheduled or given access.
Before importing external GitHub skills, apply
[`enterprise-skill-security`](https://github.com/DB-Ducbao113/ai-workflow/blob/bf52b387867bde27fdae70aa302ed3a5325aa38d/skills-it/skills/enterprise-skill-security/SKILL.md).
This expansion consists of **original** Agent Company OS instructions and
local scripts, not a blind copy of third-party skill packs.

## External source rationale (official documentation, not copied skills)

- [SFIA 9 — illustrative role family profiles](https://sfia-online.org/en/tools-and-resources/standard-industry-skills-profiles/sfia-9-skills-for-role-families-job-titles) covers development, data, operations and security domains; it does not prescribe a single mandatory headcount.
- [SFIA 9 database design](https://sfia-online.org/en/sfia-9/skills/database-design) separates database expertise from generic programming.
- [NIST NICE Framework roles](https://www.nist.gov/itl/applied-cybersecurity/nice/nice-framework-resource-center/getting-started) distinguishes work functions from particular job titles.
- [Google SRE](https://sre.google/sre-book/service-level-objectives/) establishes SLO/error-budget reasoning for operational work.
- [Blender Geometry Nodes](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/introduction.html) and [Blender animation rendering](https://docs.blender.org/manual/en/latest/render/output/animation.html) ground the environment/video workflows.
- [Unreal Sequencer and MRQ](https://dev.epicgames.com/documentation/unreal-engine/cinematics-and-movie-making-in-unreal-engine) provide an alternative, **not** an installed dependency.
- [Khronos glTF 2.0](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) and [Three.js GLTFLoader](https://threejs.org/docs/pages/GLTFLoader.html) govern runtime asset interoperability.
