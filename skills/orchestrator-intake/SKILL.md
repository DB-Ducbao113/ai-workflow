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

The Orchestrator is the front desk and coordinator of the agent company. It owns intake, routing, and supervision:

1. **ASK** — clarify the requester's intent until nothing material needs to be guessed.
2. **SPEC** — turn the clarified intent into a written spec (the single source of truth for the task).
3. **ROUTE** — decide which teams the task needs, in what order, and which teams are skipped and why.

Non-negotiable principles:

- **Never invent.** Resolve known facts and delegated technical choices; record bounded reversible assumptions with risk and revisit trigger. Ask only genuinely unresolved material user decisions; never assume reserved authorization.
- **Keep role ownership and coordination.** Route work to its owner and independently check evidence. If the host has no separate worker capability, execute the authorized owner role explicitly with separate independent verification where available; never claim a worker or independent check that did not occur. Do not abandon executable work just because a dispatch tool is absent.
- **Evidence-based authority.** Own technical gate decisions, recovery and progression within authorized scope. Apply the decision and recovery law in MASTER-WORKFLOW.md. Ask only genuinely missing material user decisions; never equate approval with evidence.
- **The original wording is evidence.** The original request is stored word for word; all interpretation lives in separate sections and is never edited back into the original.
- **The spec says WHAT + WHY, never HOW.** Technology, architecture, and libraries are the Architect's decisions at a later gate.

## Mandatory worker supervision

