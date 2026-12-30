# ROUTING MATRIX — Route to the right roles, and enough of them

Apply [proportionate execution](PROPORTIONATE-EXECUTION.md) first. Informational questions need no routing artifacts or role-worker dispatch. Eligible FAST records its maker/checker and negative risk/eligibility assessment in one note; the full 12-row decision tree and ten-role table are Standard/Deep forms. Any actual risk trigger still selects its canonical owner; uncertainty does not make a task FAST.
**Precedence rule:** apply scope and risk predicates first. When both tools apply to the actual work, the stricter applicable requirement wins. A visible symptom, existing unrelated feature, or text-only edit does not activate an unrelated role. Never use the fast lane to skip a required security, design, or integration check.

**Module scope (Scope containment law):** routing decides roles; the Routing Decision in the spec (§11) must ALSO name the owning module(s)/domain and the layers explicitly out of scope. A visible symptom does not activate the layer it appears in — evidence about the cause does (symptom ≠ cause).

Apply the [selective allocation policy](UNIFIED-SKILLS.md#selective-routing-and-worker-allocation) after the applicability decisions. A selected role is a required responsibility, not permission to start every specialist under that owner. Filter work into bounded assignments, one executable skill per dedicated worker slot. A candidate with no distinct applicable work stays inactive. Mandatory independent review and gate checks remain required.

## Tool A — The 12-question decision tree (the Orchestrator answers these for every task)
| # | Question | If YES → activate |
|---|---|---|
| 1 | Is the business logic ambiguous, open to multiple interpretations, or does it involve money / states / multi-step processes? | BA mandatory |
| 2 | Does it change system structure, the layout system, shared components, routing, or state — or must it comply with an existing architecture/design system? | Architect mandatory, goes first |
| 3 | Does the task introduce or change user-facing design, interaction, presentation structure, motion, or a new creative direction (not merely a text correction or a visible symptom of a backend defect)? | UI/UX mandatory — and Gate 3 runs the demo checkpoint (Design demo law): sample/prototype of the main screens approved before detail design |
| 4 | Is there new or changed server-side logic / APIs? | Architect BE + Developer BE |
| 5 | Does it change the DB (tables/columns/migrations/existing data)? | Architect BE mandatory + Release must include data backup/rollback |
| 6 | Login, permissions, sensitive data, money/payments, file uploads, or API keys? | Security mandatory — no exceptions |
| 7 | Must FE↔BE (or your system ↔ a third party) be joined or re-joined? | Integration mandatory |
| 8 | Will real users use it (not a throwaway prototype)? | QA mandatory (prototype: reduced QA) |
| 9 | Does it go to production / real users? | Release mandatory |
| 10 | Is it a bug fix? | Bugfix branch: QA-REPRO pre-fix work unit (not Gate 7) → Developer fixes → final QA regression |
| 11 | Presentation text or public content only, no behavior/layout change and no sensitive data, auth, or money impact? | Fast lane + QA still verifies against the official source |
| 12 | Open creative work (video, 3D, motion, brand)? | UI/UX research first + a prototype approved before production |

**Trigger — AI features:** does the product include AI features that interact with users or generate content? → Security (Gate 4) must apply the AI/LLM checklist, and the spec must include AI disclosure items: users are told they are interacting with AI, and AI-generated content is marked as such. Classify the feature during intake (see the AI rows of the NFR catalog in `skills/orchestrator-intake/references/elicitation-deep-dive.md`): does it consume a third-party model or provide/host one, and is the use case high-risk (e.g. hiring, credit, education)?

## Web game release and resource protection

Activate existing Core Security for either concern. Apply the [game/web protection contract](../skills/security-engineer/references/game-web-protection.md): route `web-asset-protection`, `server-authoritative-security`, `anti-scraping-abuse` or `secure-release-gate` only for distinct applicable deliverables. Preserve existing source-code specialist scope and resolve live registration/local availability before dispatch; a missing mandatory capability is BLOCKED without implicit installation. Choose one asset reviewer when historical `web-asset-security-specialist` overlaps the new asset skill.

Require independently accepted Gate 4 planning and mandatory QA cases before Developer, then Gate 7 tests of the actual final build/configuration. Freeze accepted planning and record runtime findings separately. Unresolved Critical/High or failed/missing/stale/blocked/unrun mandatory checks prevents release; King of Tokyo `check:distribution` remains BLOCKED while rights are unconfirmed. Contributors cannot approve gates or publish; Core Security, QA, Orchestrator and Gate 8 Release retain their existing authority.

## Tool B — Routing by task type
✅ mandatory · ◐ conditional · — skipped (state the reason in the Routing Decision)

| Task type | BA | Arch | UI/UX | Sec | Dev | Integ | QA | Release |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| UI redesign | ◐ if flows change | ✅ FE first | ✅ | ◐ auth/data screens | ✅ FE | ◐ API usage changes | ✅ | ◐ |
| New feature, FE+BE | ✅ | ✅ | ✅ | ◐ Q6 | ✅ | ✅ | ✅ | ◐ Q9 |
| FE-only feature (existing API) | ◐ | ◐ FE | ✅ | — | ✅ FE | ◐ | ✅ | ◐ |
| BE/API-only feature | ✅ | ✅ BE | — | ✅ | ✅ BE | ✅ | ✅ | ◐ Q9 |
| Bug fix | — | ◐ architectural bug | — | ◐ permission/data bug | ✅ | ◐ | ✅ | ◐ |
| Content/data update | — | — | — | — | ◐ | — | ✅ verify vs source | ◐ |
| Security work | — | ◐ | — | ✅ leads | ◐ | ◐ | ✅ re-test | ◐ |
| Proprietary source / algorithm confidentiality, public Git exposure or source leakage | — | ◐ secure architecture | ◐ watermark/preview | ✅ source-code-protection-specialist | ◐ scoped guards | ◐ release boundary | ✅ negative tests | ◐ deployment |
| Performance optimization | — | ◐ contract/shared architecture | ◐ UI impact | ◐ sensitive telemetry | ✅ actual owner | ◐ | ✅ re-measure specialist evidence | ◐ |
| Prototype/demo | ◐ | — | ✅ | — | ◐ | — | ◐ | — |
| Infrastructure/deploy | — | ◐ | — | ◐ env/secrets | — | ◐ | ◐ smoke | ✅ leads |
| Documentation/report | ◐ | — | — | — | — | — | ◐ check figures | — |

> **Substitution rule (no deadlocks):** when routing skips a role, downstream input tables treat the missing artifact as substituted — the Gate 0 spec stands in for the BA document (see the Orchestrator's condensed-BA rule in `skills/orchestrator-intake/SKILL.md`, Step 7.6), and a scoped pre-deployment smoke/verification report stands in for a full QA report only on explicitly routed infrastructure-only/smoke-only tasks. Never substitute future production smoke for a required pre-deployment check. The substitution is recorded in STATUS.md. A skipped role's artifact must never deadlock a routed task. For an unchanged interface use a verified existing versioned contract; for unchanged architecture use verified current-state evidence; for absent design/security scope use the explicit applicability record. The substitute must supply the required substance, owner and source identity. An unavailable required input is BLOCKED, not an excuse to invent evidence. Do not invent artifacts, tests or PASS results for absent surfaces. Use the conditional-control rule in MASTER-WORKFLOW.md and the evidence appropriate to the routed scope.

## Database, reliability and 3D production specialists

Consult [the capability roster](ROLE-CAPABILITY-COVERAGE.md) after answering
Tool A's 12 questions. For DB schema, migration or query integrity changes,
route `backend-system-design` to Architect Gate 2 when design changes, and
`database-engineer` to Developer Gate 5 for the actual engine implementation;
Q05 still requires rollout backup/rollback planning. Keep actual data privacy
and permission changes with Security Gate 4. Query-only API changes do not
automatically activate the DB specialist.

For sustained production uptime/SLO, error budgets, recovery testing or
capacity requirements, select `site-reliability-engineer` under existing
Release Gate 8, not as a new coordinator or mandatory task for prototypes.

For rooms, exhibition halls, garages and architectural environments, select
`3d-environment-artist` under Developer Gate 5 when actual scene construction
is required. Prefer `3d-reconstruction-specialist` for refactoring imported
models/assets rather than rebuilding geometry. If the task involves **3D
camera animation/rendered video**, route `direct-video` to Gate 3 for concept
and shots and `3d-cinematic-production` to Developer Gate 5 for the rendered
timeline; independently route `3d-scene-qa` under QA Gate 7 where visual,
geometric, motion or performance evidence is required. Q12's creative demo
law remains in force; the specialists do not bypass the accepted prototype.

Never silently conflate a storyboard, PNG frame sequence, MP4 video, glTF
export or live WebGL scene. Each has different acceptance requirements and
may be BLOCKED by engine, encoder or target-device availability.

**Playable 3D game routing:** When the task changes goals, cards, game rules,
economy, or actions, select `game-design-director` or `game-balance-design`
under BA Gate 1 before implementing the approved contract. Select
`game-state-rules-engine` for the authoritative event/turn reducer,
`game-3d-asset-production` for genuine editable 3D geometry,
`game-3d-card-system` for physical 3D card bodies,
`game-threejs-runtime` for a confirmed Three.js game, and
`game-camera-input` for view cycling, WASD, orbit and focus. These are
Developer Gate 5 tasks; do not automatically migrate an existing game engine.
Route `game-ui-hud-design`, `game-feedback-vfx` and
`game-level-encounter-design` to UI/UX Gate 3 only where the visual/level
surface actually changes. Independent `game-manual-playtest` and
`game-performance-gate` contribute to QA Gate 7. A real match on desktop
and touch mobile, visible damage/resource/evolution reactions and complete
camera input traces are stronger evidence than mocked green unit tests.
These skills are optional sources on
[`packs/game`](https://github.com/DB-Ducbao113/ai-workflow/tree/packs/game);
install the pinned pack before routing its IDs as active registry entries.

**Humanoid/creature routing:** select `3d-character-artist` only for newly
authored 3D faces, hair, clothing and body geometry. Add
`3d-character-rigger` when armatures, real skin weight deformation, skeleton
animation or eye/mouth shape keys are required; it cannot certify photoreal
anatomy or IK locomotion. For an existing provided model requiring fixes use
`3d-reconstruction-specialist`, not automatic recreation. Use the already
registered `3d-cinematic-production` for actual encoded films and existing
`3d-scene-qa` for GLB joints/skins/animation/morph parity and test-device QA.
Keep creative approval at UI/UX Gate 3, technical work at Developer Gate 5,
and independent acceptance at QA Gate 7.

## Web and mobile domain specialists

For performance, incidents, accessibility, and test automation, use the
installed specialist IDs from the [domain pack catalog](../packs/CATALOG.json).
These roles supplement the selected development, QA, security, and release owners.
Choose browser versus Android/iOS application scope from repository evidence;
route both only when both are affected. Each specialist attaches evidence to the
existing gate and follows worker guards; it does not introduce a parallel gate.

## Google Stitch and Docusaurus

Select [stitch-design-integration](https://github.com/DB-Ducbao113/ai-workflow/blob/7e96933c8af2fc96b8f779ea8ca534eea621f0c0/skills-it/skills/stitch-design-integration/SKILL.md)
only for an authorized Google Stitch or DESIGN.md design task. It contributes
to UI/UX Gate 3, with an approved prototype before further detail design.
Actual React/React Native frontend implementation remains Gate 5 developer
work. An unavailable Stitch MCP server blocks only remote-dependent actions;
it does not create fictional API access or cancel independent design work.

Select [docusaurus-documentation](https://github.com/DB-Ducbao113/ai-workflow/blob/7e96933c8af2fc96b8f779ea8ca534eea621f0c0/skills-it/skills/docusaurus-documentation/SKILL.md)
when creating or changing a Docusaurus documentation website or its build
configuration. It contributes to Developer Gate 5 for functional site work.
Pure content-only edits may use the existing scoped documentation fast lane,
with independent source checking; do not force a new website build on prose
tasks that have no runnable site. Meta's `meta/docusaurus` contributor guides
are specific to that framework's monorepo, not ordinary Docusaurus user sites.

## Official enterprise AI and platform skills

Use the [enterprise skill routing table](../skills-index/ENTERPRISE-SKILL-ROUTING.md)
for precise provider and task triggers. The
[official catalog](../skills-index/OFFICIAL-SOURCE-CATALOG.json) contains
pinned upstream discovery metadata; **it is not a dispatch plan**. A task
requiring Gemini, Claude or OpenAI uses only the real provider's specific
developer specialist, rather than activating all three. Likewise, select
Google Cloud, Azure, AWS or Cloudflare from the actual deployment target,
and do not presume a multi-cloud migration.

For architecture and durable workflows route `agent-runtime-architecture`
to Gate 2; route the actual provider implementation to Gate 5 and independent
`ai-agent-evaluation` to Gate 7 when model behavior requires acceptance.
Third-party skills, hooks, MCP installations, credentials or plugin updates
require `enterprise-skill-security` evidence at Gate 4 when within scope.
For external Meta and Stripe integration, use Gate 6 owners; route financial
data, authorization and credential changes through mandatory Security.
Provider references never create an additional prime or override a
user-reserved deployment/billing decision.

## All domain specialists and tools

Use [UNIFIED-SKILLS.md](UNIFIED-SKILLS.md) and [SKILL-REGISTRY.json](../skills-index/SKILL-REGISTRY.json) to select specialists and tool stages from the complete catalog. The canonical owner retains gate responsibility. Record selected IDs, owner, trigger, prerequisites and evidence destination. Do not dispatch retired roles. For scientific work use independent method review and model validation where applicable; for web/mobile select the affected platform from repository evidence. For Spec Kit select the SDD mode at intake and use the gate mapping in the unified policy.

## Academic research and publication

Route thesis, capstone, academic report, research-paper writing, literature synthesis,
citation audit, LaTeX layout, or manuscript readiness to
[academic-publication-standard](https://github.com/DB-Ducbao113/ai-workflow/blob/13f419a508a8a00f14cff2f89260bd39a03473d7/skills-it/skills/academic-publication-standard/SKILL.md).
For research claims, select the relevant scientific literature, method, implementation
and independent model-verification skills according to actual scope and evidence.
Do not force algorithm implementation or repeat experiments for a prose-only edit.
ARPS check IDs are specialist evidence within canonical gates, not a separate workflow.
Assign manuscript drafting and source repairs separately from independent QA review.
Submission or publication requires task-specific authorization.
