# SKILL SELECTION — load only what the task needs

Read only sections needed for the request. [Proportionate execution](PROPORTIONATE-EXECUTION.md) sets artifact form first: informational answers create no scaffolding; eligible FAST uses one concise record; Standard/Deep retains full planning/gate verification. Native default discovery may expose only core roles; an installed specialist remains available by its exact registered path.
**Authority:** `orchestrator-intake` is the only entry point and skill loader. This file is the human/agent index. `skills-index/SKILL-REGISTRY.json` is the machine-readable manifest; `workflow/ROUTING-MATRIX.md` is the routing law. If this file and the registry disagree, the registry wins for IDs/paths; if this file and the routing matrix disagree on a gate, the stricter applicable risk rule wins and the reason is recorded.

## 1. Load policy (non-negotiable)

1. **Always load for work routing:** the concise `orchestrator-intake` entrypoint + relevant sections of this file. Nothing else is loaded by default. Informational questions use minimum relevant context and create no task artifacts; the full procedure is for Standard/Deep or an actual escalation.
2. **Load a specialist only when its gate is SELECTED** in the Routing Decision (§11 of `00-spec-and-routing.md`). A skill that exists is not a skill to load.
3. **Load a tool skill only when the task actually uses that tool** (Spec Kit stage, Orca operation, browser run, game work, 3D reconstruction). Do not load a tool "for later".
4. **One skill = one worker slot.** Do not put two skills in the same slot as co-owners. The canonical owner keeps gate authority; specialists contribute evidence inside that gate.
5. **Default cap for a standard task:** orchestrator + **2 specialist skills** + **2 tool skills**. If the honest routing needs more, split the task into sub-tasks or classify it Deep Work with an explicit pipeline; do not silently load 8 roles into one context.
6. **Read only what the task needs.** Open the selected skill's `SKILL.md`, read the sections that apply, and open `references/` only when a decision needs the detail. Do not read a whole reference book "just in case".
7. **Resolve IDs before loading.** Use `python3 scripts/validate-skill-registry.py --resolve <id> ...`; before dispatch use `--verify-dispatch-plan <path>`. Unknown, duplicated, or unregistered IDs are a routing defect, not a guess.
8. **An unselected skill is not read, not summarized, and not a blocker.** If a gate is skipped, use the recorded substitution/applicability rule in `workflow/ROUTING-MATRIX.md`; never invent evidence for the skipped surface.
9. **After compaction or an equivalent context reset:** reload `orchestrator-intake` and this policy from current files, recover the task's selected skill IDs from its routing/dispatch record, resolve them against the live registry, and re-read only those SKILL.md files before acting. Revalidate task/worker/source state; missing selection evidence is BLOCKED. Never indiscriminately reload the entire skill library.

## 2. Core 10 — the gates

These are deliberately separate gates, not overlapping roles. Do not merge them to reduce count; merge only when the routing matrix explicitly says a gate is skipped and the substitution rule applies.

| ID | Gate | Load when | Skip / substitute when | Size (SKILL.md) |
| :--- | :--- | :--- | :--- | :--- |
| `orchestrator-intake` | 0 | Every new/changed task, scope change, or resume | Never skip for a work task; a pure informational question may use a reduced answer, not a full gate | ≤12 KB entrypoint; full procedure on demand |
| `business-analyst` | 1 | Business logic is ambiguous/multi-actor/stateful, or money/quotas/approvals/workflows are involved; needs stories, rules, AC, state model, permission matrix | Clear, narrow change with no new business rules; Gate 0 spec substitutes the BA artifact per the substitution rule | 24 KB |
| `solution-architect` | 2 | System/structure/layout/shared components/routing/state change, or an existing architecture/design system must be complied with; API/data/ADR decisions | Local change with no structural or contract impact; use verified current-state evidence instead | 29 KB |
| `ui-ux-design` | 3 | User-facing design, interaction, presentation, motion, or a new creative direction changes; a demo/prototype checkpoint is required | Text/content-only correction with no layout/interaction change; fast lane + QA source check | 34 KB |
| `security-engineer` | 4 | Login, permissions, sensitive data, money/payments, uploads, API keys, secrets, supply chain, or AI/LLM risk; always for security work | No auth/data/money/secret/security surface; record the applicability/negative result | 29 KB |
| `developer` | 5 | Implementation, bug fix, refactor, tests, or build/frame work within an approved scope | Pure documentation/content with no code/run change; fast lane may use a scoped editor pass + review | 30 KB |
| `code-review` | 5b | Independent review of a diff/branch/PR before merge; never the developer reviewing its own work | No code diff to review (docs-only fast lane still gets a source/claim check) | 24 KB |
| `integration-engineer` | 6 | FE↔BE or system↔third party must be joined/re-joined; contract/end-to-end/mock inventory/environment verification | Single side only with an unchanged interface; use the verified existing contract | 27 KB |
| `qa-tester` | 7 | Real users will use it, or there is a regression/acceptance decision; independent test design/execution/evidence | Throwaway prototype with reduced QA, explicitly recorded; never skip QA for a production-facing change | 30 KB |
| `release-devops` | 8 | Production/real-user release, deploy, migration rollout, monitoring, or rollback authorization | Local/proto/demo only, or the user has not authorized release; record the skip | 30 KB |

