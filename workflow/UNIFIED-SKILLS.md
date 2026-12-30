# Unified skill system

Use [proportionate execution](PROPORTIONATE-EXECUTION.md) to choose informational, FAST or Standard/Deep forms before their detailed rules. Native default discovery is not the installed library: resolve selected optional skills by exact registered local path even when disabled in the native list. A missing native mention never authorizes an implicit pack installation.

## Authority and discovery

The root AGENTS.md, MASTER-WORKFLOW.md, ROUTING-MATRIX.md, ROLE-CHAIN.md, and WORKER-GUARDS.md govern all work routed through AI Workflow, including imported packages. The only coordinator is `orchestrator-intake`. Only the Orchestrator may record technical gate verdicts, dispatch or accept workers, or advance dependencies. User decisions and publication permissions remain distinct.

When work requires skill routing, use the lightweight [SKILL-REGISTRY.json](../skills-index/SKILL-REGISTRY.json) metadata index to identify exact matching skill IDs and paths. Read **only the selected skills' SKILL.md files**, and only the references needed for the current task; never bulk-read all skills. Registry validation and repository-wide discovery are maintenance operations (skill addition, removal, upgrade, registry drift investigation), not prerequisites for every task. Do not route an unknown, duplicated, or unregistered entry. Use exact registry IDs and paths in every assignment.

There are three kinds of active capability:

- Core: the ten canonical gate roles. They own the artifacts/checklists in ROLE-CHAIN.md.
- Specialist: a domain contributor to a core owner's existing gate; no separate gate authority, no independent acceptance or publication. The registry gate is the default evidence destination, not a prohibition against collecting baseline evidence earlier.
- Tool: Spec Kit instructions for a selected SDD integration. A tool runs only under the Orchestrator and its assigned gate, not as a second role chain.

Host-native Claude Code subagents in `.claude/agents/` are delegated execution
or review profiles, **not** a fourth registered skill kind. The curated
VoltAgent adapters are described in
[`integrations/voltagent/README.md`](../integrations/voltagent/README.md).
They inherit existing gate authority, task write scopes and independent-review
rules. Never route the vendored upstream Markdown as an executable skill or
activate another independent Orchestrator from the third-party collection.

Retired role documents are named ROLE-REFERENCE.md and listed in the registry with their canonical owner. They are preserved for provenance and transferable technical guidance, never loaded as independent roles or followed as authority. Historical instructions about WF-01, separate coordinators, or separate approvals are superseded. Existing tasks using old IDs resolve aliases to the canonical owner and preserve their evidence and original records.

## One workflow and one source of requirements

Choose the SDD mode at intake and record it in STATUS.md. For a project using Spec Kit or requiring it in its project instructions, use its actual initialized feature artifacts and supported commands; do not silently replace them with generic SDD. If prerequisites are missing, record a setup dependency and authorization gap. Otherwise use the canonical OS spec and templates; do not install or initialize Spec Kit merely because a specialist is selected. In either mode, the root spec validator checks the OS intake/routing record, which may reference the authoritative Spec Kit requirement IDs and artifacts instead of redefining their meaning. A disagreement is a blocking requirements defect.

| Spec Kit activity (if applicable) | OS gate |
| --- | --- |
| constitution, specify, clarify, checklist | 0: intake and requirements; BA refines acceptance at 1 |
| plan, tasks | 2: architecture and dependency graph; incorporate BA, design and security constraints |
| analyze | Before 5: cross-artifact consistency audit after applicable design/security work |
| implement | 5: developer owns scoped implementation; independent code review at 5b |
| converge | 7: independent QA and outstanding consistency findings; return defects to owners |

The Spec Kit implementation command does not independently authorize edits, git operations or tool setup; the developer and worker guards remain binding. No duplicate SDD, status board, or product acceptance is created.

WF-01 is retained as a local work-unit checklist inside routed gates, including for the Skills IT project. It is not a parallel gate chain. Map the existing stage terminology as follows:

| WF-01 | Canonical meaning |
| --- | --- |
| W0 / W1 / W2 | Read inputs, review prerequisites, define scoped assignment and check plan before acting in the selected gate |
| W3 | Execute assigned role work |
| W4 / W5 / W7 | Check, review/clean within scope, recheck final inputs and outputs |
| W6 | Record failure and return to the owning role; mark affected evidence stale |
| W8 / W9 | Submit evidence and handoff; Orchestrator verifies prerequisites and records the gate verdict |

