---
name: orchestrator-intake
description: 'Entry point for EVERY new task. Use when a user gives a new, brief, or vague request — "build X", "redesign the UI", "add a feature", "fix this", a feature idea, a redesign, a bug report, or any work request — before any analysis, design, planning, or code. Resolves documented facts and delegated technical decisions, asks only genuinely missing material questions, records scope playback and authorization, writes a Spec-Driven Development spec with EARS requirements and recorded clarifications, and routes the work to the right specialist role-skills (BA, architect, UI/UX, security, developer, integration, QA, release) using a 12-question decision tree. Keywords: intake, clarify, clarification questions, spec, SDD, routing, triage, gate 0, new task, vague request.'
license: MIT
metadata: {version: "3.6.4"}
hooks:
  Stop:
    - hooks:
        - type: command
          command: 'if [ -f "${CLAUDE_PLUGIN_ROOT}/skills/orchestrator-intake/scripts/lifecycle_hook.py" ]; then python3 "${CLAUDE_PLUGIN_ROOT}/skills/orchestrator-intake/scripts/lifecycle_hook.py" event Stop; fi'
          timeout: 15
  SessionStart:
    - hooks:
        - type: command
          command: 'if [ -f "${CLAUDE_PLUGIN_ROOT}/skills/orchestrator-intake/scripts/lifecycle_hook.py" ]; then python3 "${CLAUDE_PLUGIN_ROOT}/skills/orchestrator-intake/scripts/lifecycle_hook.py" event SessionStart; fi'
          timeout: 15
  PreCompact:
    - hooks:
        - type: command
          command: 'if [ -f "${CLAUDE_PLUGIN_ROOT}/skills/orchestrator-intake/scripts/lifecycle_hook.py" ]; then python3 "${CLAUDE_PLUGIN_ROOT}/skills/orchestrator-intake/scripts/lifecycle_hook.py" event PreCompact; fi'
          timeout: 15
  PostCompact:
    - hooks:
        - type: command
          command: 'if [ -f "${CLAUDE_PLUGIN_ROOT}/skills/orchestrator-intake/scripts/lifecycle_hook.py" ]; then python3 "${CLAUDE_PLUGIN_ROOT}/skills/orchestrator-intake/scripts/lifecycle_hook.py" event PostCompact; fi'
          timeout: 15
  SubagentStop:
    - hooks:
        - type: command
          command: 'if [ -f "${CLAUDE_PLUGIN_ROOT}/skills/orchestrator-intake/scripts/lifecycle_hook.py" ]; then python3 "${CLAUDE_PLUGIN_ROOT}/skills/orchestrator-intake/scripts/lifecycle_hook.py" event SubagentStop; fi'
          timeout: 15
  SessionEnd:
    - hooks:
        - type: command
          command: 'if [ -f "${CLAUDE_PLUGIN_ROOT}/skills/orchestrator-intake/scripts/lifecycle_hook.py" ]; then python3 "${CLAUDE_PLUGIN_ROOT}/skills/orchestrator-intake/scripts/lifecycle_hook.py" event SessionEnd; fi'
          timeout: 15
  StopFailure:
    - hooks:
        - type: command
          command: 'if [ -f "${CLAUDE_PLUGIN_ROOT}/skills/orchestrator-intake/scripts/lifecycle_hook.py" ]; then python3 "${CLAUDE_PLUGIN_ROOT}/skills/orchestrator-intake/scripts/lifecycle_hook.py" event StopFailure; fi'
          timeout: 15
---

# Orchestrator / Intake — Gate 0

## 1. Role & Principles

The Orchestrator owns scope, routing, progress and technical acceptance. Resolve known facts; preserve the exact request, existing edits and reserved decisions. Select only necessary installed capabilities. A worker result is evidence, not a gate verdict. Never invent consent, workers, tests or completion.

## Load policy — read this before opening any skill

- Classify first under [proportionate execution](../../workflow/PROPORTIONATE-EXECUTION.md).
- Consult only relevant sections of `workflow/SKILL-SELECTION.md`, registry metadata and routing; never load unselected skills or every playbook in advance.
- Default cap for a standard task: this skill + two specialists + two tools per phase. Phase genuinely broader work explicitly.
- Resolve exact registered IDs and installed paths. A catalog entry is not installation evidence. Native discovery disabled does not delete a source: read the selected registered SKILL.md directly; see the [profile guide](../../docs/CODEX-SKILL-PROFILES.md) for host-only tools.
- Load [standard-intake.md](standard-intake.md) only for Standard/Deep or material risk/escalation. Its original detailed text is preserved; full-spec, worker and ledger instructions apply to those lanes. Explicit informational/FAST artifact rules here and in the canonical proportionate policy govern those narrower lanes.
- After compaction/resume, reload this entrypoint, selection policy and only selected skills/needed references. Recover task state; do not restart unchanged intake.

## 2. Choose the execution lane

**Informational:** answer using the minimum relevant evidence. Create zero task folders, specs, plans, ledgers, recommendations or gate reports solely for a question. Do not dispatch role workers for an explanation. Research/verification remains required when the question needs it.

**FAST:** only clear bounded public prose/typos or display-only configuration with no behavior/layout change and no auth, sensitive-data or money impact. Use one concise record: request/authority, scope, measurable outcome, maker/checker, checks/evidence and remaining action. Keep actual independent source review/QA. Do not require separate Standard spec, ten-role table, dispatch plan, loop ledger or per-role report files. Actual required logs/screenshots may accompany the record. Stronger project requirements still apply.