## 3. Tool skills — load only the one the task uses

### 3.1 Spec Kit tools (9) — only if the project uses Spec Kit / SDD mode requires it

Load the **stage tool**, never all nine. If the project already has Spec Kit artifacts, use them; do not install/initialize Spec Kit merely because a specialist is selected.

| Tool | Gate | Load for |
| :--- | :--- | :--- |
| `speckit-constitution` | 0 | Creating/updating the project constitution |
| `speckit-specify` | 0 | Writing the feature spec from a clear intent |
| `speckit-clarify` | 0 | Resolving spec ambiguities before planning |
| `speckit-checklist` | 0 | Requirement/quality checklist before Gate 0 PASS |
| `speckit-plan` | 2 | Architecture/plan/tasks and design decisions |
| `speckit-tasks` | 2 | Breaking the plan into implementation tasks |
| `speckit-analyze` | 4 | Cross-artifact consistency audit before/around implementation |
| `speckit-implement` | 5 | Scoped implementation (developer still owns code/tests/evidence) |
| `speckit-converge` | 7 | Independent QA/convergence after implementation |

### 3.2 Host/tool skills (outside the repo registry)

| Skill | Load when | Do not load when |
| :--- | :--- | :--- |
| `orca-cli` | Orca worktrees/folder contexts/terminals/repos/automations/embedded browser, handoff, or terminal control; Orca state is involved | Plain `curl`/git/PTY work with no Orca state |
| `orca-computer-use` | A visible native app window truly needs GUI click/type/menu/screenshot control | The same result is reachable by CLI, HTTP, or a headless browser |
| `browser-automation` | Real browser/Playwright verification of a running web UI (console, screenshots, interaction) | Static HTML/content edit with no runtime behavior, or a non-browser target |
| `game-development` | Game rules/design/implementation/playtest work | Non-game software, or a one-off visual mock with no game loop |
| `img2threejs` | Reconstructing an editable procedural 3D model/textured GLB from an image | Non-3D work, or an existing GLB that only needs a code fix |

`orchestration` was removed as a duplicate: `orca-cli` and its version-matched guide own Orca CLI, worker dispatch, and supervision. Load `orca-cli`, not both.

### 3.3 Installed specialists

Use [the pack catalog](../packs/CATALOG.json) to identify candidate specialists.
Only the `skills` array belongs to each pinned manifest. Entries under
`local_only` (such as `presentation-design-engineer` and `workspace-maintenance`) are local additions,
not distributed by the pack installer. For either source, verify registration
and the local SKILL.md before routing. Keep the registered owner and gate.

Registry discovery and repository language checks share the explicit external
workspace declarations in `skills-index/REPOSITORY-BOUNDARIES.json`. Each names
one `integrations/<id>/workspace`; registered paths cannot lie beneath or alias
into it. Unknown skills elsewhere still fail. Git ignore and nested Git identity
alone never exempt a source, including locally installed specialist skills.

### Game and web security specialists

