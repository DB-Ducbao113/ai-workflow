# SKILL BASELINE — rules shared by every core skill

## Applicable artifact form

Apply [proportionate execution](PROPORTIONATE-EXECUTION.md) before the Standard/Deep file/ledger rules below. Informational answers create no scaffolding. Eligible FAST uses one record for applicable scope/spec/status/handoff/checker substance; separate named Standard files and a loop ledger are not prerequisites. This sets artifact form, never an exemption from risk controls, independent review, changed-input checks or stronger project instructions.

Every core skill inherits these rules. A skill's `SKILL.md` remains authoritative for its own gate specifics; if a global rule and a gate-specific rule conflict, the stricter applicable risk/safety rule wins, and the conflict is recorded. This file replaces the repeated tail blocks in the core skills.

## 1. Assignment ledger

Use one scoped assignment ledger per worker/check node: objective, role/skill ID, allowlist, exclusions, real dependencies, acceptance, check plan, `currentStage`, `resumeStage`, and expected handoff. One skill = one worker slot. A worker's DONE message means its assigned deliverable is submitted, not that the parent gate PASSed.

## 2. Evidence and acceptance

- Report raw command output, artifacts, and reproducible commands; do not substitute a summary for evidence.
- Maker ≠ checker. A worker cannot certify its own PASS; independent review/checks are required where the gate says so.
- A green test, partial report, or tool success does not cover a requirement its evidence does not cover.
- When inputs/artifacts change, mark affected evidence STALE and rerun the affected checks. Resume from authoritative records, not chat memory.
- Never fabricate worker identities, checker evidence, approvals, or PASS results. Missing capability is UNKNOWN/BLOCKED.

## 3. Execution closure

The unit of completion is the entire authorized task, not a worker, tool response, gate, progress report, or chat turn. Enumerate the finish line (requirements, selected skills, gates, regression, handoffs, final audit) and make closure depend transitively on every node. Never silently recategorize remaining work as backlog. A subtask/phase/checklist end is not parent-task end.

If blocked, record `blockedAtStage`, `resumeStage`, owner, evidence, pending attempts, recovery performed, and `nextAction`; mark CHECKPOINT/BLOCKED/WAITING_USER, never COMPLETE. Continue independent authorized work. Final closure requires the execution-loop audit/assert command to pass and all applicable gate verifiers to succeed.

## 4. Artifacts and cleanup

- Disposable QA/output artifacts go only in the Orchestrator-assigned, registered scope (`tasks/<task-id>/_qa/` or an approved external QA-only directory). Do not scatter them in source, deliverables, other task folders, or system directories.
- Preserve raw evidence through technical verification, acceptance, and the next-task transition. A reusable regression test/golden must be integrated before gate acceptance; it is not ephemeral.
- Only the prime may run scoped cleanup at a verified transition. Do not broad `git clean`, `rm -rf`, or delete prior evidence during an active gate. An incomplete/unapproved predecessor is `CLEANUP_PENDING`, not silently purged; see `workflow/ARTIFACT-LIFECYCLE.md`.
- Keep source, deliverables, reusable tests, and a minimal text receipt. Do not invent approval or recover missing evidence from a purged task.

## 5. SDD mode and specialists

- Choose the SDD mode at intake and record it. If the project uses Spec Kit, use its actual initialized artifacts/commands; otherwise use the canonical OS spec/templates. Do not install/initialize Spec Kit merely because a specialist is selected, and do not create duplicate SDD/status/product-acceptance artifacts.
- Specialists contribute evidence to the canonical owner's gate; they have no separate gate authority, independent acceptance, or publication right. A specialist PASS is evidence for its assigned checks, not the gate verdict.
- Do not run another orchestrator. Only the prime dispatches/accepts workers and records gate verdicts. User decisions and publication permissions remain reserved.

## 6. Handoff rules

- No artifact, no handoff. If the sender's artifact is missing/incomplete against the receiver's checklist, the receiver sends it back; it does not start.
- Receivers check, senders prove. The sender completes the handoff checklist against the acceptance criteria the receiver will apply.
- Defects return to the owning role (business rule → BA, contract → architect, visual → UI/UX, code → developer), never fixed silently by the finder.
- The spec is the spine: every artifact references requirement/AC IDs. `STATUS.md` is the board; only the prime records verdicts. Other roles submit status/evidence, they do not mark their own gate PASS.
- A return must cite the specific IDs/section that failed. Rework updates the owner's artifact (version bump/changelog as required), then reruns the affected checks.