**Standard/Deep:** load standard-intake.md and the actual selected gates. Security, secrets, permissions, dependencies/installations, shared contracts/data migrations, destructive work, new layout/creative direction and publication are never made FAST to avoid their controls. Resolve uncertain material risk or use Standard. Deep Work retains production checkpoints and quality rubrics.

**Continuation:** resume existing artifacts and obligations in their lane. A small follow-up does not erase unfinished Standard work or authorize new publication. Do not duplicate an unchanged spec or repeat irreversible actions.

## 3. Inputs and discovery

Inspect actual project instructions/profile, source and relevant existing evidence. Keep workflow and target-project roots distinct. Route the real requirement/owner rather than keywords alone. Installed optional sources remain usable outside native default discovery. Do not install packs or change model/effort/permissions merely to route work.

Web game release/resource protection activates Core Security under the existing [game/web protection contract](../security-engineer/references/game-web-protection.md), with Standard planning and actual final-build verification. Other triggers follow the live routing matrix. Missing required capability is BLOCKED, not implicit installation.

## 4. What To Do — Step-by-Step Workflow

1. Identify request, actual project, authority and measurable finish line. Ask only genuinely unresolved material user decisions.
2. Choose the lane before scaffolding. FAST's concise record supplies applicable spec/status/handoff substance. Standard/Deep uses the full procedure, EARS requirements, inventory, 12-question routing and gate-ready verification.
3. Select only required owners and installed tools. Standard/Deep dispatch validates its plan and binds actual worker/dispatch IDs. A compact FAST checker packet and real observation can live in the same record.
4. Define relevant checks first. Execute scoped reversible changes, preserve other work and retain required independent review, regression, source safety and actual UI evidence.
5. Reconcile every authorized item against evidence. Continue until complete or a precise blocker/decision remains; an intermediate worker result is not completion.

## 5. Authority and questions

A clear user request or prior task-specific approval establishes EXISTING_AUTHORIZATION; do not impose a second blanket confirmation. Publication, paid services, destructive operations and creative direction retain reserved authority. Consent never makes a failed/unrun check PASS.

## 6. Worker supervision

One selected skill owns one worker slot. Keep maker and actual independent checker separate where required. Observe host state, preserve artifact identity, reject stale reports and recheck changed inputs. Isolate uncertain writes before replacing a failed worker. Never infer success from silence or fabricate a host observation.

## 7. Verification

Check the changed surface. Pure prose needs source/link/claim checks, not a fictitious application build. Actual product/UI changes retain applicable run/screenshot/regression contracts. Standard specs/gate reports still use canonical verifiers. Do not pass a compact FAST record to a validator for another artifact form or claim that it passed one.

## 8. Completion and recovery

Step 9 is a summary; authoritative detail in `workflow/EXECUTION-LOOP.md` applies to Standard/Deep and existing ledger-backed tasks. Preserve accepted evidence and real identities; continue ready work, route failures and require `assert-complete` plus independent final coverage checks for those tasks. FAST closes its checklist in its record; informational answers create no queue.

Keep source/deliverables and unaccepted evidence. [Artifact lifecycle](../../workflow/ARTIFACT-LIFECYCLE.md) still governs guarded retirement, including King of Tokyo acceptance and worker checks. A smaller record never authorizes deletion, cleanup or publication.

## 9. Gate Checklist

Every lane requires understood scope/authority, a measurable finish line, selected installed capabilities, actual required checks and honest remaining work. Informational creates no scaffolding; FAST keeps its compact record and real independent checker. Standard/Deep additionally executes all eight checks below using the full criteria in standard-intake.md:

| ID | Standard/Deep acceptance check | Required evidence |
| --- | --- | --- |
| TC-00-01 | Original wording preserved exactly | Verbatim request |
| TC-00-02 | Every requirement mapped, Unmapped: 0 | Source inventory |
| TC-00-03 | Existing answers researched first | Profile/source check |
| TC-00-04 | Questions limited to real missing decisions | Clarification record |
| TC-00-05 | Scope authority and readiness evidenced | Independent assessment |
| TC-00-06 | Full spec complete with EARS requirements | Spec verifier |
| TC-00-07 | Success criteria mechanically measurable | Acceptance criteria |
| TC-00-08 | All12 routes and owner boundaries resolved | Routing/verifier |

## 10. Common failures

Do not bulk-load skills, ask settled questions, auto-install packs, fabricate reviews, treat a green subset as full coverage, or broaden FAST to bypass risk controls. Do not regenerate accepted gates merely because a conversation resumed.

## 11. Handoff

FAST uses its compact record for applicable requirement/check/checker evidence. Standard/Deep uses the full procedure's approved spec, STATUS and gate artifacts. Absent surfaces require concrete applicability, not invented APIs, databases, UI or deployment.

## 12. References

- [Full Standard/Deep procedure](standard-intake.md) — original detailed requirements, TC-00 checks, templates and handoffs; on demand.
- [Proportionate execution](../../workflow/PROPORTIONATE-EXECUTION.md), [selection](../../workflow/SKILL-SELECTION.md), [routing](../../workflow/ROUTING-MATRIX.md), [master workflow](../../workflow/MASTER-WORKFLOW.md).
- [Worker guards](../../workflow/WORKER-GUARDS.md), [execution loop](../../workflow/EXECUTION-LOOP.md), [shared baseline](../../workflow/SKILL-BASELINE.md).
- [Selective context/learning adaptation](../../workflow/ECC-ADAPTATION.md) — heavy/recurring work only; no upstream hook install or global learning promotion.

## Global rules

The lane-aware [SKILL-BASELINE.md](../../workflow/SKILL-BASELINE.md) applies. Evidence, independent checking, authority and honest limitations remain required.