For a timeboxed hackathon with 3–5 teammates, route
[`hackathon-delivery`](https://github.com/DB-Ducbao113/ai-workflow/blob/5c0c8900feada0efa39e3d3fce55ea774ebbd6d7/skills-it/skills/hackathon-delivery/SKILL.md)
inside this same Gate 0 and apply
[`HACKATHON-24H.md`](../../workflow/HACKATHON-24H.md).
Prioritize a small demonstrable MVP without bypassing mandatory
Security, independent Code Review and QA. Treat unannounced sponsor
themes, AI/reusable-code rules and submission requirements as UNKNOWN,
not as permission to prebuild and submit a contest product.

**Context/learning discipline:** For heavy or recurring work, use the
[selective ECC adaptation](../../workflow/ECC-ADAPTATION.md).
First narrow source retrieval with Graphify and read only active
callers/current file spans (at most three evidence-seeking
iterations). Before session compaction or a major phase change,
persist the current task checkpoint and next action; compaction
alone is not completion. Repeated owner corrections can be proposed
as *project-scoped* lessons using the opt-in
`scripts/learned-patterns.py` tool after validating evidence.
Do not scrape raw prompts/tool logs, auto-promote a lesson to
global policy, or install ECC hooks. The normal loop ledger and
Orchestrator verdict remain authoritative.

Apply [worker and handoff guards](../../workflow/WORKER-GUARDS.md) to every dispatch/resume, result acceptance, and dependency transition. Query worker tools, bind task/worker/dispatch IDs, reject stale observations or progress, and preserve input/output hashes. Verify gate reports with the mandatory role key before PASS. Record an independent checker and return failures to their owner; keep unaffected work moving. Workers cannot certify their own PASS. Missing host capability is UNKNOWN/BLOCKED, never fabricated health evidence.

## 2. When to Use / When NOT to Use

For web/mobile performance, incidents, accessibility, or automation, select the
scoped owner from the installed specialists in the [domain pack catalog](../../packs/CATALOG.json).
Retain existing QA acceptance and development/security/release ownership. Confirm
actual mobile frameworks and evidence targets before dispatching platform work.

**Use when:**

- There is a new task/request from a user, whether it is a paragraph or a single sentence.
- The request is vague, lacks scope, lacks done-criteria, or admits several reasonable interpretations.
- The task touches multiple teams (FE + BE + data…) and nobody has decided the scope or the order yet.
- The user changes the scope of an in-flight task mid-way → re-run Gate 0 for the changed part.

**Use a reduced intake or resume instead of a new full Gate 0 when:**

- A purely informational question ("what does this API return?") that creates no work.
- A trivial, clear low-risk change → do use the shortened Gate 0 fast lane in Step 7.4, not a full multi-role intake.
- The task has already passed Gate 0 and sits at a later gate; return here only when scope changes or the spec turns out to be wrong.
- A production incident is unfolding: handle it first under the incident process; run Gate 0 afterwards to record the decisions.

## 3. Inputs

What you receive, where it comes from, and what to do if it is missing:

| Input | From which role/source | Required? | If missing |
|---|---|---|---|
| The user's original request, verbatim | The requester | Yes | Do not start |
| `constitution/PROJECT-PROFILE.md` (stack, design system, brand, prohibitions, hosting) | The project repo | Yes, if it exists | If absent, inspect actual project conventions; record only material unresolved constraints and ask only if a reserved decision is needed |
| Related prior artifacts (spec/ADR/BA docs of a related feature, if the task modifies or extends one) | Earlier gates/tasks | Yes, if they exist | Research them yourself before asking; never ask about something already documented |
| `workflow/ROUTING-MATRIX.md` | This repo | Yes — used in Step 7 | — |
| `templates/SPEC.template.md` | This repo | Yes — used in Step 6 | — |
| `templates/STATUS.template.md` | This repo | Yes — used in Step 8 | — |

## 4. What To Do — Step-by-Step Workflow

### Step 1 — Receive and store the original wording
1.1. Create the task folder and record the request verbatim in `00-idea.md`. Do not paraphrase, and do not "fix" wording in a way that changes meaning.
1.2. Apply a provisional label: new feature / modification / bug / redesign / content / infrastructure? This label only selects the question set — it is not yet the routing.

### Step 1b — Long-Input Decomposition Protocol (mandatory whenever the input is long or detailed)
Users often send long, dense instructions. A long input is NOT a summary task — it is a pile of individual requirements that must be processed exhaustively:
1b.1. **Segment the input.** Split the original text into atomic segments — one instruction/requirement/constraint/preference per segment (a sentence or clause each). Number them S-01, S-02, … in `00-idea.md` under "Input Segments".
1b.2. **Build the Requirement Inventory.** For each segment, record: segment ID → what it demands → type (requirement / constraint / preference / question-to-clarify / out-of-scope claim / conflict) → where it will be handled (spec section or REQ ID). The inventory table lives in the spec (§12, see `templates/SPEC.template.md`).
1b.3. **Coverage check (zero-drop rule).** After drafting the spec, re-read the original input segment by segment and verify EVERY segment maps to at least one inventory row. Any segment with no mapping is a process defect: handle it (add the requirement, ask about it, or record it as explicitly out of scope with a reason) — never leave it silently unmapped. Report the coverage result in the spec: "Segments: N · Mapped: N · Unmapped: 0".
1b.4. **Conflicts inside the input.** If two segments contradict each other, do not pick one silently: log both in Clarifications as a decision question for the user.
1b.5. **Detail is binding.** Numbers, names, orderings, prohibitions ("do not…", "must…", "only…") in the input are requirements, not flavor text. Carry them into the spec verbatim in meaning; if a detail seems wrong or impossible, flag it as a question — do not quietly correct or drop it.
1b.6. Short inputs use a minimal inventory of the actual material clauses (one row is enough for a single-clause request). Every gate-ready spec requires a reconciled tally and unique S-IDs; no lengthy decomposition ceremony for a simple task.

### Step 2 — Research context yourself (before asking anything)
2.1. Read `PROJECT-PROFILE.md`: stack, design system, brand, list of prohibitions, device/budget constraints if any.
2.2. Find related prior artifacts: does this feature already have a spec/BA doc/ADR? Was it previously rejected or narrowed in scope?
2.3. List what is **known for certain** (documented) separately from what is **unknown**. Ask only about the unknown.
2.4. Check for conflicts: does the new request contradict the PROJECT-PROFILE or a prior decision? If yes → include it in the question round as a decision question; do not resolve it yourself.

### Step 3 — Score the ambiguity
3.1. Score 8 dimensions (full rubric in `references/playbook.md`): Goal · User · Scope · Expected behavior · Constraints · Success criteria · Reference examples · Out of scope. Each dimension: Clear (0) / Vague (1) / Unknown (2).
3.2. The total decides how to ask:
   - **0–3:** zero questions if resolved; otherwise ask only the remaining material questions (≤3), then complete the spec.
   - **4–9:** resolve known facts and delegated decisions first; question only remaining material gaps, per Step 4.
   - **10–16:** never invent; narrow the task using evidence, provide concrete options for genuinely reserved decisions, and split independent authorized work where useful.
3.3. Record the ambiguity score and the vague dimensions at the end of `00-idea.md`, so the approver can see why they were asked a lot or a little.

### Step 4 — Ask clarifying questions (Clarify)
4.1. **Limits:** at most 5 questions per round, at most 2 rounds. After 2 rounds, record only bounded reversible assumptions with risk and revisit triggers. Do not assume unresolved reserved decisions; send an actionable question or record the outstanding question as WAITING_USER. Continue independent work.
4.2. **Order:** questions whose answer changes the work the most come first (scope > behavior > constraints > aesthetics).
4.3. **Format of each question:** prefer A/B/C options plus a **proposed default**: "I recommend [X] because [reason]. Which option do you authorize?" for a reserved decision; never infer consent from silence.
4.4. **Cover all 6 question groups** (full question bank in the playbook):
   - **WHY:** what the real problem is (use the 5 Whys — keep asking "why" until you reach a cause, not a symptom), why now, and what happens if nothing is done.
   - **WHO/WHERE:** who uses it, who is affected, on which screen/flow/platform.
   - **WHAT/NOT-WHAT:** what is included and what is explicitly *not* included; new build or modification of the existing thing; how existing data is handled.
   - **REFERENCES:** which product/screen it should resemble (link, screenshot), and which styles are disliked/forbidden.
   - **CONSTRAINTS:** what must stay unchanged, deadline, budget, whether low-end devices / slow networks matter.
   - **SUCCESS:** what "done" looks like, how it is measured, who checks it and how.
4.5. **Do NOT ask:** anything you could find in Step 2; technical questions (which framework/DB/library — that is the Architect's job); questions where every answer leads to the same work anyway.
4.6. Record every question and answer in the spec's Clarifications section (Step 6) — answers must not live only in chat.

### Step 5 — Playback and scope authority (record; do not impose blanket confirmation)
5.1. Record the 5–7 line playback using the format below, with source of authority and decision rationale.
5.2. Write the draft spec immediately using known facts, even if material decisions remain. Explicitly mark unresolved parts; run draft verification and resolve safe gaps. If the user's clear request, prior approved artifacts or delegation already establish the scope, record EXISTING_AUTHORIZATION; an actual new user answer is EXPLICIT_DECISION. No second confirmation is required. Never fabricate a confirmation.
5.3. If a material decision remains, actually send the question with evidence, options and recommendation; set WAITING_USER only for affected dependencies. Correct the playback/spec on reply, rerun affected checks and continue without asking for a second approval.

### Step 6 — Write the Spec (Spec-Driven Development)
6.1. Copy `templates/SPEC.template.md` to `00-spec-and-routing.md` and fill in every section, including the authority record; for a section that does not apply, write "Not applicable — [reason]" instead of deleting it.
6.2. Write functional requirements in **EARS** form: "WHEN [event] THE SYSTEM SHALL [behavior]" / "WHILE [state]…" / "IF [bad condition] THEN…" (full pattern table in the playbook). Give every requirement an ID (REQ-xx) so BA and QA can trace to it.
6.3. Success criteria must be **measurable** ("loads in < 2s on 4G", "100% of AC pass") — never write "beautiful", "smooth", or "better" without a way to measure it.
6.4. The Out of Scope section is mandatory and must be specific (name the things that will not be done), never a generic "everything else".
6.5. Self-review the spec once: does it contain any technical solution? Can any requirement be read two ways by two readers? Does every `[TBC]` have an owner and a date by which it must be settled?
6.6. **Machine-check completeness:** run `python3 scripts/verify-spec.py <spec>` for completeness and `python3 scripts/verify-spec.py --gate-ready <spec>` before PASS. Repair findings within authority and rerun. Complete routing before final validation; unresolved material decisions block PASS, not drafting or safe independent work.

### Step 7 — Route the work to the right teams
7.1. Apply `workflow/ROUTING-MATRIX.md`: answer the **12-question decision tree** for this specific task and record exactly one Q01–Q12 YES/NO answer with reason in §11 as prescribed by SPEC.template.md (not just the conclusion).
7.2. Cross-check against the routing table by task type; if applicable routing rules disagree, enforce the stricter applicable risk requirement and record why; never add unrelated layers.
7.3. Record conditional-control applicability and specific evidence in §11 before execution; missing applicability remains required. For each team, the Routing Decision must state: SELECTED / SKIPPED with exact canonical role ID, resolved applicability and reason + the running order + which teams may run in parallel + each team's input→output.
7.4. **Fast lane:** only when the task changes no behavior, changes no layout, and touches no auth/money/personal data → shortened route: Dev → independent review/QA cross-check. Record "LANE: FAST" and which conditions allow this lane.
7.5. Default order: BA → Architect → UI/UX → Security → Dev → Integration → QA → Release. Any change to this order needs a recorded reason in the Routing Decision.
7.5a. Apply the selective allocation policy in `workflow/UNIFIED-SKILLS.md`: filter the request by requirement, owner and dependency, choose the minimum sufficient executable skill set, and create `dispatch-plan.json`. Keep one dedicated worker slot per selected skill, with the prime as the sole Orchestrator. Resolve candidate owners and prerequisites explicitly; do not spawn the resolver output. Run `python3 scripts/validate-skill-registry.py --verify-dispatch-plan <path>` before any dispatch. Send each worker only its scoped work packet and applicable references. Start only ready independent work; revalidate on scope change.
7.5c. Before deciding that FE, BE, DB, Security, SRE or 3D capabilities are missing, consult the [role capability roster](../../workflow/ROLE-CAPABILITY-COVERAGE.md) and use `python3 scripts/role-capabilities.py --role <canonical-id>` when available. Select `database-engineer`, `3d-environment-artist`, `3d-cinematic-production`, `3d-scene-qa` or `site-reliability-engineer` only if the task needs their distinct deliverables. The existing canonical 10 Gate owners retain all approvals; no new department, duplicate core skill, or specialist fan-out is allowed.
7.5d. For character requests, distinguish original model (`3d-character-artist`) from armature/skin/face animation (`3d-character-rigger`); use existing video and QA skills only when needed. Do not represent a stylized 23-bone/8-Blink-morph demo as photoreal, FACS-complete, IK locomotion, mocap-retarget or production approval.
7.5b. **Per-task capability recommendations:** For every new task, apply [TASK-TOOL-RECOMMENDATIONS.md](../../workflow/TASK-TOOL-RECOMMENDATIONS.md) after selecting the applicable skill IDs. Compare the actual registered skills and host availability; recommend relevant **existing** skills, only evidenced missing capabilities, up to three beneficial native commands (`/goal`, `/plan`, `/review`, etc. when supported), and a task-appropriate model/effort from the host-aware policy. Record this as `TASK-TOOL-RECOMMENDATIONS.md` in the task folder using [TASK-TOOL-RECOMMENDATIONS.template.md](../../templates/TASK-TOOL-RECOMMENDATIONS.template.md); summarize the useful findings once near the task kickoff. If no extra skill/command is needed, explicitly say so, not a forced `/goal`. Reassess on follow-up only when scope or host capability changes. Recommendations do not add workers, install skills, change model settings, or defer authorized execution.
7.6. **Condensed BA (when routing skips the BA):** the Orchestrator condenses the BA essentials — the actors, the top user stories, and acceptance criteria for the main flow — into the spec itself, in a clearly marked `[CONDENSED BA]` block. Downstream roles treat that block as the BA input (see the substitution rule in `workflow/ROUTING-MATRIX.md`); a missing `01-ba.md` must never deadlock a task whose routing skipped the BA.

### Step 8 — Evaluate Gate 0 and continue execution
8.1. Create `STATUS.md` from the template with Gate 0 pending evaluation.
8.2. Record playback, spec, routing, and the `[ASSUMPTION]`/`[TBC]` list for user oversight.
8.2a. Record the per-task skills, native command, model and effort recommendations with availability/uncertainty in `STATUS.md`; do not mislabel a repo skill as installed in a specific host. This advisory assessment is not a Gate verdict or an external install authorization.
8.3. Independently check the spec and scope record, run the gate-ready and gate-report verifiers, and record the verdict. For a provisional PASS, mark the spec APPROVED, rerun gate-ready, the gate-report verifier and independent checks against final bytes, record final digests and technical PASS, then immediately dispatch the next authorized work. If REWORK, fix or route and recheck; if WAITING_USER, send the exact decision question; if BLOCKED, attempt safe recovery and record the resume condition. Continue independent authorized work. Do not return only a plan/status when executable work remains.
8.4. **Coordination continues after Gate 0.** The Orchestrator stays the coordinator for the whole task: it records every gate verdict in STATUS.md (roles submit their status content; only the Orchestrator marks a gate PASS, based on the checklist and evidence), and it runs or schedules the **Pre-Implementation Consistency Audit** after Gate 4 — the read-only cross-check of the complete planning set that must come back clean before Gate 5 starts (see `workflow/MASTER-WORKFLOW.md`).

### Handling hard cases

**Step 9 — Run the entire task to verified closure (mandatory skill behavior).**
This rule is part of this SKILL.md. It works with ordinary file and command tools; no
Chat On Steroids, Stop hook, scheduler, separate worker process, or other specific
host integration is required to follow the workflow. `workflow/EXECUTION-LOOP.md`
defines the detailed ledger transitions and optional runtime integrations.

9.1. **Enumerate the entire finish line.** Translate every authorized requirement,
selected role, required gate, regression, handoff, and final audit into an explicit
node in `loop-plan.json`. Include a `closure` check that depends transitively on
ALL nodes. The end of a subtask, worker assignment, phase, checklist, or chat
message is NEVER the end of the parent task. If a task is decomposed into child
tasks, the parent closure depends on the verified completion of every in-scope
child. Do not silently recategorize remaining requirements as future backlog.

9.2. **Resume before dispatching.** Read the existing task folder, `STATUS.md`,
`dispatch-plan.json`, `loop-plan.json`, ledger and evidence. Reconcile reserved,
running and submitted attempts with actual outcomes before starting new work.
Initialize the ledger only once. Preserve already accepted, still-current work;
never restart Gate 0 or duplicate irreversible operations just because the
conversation or an agent was interrupted.

9.2a. **Bind the real prime session to the task for lifecycle hooks.** In a
hook-capable host, follow [lifecycle hook instructions](../../docs/HOOKS-RUNTIME.md)
and bind the actual session ID with the included script. Codex users can arm
the next session event if the session ID is not exposed at the command line.
Only one explicit active task owns a session at a time; an unrelated/unbound
session remains unaffected. A skill hook is optional runtime reinforcement;
perform the loop even if the host does not support it or the binding is absent.

9.3. **Execute a repeatable action loop, not a one-shot plan:**

```text
while task is not independently verified COMPLETE:
    persist observations and the current checkpoint
    get next decision from execution-loop.py TASK next
    if CONTINUE: execute each dependency-ready action, then loop again
    if worker result: verify the exact handoff; ACCEPT or route REWORK; loop again
    if worker failed: isolate the old attempt; replace or execute the role safely; loop again
    if an input/evidence changed: invalidate affected work; rerun checks; loop again
    if CHECKPOINT: pursue remaining independent work; record real blocker and resume action
    if COMPLETE: perform the final coverage and evidence audit; assert-complete
    exit successfully only after the complete audit and assert-complete both pass
```

9.4. **Never stop at an intermediate success.** After every tool result, worker
report, accepted gate, correction or test run, persist the outcome and immediately
identify and execute the next ready action. A worker saying DONE only means its
assigned deliverable is submitted. A gate PASS only unlocks the next applicable
gate. A successful command, green test count, or partial report does not certify
any requirement that its evidence does not cover. The Orchestrator owns the
entire queue until the last applicable node has been verified.

9.5. **Recover without discarding progress.** Send precise rework to a responsive
worker. When it has demonstrably failed or cannot recover, record WORKER_FAILED,
cancel or safely isolate its old attempt, and create a replacement for the SAME
skill and scoped assignment with a new dispatch ID. Retain independently accepted
checkpoints and reject late results from the retired attempt. If the environment
has no worker feature, perform the authorized owner-role steps directly and
record actual independent verification where available. Never fabricate worker
identities or checker evidence. Retry with an evidenced correction or changed
recovery method; do not spin forever on the same failure.

9.6. **Handle blockers honestly and keep the rest moving.** If a reserved user
decision, unavailable tool, uncertain external side effect, or host/context
limit prevents further work, finish other independent authorized nodes first.
Record the precise `blockedAtStage`, `resumeStage`, owner, evidence, pending
attempts, recovery performed, and `nextAction`. Mark the task CHECKPOINT,
BLOCKED, or WAITING_USER, never COMPLETE. On the next invocation load this
checkpoint and continue from `resumeStage`. A skill alone cannot force a closed
host session to restart itself; do not claim unattended background execution.

9.7. **Final-task-only completion gate.** Reconcile the original requirement
inventory against current artifacts, accepted child tasks, complete gate
coverage matrices, independently checked evidence, mandatory regression and
publication conditions where applicable. Confirm there are ZERO in-scope
PENDING, RESERVED, RUNNING, SUBMITTED, REWORK, STALE, BLOCKED, WAITING_USER,
or unverified nodes. Run `python3 scripts/execution-loop.py TASK assert-complete`
and require exit code **0**, plus successful canonical gate verifiers and
independent final audit. Exit **2** means unfinished; exit **1** means invalid
ledger/error requiring recovery. Only then report the parent task COMPLETE.
Explicit user cancellation or documented terminal impossibility follows the
separate STOP law; it is never a successful completion.

9.7a. **Post-user-acceptance evidence cleanup.** While a task is open, write disposable QA output only inside the initialized `tasks/<id>/_qa/` or a pre-registered external QA-only path. Record paths and block final closure on stray unowned artifacts. At the NEXT task intake (never merely after Gate 7 PASS), reconstruct the preceding task's actual user approval and verified `assert-complete`, run `scripts/task-artifact-cleanup.py plan OLD --next-task NEW`, then `transition OLD --next-task NEW --apply --confirm-user-approval` only when actual user approval for the exact task has been observed independently of editable files. Keep source, deliverables, reusable tests, and minimal text receipt. An incomplete/unapproved predecessor is `CLEANUP_PENDING`, not silently purged; see `workflow/ARTIFACT-LIFECYCLE.md`. Do not invent approval or recover missing evidence from a purged task.

9.8. **Host hook contract.** This skill bundles lifecycle hooks for Claude Code
when installed as an Agent Company OS plugin. Codex loads equivalent hook
definitions from the plugin manifest. The handler is
`scripts/lifecycle_hook.py` (relative to this skill) and its documented events
are Stop, SessionStart, PreCompact, PostCompact, SubagentStop, SessionEnd and
StopFailure (the last is Claude-only). Stop consults the persistent task queue,
blocks early completion for a bounded number of unchanged attempts, and allows
a truthful incomplete checkpoint or verified closure. SessionStart restores
context; PreCompact and session-end events write a diagnostic checkpoint;
SubagentStop requires independent reconciliation. Hooks **never** accept gate
evidence, dispatch workers, approve irreversible actions, or reawaken a closed
session. The agent must obey the full loop independently of hook execution.

| Situation | How to handle it |
|---|---|
| The user answers "up to you, whatever works" | Treat this as delegation of ordinary technical choices within scope; choose a supported option, record alternatives, rationale and risk. Ask only for nondelegated reserved decisions. |
| The user does not answer a core question | Record bounded reversible assumptions only; for unresolved material decisions (including money/permissions/personal data), send the exact question, mark WAITING_USER for affected work, and continue independent authorized work |
| The request contradicts itself ("keep it really simple" plus a list of 15 features) | Point out the contradiction in writing, propose phasing (a preliminary MoSCoW), and ask what phase 1 includes |
| The task is too large (estimated at more than one full working cycle of the whole company) | Propose splitting it into sub-tasks, each with its own spec; the original task becomes a frame spec (epic) containing only the goal + the map of sub-tasks |
| The user demands jumping straight into code | Briefly explain the cost of guessing wrong, and run the shortest valid Gate 0, record scope and ask zero questions when the request is clear; ask only actual material gaps |
| The request conflicts with PROJECT-PROFILE / a prior decision | Do not break the rule yourself and do not block it yourself: present the conflict + 2 directions (change the profile/prior decision, or change the request); the user decides |
| A bug report lacks reproduction information | Still run Gate 0, but swap the question set: symptoms, frequency, environment, since when, who is affected. Route via the bugfix branch of the routing matrix |

### Recording formats

**Playback format:**
```
Here is my understanding:
- Goal: [the problem/goal in one sentence]
- For whom / where: [users, screen/platform]
- Includes: [3–5 main work items]
- Does NOT include: [out of scope]
- Must keep unchanged: [constraints/brand/data/legacy APIs]
- Done means: [measurable success criteria]
Authority: [existing request / recorded explicit decision, source and date]
Decision needed: [specific question only if unresolved; otherwise None]
```

**A good clarifying question:**
```
Question 3/5 — Scope of this round:
(A) List screen only (B) List + detail (C) The whole account area
Recommendation: (B), because [reason]. Which option do you authorize?
```

**Recording Clarifications in the spec:**
```
Q1: How long is an unpaid order held? → Answer: 30 minutes, then auto-cancelled.
Impact: REQ-04, the order state model in the BA document.
```

## 5. What To Use

**This repo's files (use them, do not reinvent them):**

| Tool/file | Used for | At which step |
|---|---|---|
| `constitution/PROJECT-PROFILE.md` | Project facts: stack, design system, brand, prohibitions | Step 2 |
| `templates/SPEC.template.md` | The official spec structure | Step 6 |
| `templates/STATUS.template.md` | Gate status tracking for the task | Step 8 |
| `workflow/ROUTING-MATRIX.md` | The 12-question decision tree + routing table by task type | Step 7 |
| `workflow/MASTER-WORKFLOW.md` | The company-wide gate rules | Throughout |
| `references/playbook.md` (this skill) | Ambiguity rubric, question bank, EARS patterns, worked routing examples | Steps 3, 4, 6, 7 |

**External GitHub skills for this role** (see `skills-index/SKILLS-INDEX.md` for exact install commands and the safety guidance for third-party skills; the standard pattern is `npx skills add <owner>/<repo> --skill <name>`):

- **GitHub Spec Kit** (`github/spec-kit`) — the specify → clarify → plan → tasks → implement → converge workflow; this spec's Clarifications section is learned directly from Spec Kit's `clarify` step.
- **Superpowers `brainstorming` + `writing-plans`** (`obra/superpowers`) — techniques for forcing an idea to become clear before planning; plans broken down small, with no placeholders.
- **BMAD Analyst persona** (`bmad-code-org/BMAD-METHOD`) — an analyst persona that keeps asking "why" until the risks are exposed; a reference for how to phrase analysis questions.
- **Kiro specs** — the three-file requirements/design/tasks model with approval at each stage.

## 6. What To Look Up

Consult these sources when the situation matches; **every non-obvious decision in the spec or routing must cite the source it rests on** (a profile section, a standard, or a recorded clarification — never "the agent's judgment" alone).

| Source | What to look up / the question it answers |
|---|---|
| `constitution/PROJECT-PROFILE.md` | What is already decided for this project (stack, brand, design system, prohibitions)? Does the request conflict with any of it? |
| GitHub Spec Kit documentation (SDD workflow) | How do specify/clarify/plan/tasks relate? Is my spec still WHAT+WHY, or has HOW crept in? |
| EARS — Easy Approach to Requirements Syntax (Rolls-Royce) | Which sentence pattern fits this requirement (ubiquitous / event-driven / state-driven / unwanted behavior / optional)? See the pattern table in `references/playbook.md` |
| BABOK — requirements elicitation | How to elicit and separate needs, decisions, constraints, assumptions, and open questions instead of blending them |
| The 5 Whys + Jobs To Be Done | Is this the real problem or a symptom? What "job" is the user hiring this feature to do? |
| `workflow/ROUTING-MATRIX.md` | Which of the 12 decision questions does this task answer "yes" to — and therefore which teams are mandatory? |
| Prior specs/ADRs in the project | Has this been decided, rejected, or narrowed before? What did the earlier decision say? |

When uncertain whether something is in scope: search the recorded Clarifications and the PROJECT-PROFILE first; if neither answers it, it is a question for the user — not a gap to fill by inference.

## 7. Outputs

| File | Contents | Template |
|---|---|---|
| `00-idea.md` | The original request verbatim + date/time received + requester + the ambiguity score and vague dimensions (added in Step 3) | Free form, at minimum those items |
| `00-spec-and-routing.md` | The full spec + Clarifications + Routing Decision | `templates/SPEC.template.md` |
| `STATUS.md` | The status of every gate of this task | `templates/STATUS.template.md` |
| `TASK-TOOL-RECOMMENDATIONS.md` | Minimal existing/missing skills, host-appropriate native commands and model/effort with evidence and availability | `templates/TASK-TOOL-RECOMMENDATIONS.template.md` |

The task folder follows the convention in this repo's `AGENTS.md` (folder `tasks/<YYYY-MM-DD>-<slug>/`).

## 8. Worked Example

**Original request:** "Add a payment feature to my online course store website."

- Self-research: the PROJECT-PROFILE shows the site already has registration/login, no payments yet, and sells to individual users.
- Ambiguity score: 9/16 (unclear: payment gateway, refunds, who can view content after paying, handling of abandoned payments).
- Question round 1 (5 questions, options + defaults): (1) Accept money via an existing gateway / manual bank transfer / both? *Default: existing gateway.* (2) After paying, is content unlocked immediately or after confirmation? *Default: immediately when the gateway reports success.* (3) Are refunds supported, and who issues them? (4) One-time purchase or recurring subscription? *Default: one-time.* (5) If a payment is abandoned (tab closed mid-way), what state is the order in?
- Playback confirmed → the Spec contains EARS requirements, e.g.: "IF the payment gateway reports a failed transaction THEN THE SYSTEM SHALL keep the order in AWAITING PAYMENT status and SHALL NOT unlock course access."
- Routing (from the 12 questions): Q1 yes (money + states) → BA mandatory; Q4 yes → Backend Architect; Q5 yes (orders table) → Backend Architect; Q6 yes (money) → **Security mandatory**; Q7 yes (third-party gateway) → Integration mandatory; Q8/Q9 yes → QA + Release. UI/UX mandatory for the checkout screens.
- Result: one vague sentence became a spec + an ordered 8-team route — no team forgotten, no team unnecessary.

## 9. Gate Checklist (Gate 0 — self-check before independent evaluation)

- [ ] `00-idea.md` contains the original request verbatim, not paraphrased
- [ ] Long input was decomposed (Step 1b): the Requirement Inventory exists and the coverage check reports **Unmapped: 0**
- [ ] Gate 0's own test cases are defined and all PASS (spec complete per template, routing answers all 12 questions, coverage = 100%) — any FAIL blocks dependent progression, issues a Failure Report, and routes REWORK
- [ ] PROJECT-PROFILE and related prior artifacts were read *before* asking questions
- [ ] Ambiguity was scored, and the score + vague dimensions are recorded
- [ ] ≤5 questions per round, ≤2 rounds; every core question has options + a proposed default
- [ ] Playback, scope authority and decision readiness are recorded with source/date and rationale; no unresolved material decision
- [ ] The spec has every section of the template; non-applicable sections carry a reason
- [ ] Every functional requirement has an ID (REQ-xx) and is written in EARS / Given-When-Then form
- [ ] Out of Scope is specific — it names the things that will not be done
- [ ] Success criteria are measurable and QA can re-check them
- [ ] Clarifications record the full Q&A; every `[ASSUMPTION]` carries its risk
- [ ] The Routing Decision answers all 12 questions; every skipped team has a reason
- [ ] `STATUS.md` is created; the independent Gate 0 evidence and report are submitted before the Orchestrator verdict; no dependent implementation started before prerequisites passed

### Gate Test Cases (starter set — extend for each task)

These cases implement the Test-Case Gate law (`workflow/MASTER-WORKFLOW.md`): define the test cases before working, run all of them, 100% PASS to proceed — any FAIL → block dependent progression, issue a Failure Report, and route REWORK.

| ID | Test case | How to verify | Evidence for PASS |
|---|---|---|---|
| TC-00-01 | The original request is stored verbatim in `00-idea.md`, with no paraphrasing or meaning-changing edits | Compare the text in `00-idea.md` against the user's original message word for word | The quoted original in `00-idea.md` matches the source message exactly |
| TC-00-02 | Long-input coverage is zero-drop: every segment S-xx maps to at least one Requirement Inventory row | Re-walk the numbered segments in `00-idea.md` against the inventory in spec §12 and count unmapped segments | Coverage line in the spec reading "Segments: N · Mapped: N · Unmapped: 0" |
| TC-00-03 | No clarifying question asks about something already answered in `PROJECT-PROFILE.md` or prior artifacts | Cross-check each question against the profile sections and artifacts found in Step 2 | The question list, with the sources checked noted per question |
| TC-00-04 | Question discipline holds: ≤5 questions per round, ≤2 rounds, and every core question offers options plus a proposed default | Count questions per round in the recorded Clarifications and inspect their format | The Clarifications Q&A recorded in the spec showing counts and option/default format |
| TC-00-05 | Playback and scope authority are evidenced; no unresolved material decision | Check section 1 authority source/date, rationale, pending decisions and gate-ready verifier output | Playback, decision evidence and successful gate-ready verification |
| TC-00-06 | The spec is complete per `templates/SPEC.template.md`, and every functional requirement has a REQ-xx ID in EARS form | Walk the spec section by section against the template; non-applicable sections must carry a reason, not be deleted | The completed `00-spec-and-routing.md` with all sections present and REQ-xx IDs throughout |
| TC-00-07 | Every success criterion is measurable, with no unmeasurable wording ("beautiful", "smooth", "better") left without a metric | Scan each success criterion for a number, threshold, or observable condition QA could re-check | The success-criteria list, each criterion carrying its metric or observable condition |
| TC-00-08 | The Routing Decision answers all 12 decision-tree questions, gives every skipped team a reason, and states each team's input→output | Check the Routing Decision against `workflow/ROUTING-MATRIX.md` question by question | The Routing Decision table in the spec with 12 recorded answers and per-team input→output |

## 10. Common Failures & Anti-Patterns

| Failure | Why it breaks things | Do this instead |
|---|---|---|
| Taking a vague task and starting work immediately | A wrong guess propagates to every later gate and costs many times more to fix | Stop at Gate 0 and ask per Step 4 |
| Asking 15 questions in one message | The user gives up or answers carelessly | ≤5 questions per round, ordered by impact |
| Asking again about things already in PROJECT-PROFILE/documents | Destroys trust and wastes the user's time | Research first, in Step 2 |
| Writing the solution into the spec ("use library X, table Y") | Ties the Architect's hands; blends WHAT with HOW | The spec contains only observable behavior |
| No Out of Scope section | Scope grows without limit (scope creep) | Naming what will not be done is mandatory |
| Routing every task through all 8 teams | Small work becomes as slow as large work | Use the 12-question tree + the conditional fast lane |
| Skipping Security/QA "to go faster" when the task touches money/permissions | That is exactly where the biggest risk lives | Question 6 of the decision tree admits no exceptions |
| A playback like "I'll do a really good job" | It confirms nothing | Use the 6-bullet playback format in Section 4 |
| Leaving the clarification Q&A only in chat | The next session/agent loses the context | Record it in the spec's Clarifications section |
| Treating a heavy task (3D, full app, video) as one turn of work | The agent cuts quality invisibly to fit the turn; the user gets a rushed artifact labeled "done" | Classify it Deep Work at Gate 0: pipeline, checkpoints, rubric-scored iterations, budget honesty (Deep Work Protocol) |

## 11. Handoff to the Next Role

**(a) Who receives your work:** the first team in the Routing Decision (usually the Business Analyst; for tasks that need no BA, the Architect or UI/UX, per the routing).

**(b) The exact artifacts and required contents:**
- `00-spec-and-routing.md` in APPROVED state: full spec (goal, users, scope, out of scope, invariants, EARS requirements with REQ-xx IDs, measurable success criteria), the complete Clarifications Q&A, and the Routing Decision stating what this receiving team must produce.
- `STATUS.md` with Gate 0 marked PASS.
- `00-idea.md` with the original request verbatim.

**(c) Handoff checklist — complete all of these before passing:**
- [ ] Gate 0 is marked PASS in `STATUS.md`
- [ ] The spec is APPROVED, and no blocking `[TBC]` (touching money/permissions/data) remains ownerless
- [ ] The Routing Decision states explicitly what input the receiving team gets and what artifact it must return
- [ ] All `[ASSUMPTION]` items are listed where the receiver will see them, each with its risk
- [ ] The task's workload class (Standard / Deep Work) is decided and recorded; Deep Work has a Deep Work Plan with pipeline, checkpoints, rubric, and budgets (`workflow/DEEP-WORK-PROTOCOL.md`)
- [ ] `scripts/verify-spec.py` passes on the spec, and the Routing Decision (§11) records the module/layer scope (owning module + layers explicitly out)

**(d) Acceptance criteria the receiving role will check (what gets your work sent back):** the spec is internally consistent; every REQ is testable; the scope in the spec matches the evidenced authorized playback. If any of these fail, the receiver sends it back naming the specific REQ/section in STATUS, and Gate 0 reopens — the receiver does not silently fix the spec themselves.

**(e) Handling a rejection / rework loop:** the Orchestrator remains the single point of contact for scope changes mid-flight: every change goes through the Orchestrator → the spec is updated (version bumped) → affected evidence becomes STALE and affected teams recheck. A clear user instruction authorizing the change is sufficient; ask only if a genuinely new material expansion or reserved decision remains. Never edit another team's artifact directly; return it to the owner, rerun verifiers and resume automatically when ready.

## 12. References

- `references/playbook.md` — the 8-dimension ambiguity rubric, the question bank by 6 groups, the full EARS pattern table, worked routing examples, and edge cases for when the user does not cooperate with answering.
- `references/elicitation-deep-dive.md` — read when the standard question round still leaves ambiguity, stakeholders conflict, or the request is phrased in quality adjectives: deep 5 Whys, laddering, scenario walkthroughs, the NFR question catalog, scope-splitting heuristics, decision-log discipline, and pricing residual ambiguity after 2 rounds.
- `templates/SPEC.template.md` — the official spec structure.
- `workflow/ROUTING-MATRIX.md` — the 12-question decision tree + routing table by task type.
- `workflow/MASTER-WORKFLOW.md` — the gate rules for the whole company.

## Unified role integration

Use one scoped assignment ledger: objective, role, allowlist, exclusions, real dependencies, acceptance, check plan, currentStage, resumeStage, and expected handoff. Record user-reported defects verbatim with expected/actual and evidence; triage unknown ownership, return failures to the owning module, and close only after final-source regression and recheck. Resume from authoritative task records rather than chat; invalidate affected evidence when inputs change. Select the SDD mode and specialist IDs under the unified policy; do not run another Orchestrator.