Web game release/resource protection activates Core Security. Use the [game/web protection contract](../skills/security-engineer/references/game-web-protection.md) to choose distinct `web-asset-protection`, `server-authoritative-security`, `anti-scraping-abuse` and `secure-release-gate` work; these four are optional specialists in the pinned security pack, available only after authorized installation and live source resolution. Keep source/repository/secrets/map work with existing source coverage and resolve required live capability before dispatch; missing means BLOCKED without silent installation. Do not assign both historical and new asset specialists to the same review. Gate 4 planning/QA handoff precedes Developer; Gate 7 verifies the actual final build. Keep Critical/High, missing/stale/unrun checks and unconfirmed distribution-rights blockers; canonical gate ownership is unchanged.

### Workspace maintenance specialist

Load `workspace-maintenance` only for repository/folder audits, semantic consolidation of ambiguously named or overlapping directories, restructuring, deduplication or cleanup. Architect owns structural decisions, developer applies scoped changes, and QA independently verifies. This does not override `workflow/ARTIFACT-LIFECYCLE.md` or permit deletion of active/unaccepted tasks. Resolve it with `python3 scripts/validate-skill-registry.py --resolve workspace-maintenance`.

## 4. Quick load recipes

`orchestrator` is always loaded; the table lists the additional skills.

| Situation | Additional skills to load | Note |
| :--- | :--- | :--- |
| Content/text fix, no behavior/layout/auth/money | `developer` (fast lane) + `code-review` + `qa` (source check) | Record `LANE: FAST`; QA checks against the official source |
| Bug fix | `developer` + `code-review` + `qa` | QA reproduces first if the report lacks reproduction; fix → regression |
| FE-only feature, existing API, UX changes | `ui-ux-design` (if UX changes) + `developer` + `code-review` + `qa` | Add `solution-architect` only if structure/contract changes |
| BE/API-only feature | `business-analyst` (if rules ambiguous) + `solution-architect` + `developer` + `code-review` + `integration-engineer` + `qa` | Add `release-devops` when production is in scope |
| Full-stack new feature | `business-analyst` + `solution-architect` + `ui-ux-design` + `security-engineer` (if Q6) + `developer` + `code-review` + `integration-engineer` + `qa` + `release-devops` (if production) | May exceed the standard cap → split or Deep Work; record why |
| Security audit / auth change | `security-engineer` + `developer` (scoped fixes) + `qa` (re-test) | Security leads Gate 4; QA executes the security test list |
| UI redesign | `ui-ux-design` + `developer` + `code-review` + `qa` | Add architect only if layout/structure/state changes |
| Orca fan-out / worker supervision | `orca-cli` + the domain skill(s) for each worker's scope | One worker slot per selected skill; prime keeps coordination |
| Spec Kit task | the specific `speckit-*` stage tool(s) + the gate owner(s) | Do not load all nine; use existing Spec Kit artifacts if present |

## 5. Anti-patterns

- Loading all 10 core skills (or all 9 Spec Kit tools) "to be safe" → context/token waste and unclear ownership.
- Loading a specialist because of a **symptom** rather than the cause/scope.
- Making `developer` and `code-review` co-owners of the same diff: developer prepares; review is independent.
- Loading Spec Kit tools for a project that does not use Spec Kit.
- Reading a skill's references before the selection is settled, or reading a reference when the `SKILL.md` decision rule is enough.
- Using a tool skill as a second orchestrator or as a substitute for the canonical gate owner.

## 6. Verify the selection

These maintenance/dispatch commands apply when registry or worker-plan changes are in scope. Do not run the whole catalog/test suite or create a dispatch-plan file merely for an informational answer or eligible FAST source check. The [profile guide](../docs/CODEX-SKILL-PROFILES.md) covers native discovery, retained sources and safe recovery.

```bash
python3 scripts/validate-skill-registry.py
python3 scripts/validate-skill-registry.py --resolve <selected-id> [...]
python3 scripts/validate-skill-registry.py --verify-dispatch-plan <path>
python3 -m unittest discover -s scripts/tests -v
```

The catalog/registry/budget test fails if a core ID is missing, duplicated, over budget, or if the orchestrator no longer states the load-only-selected policy.