Historical project boards and logs may record those work-unit steps, but STATUS.md is the authoritative gate ledger. Preserve existing task identifiers and resume points; do not restart a valid task to migrate terminology.

## Routing and evidence

Use the root routing matrix first; then resolve matching registry entries. Record selected IDs, owner, gate, trigger, applicable prerequisites, artifact paths, independent checker, and skipped roles/reasons. The registry's `requires` list represents capability prerequisites when the dependent skill is selected; already-verified equivalent upstream evidence may satisfy a prerequisite if the Orchestrator records its applicability and provenance. A core owner is not a prerequisite gate PASS for its own specialist: the specialist contributes evidence inside that gate.

Run `python3 scripts/validate-skill-registry.py --resolve <selected-skill-id> ...` to resolve selected IDs, historical aliases, canonical owners and prerequisite candidates. This command checks the actual catalog first. Its output does not classify natural-language tasks, grant authorization, or mark any gate PASS.

| Situation | Specialist contribution | Core owner |
| --- | --- | --- |
| Web frontend / Flutter Web | frontend-developer | developer |
| Public site design inspiration or DESIGN.md token references | getdesign-reference-workflow (packs/web; if installed); no autonomous external download or brand replication | ui-ux-design (Gate 3); developer implements; qa-tester checks actual rendered UI |
| Scoped Claude Code subagent selection and source-verified profile installation | voltagent-subagent-profiles (packs/ai-research; if installed); eight profiles remain delegated contributors | solution-architect (Gate 2); orchestrator-intake controls dispatch and checks |
| Scroll animation / parallax / drawn paths / horizontal web narratives | scrolltide-ai-studio (if installed) | ui-ux-design; developer implements; QA verifies live screenshots |
| Video narration, character voices, Vietnamese accents, voice auditions and TTS rights | voice-casting-direction (if installed) | ui-ux-design; independent QA hears real candidate audio and checks release rights |
| Flutter Android/iOS | flutter-developer | developer |
| APIs, persistence, jobs | backend-developer; backend-system-design if architecture changes | developer / solution-architect |
| Scientific method or algorithm | literature researcher, method reviewer, algorithm engineer, independent model validator in that order | business-analyst / solution-architect / developer / qa-tester |
| Reference website reconstruction | frontend-reconstruction-specialist; frontend-developer where implementation is required | developer |
| 3D reconstruction | 3d-reconstruction-specialist; approved design direction when user-facing | developer |
| Georeferenced terrain / OSM in Blender | blendergis-geospatial (if installed) | developer; 3D QA verifies source-coordinate fidelity |
| Video and visual direction | direct-video | ui-ux-design |
| Protected assets or secrets | web-asset-security-specialist | security-engineer |
| Mobile lifecycle/device acceptance | mobile-qa-engineer | qa-tester |
| Performance, accessibility, automation or incidents | select actual web/mobile scope from the specialist routing table | qa-tester / orchestrator-intake |

If a specialist is routed while its default core owner would otherwise be skipped, activate that owner or document the root routing matrix's explicit artifact substitution. Scientific research without a product implementation is a scoped research deliverable; do not fabricate implementation or validation. For scientific implementation require source/variant, applicability, equation-to-code traceability and independent validation; empirical accuracy remains unverified without suitable data.

Apply the worker guards to all core and specialist work. A specialist's PASS is evidence for its assigned checks, not the gate verdict. Independent checks, final source digests, coverage and publication authorization are not waived.

Every UI design and UI-changing implementation additionally follows [UI-RUN-SCREENSHOT-CONTRACT.md](UI-RUN-SCREENSHOT-CONTRACT.md): real website run + desktop/mobile screenshots, or a native iOS/Android simulator run + screenshots of affected screens. A mockup, screenshot from a different build or green unit test is not equivalent. Preserve the exact source/run identity and review after changes.

For deep or recurring agent work, use the [selective ECC adaptation](ECC-ADAPTATION.md) as optional, pinned reference guidance. It does not install or activate upstream hooks, replace the canonical Orchestrator, or waive independent verification.

GetDesign usage is governed by
[`integrations/getdesign-md/README.md`](../integrations/getdesign-md/README.md):
pin and verify reference provenance, keep third-party analysis separate from
project-owned `DESIGN.md`, and review all proposed design tokens against
current project constraints. Do not treat an archived design analysis as
verified current site CSS or as evidence of live application quality.
