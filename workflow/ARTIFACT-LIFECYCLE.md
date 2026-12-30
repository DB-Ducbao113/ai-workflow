# QA artifact lifecycle and post-acceptance cleanup

## Implemented King of Tokyo whole-task retirement (2026-12-28)

The guarded implementation is `scripts/retire-accepted-task.py`. The
Orchestrator **must invoke it during the same closure operation**, not on the
next day's task. It never infers acceptance from dates or a COMPLETE heading.

```bash
python3 scripts/retire-accepted-task.py --repo '/path/to/King Of Tokyo' --scan
python3 scripts/retire-accepted-task.py --repo '/path/to/King Of Tokyo' --task <task-id>
python3 scripts/retire-accepted-task.py --repo '/path/to/King Of Tokyo' --task <task-id> --apply --confirm-user-approval --confirm-workers-quiescent
```

The last command is permitted **only after** the actual user accepts that
specific task, all applicable gates PASS, all workers are quiescent, reusable
artifacts have been moved into product locations, and task dependencies are
cleared. The task must have `STATUS.md` with `Technical closure: COMPLETE` and
`Worker state: QUIESCENT`, task-specific `APPROVAL.md` with the actual approval
source/quote, and `RETIREMENT-READY.md` with `Gate verification: PASS`,
`Deliverables preserved: YES`, `Dependencies cleared: YES`,
`Workers inactive: YES`, and `Ledger verification: PASS`. Existing canonical
ledgers must additionally pass the real `execution-loop.py assert-complete`
check. The tool refuses partial ledgers, symlinks, missing records, and blocked
states. It writes an external receipt in `tasks-archive/` and deletes the exact
task directory using descriptor-relative operations. `--scan` and default
per-task invocation are read-only. A blocked preflight is `RETIREMENT_PENDING`.

This is an **Orchestrator-invoked closeout operation**, not a background daemon
or a retroactive license to delete historical tasks without acceptance.

**King of Tokyo task-directory retention override (2026-12-26 user directive):**
After a task is genuinely complete, independently verified, and accepted, the
Orchestrator must also retire its entire `tasks/<task-id>/` working directory,
not merely delete screenshots. First move any approved deliverables, reusable
tests, product code, and indispensable records out of that task directory to
their canonical project locations. Write a concise closure receipt outside the
directory (for example `tasks-archive/<task-id>.md`, containing status,
verification summary and paths to retained deliverables), then delete the task
directory after confirming there are no active workers, blocked gates, pending
rework, or references that still depend on files inside it. Never interpret a
status heading saying “complete” as sufficient proof of closure. A cancelled
or abandoned task requires an explicit disposal decision; it is not a completed
task. The QA-only cleanup command below does not retire whole directories;
use the separately implemented guarded `retire-accepted-task.py` closeout tool.
It is Orchestrator-invoked, not a background scheduler. This override applies to King of Tokyo task
folders; other projects retain their original minimal-record policy.

**2026-12-28 clarification:** For King of Tokyo, retire an accepted, fully
verified task at closure rather than waiting for the user to request cleanup or
for a subsequent task intake. Use the dedicated guarded retirement tool above;
report `RETIREMENT_PENDING` when its checks fail. A task with any unresolved
gate, missing acceptance, active worker, or retained dependency is ineligible.

**Mandatory closeout gate (King of Tokyo):** `TASK_CLOSED` is forbidden while
`tasks/<task-id>/` still exists after acceptance. The Orchestrator MUST run
retirement in the same closeout operation, verify that the exact directory is
absent, and include the external receipt path in its report. If retirement is
blocked or the safe retirement implementation is unavailable, the outcome MUST
be `RETIREMENT_PENDING`, never `COMPLETE` or `CLEANED`. This requirement cannot
be waived by a worker, a passing QA report, or opening another task. Preserve
product source, approved deliverables, reusable regression tests and essential
audit information before deletion. Do not use a generic recursive deletion
command as a substitute for a guarded, verified retirement operation.

**Canonical policy.** Applies to every Orchestrator, implementation worker, QA worker, specialist, CI runner and report generator. This policy does not replace Gate 7 or the [execution loop](EXECUTION-LOOP.md). Deleting evidence is forbidden while a task is open, in rework, not independently verified, pending acceptance, or while an active worker can still write into its QA directories.

## State machine

```text
King of Tokyo: TASK_IN_PROGRESS → QA_EVIDENCE_NEEDED → TECHNICALLY_COMPLETE
  → USER_APPROVED → RETIREMENT_PREFLIGHT → RETIRED → TASK_CLOSED

Other projects: TASK_IN_PROGRESS → QA_EVIDENCE_NEEDED → TECHNICALLY_COMPLETE
  → USER_APPROVED → NEXT_TASK_OPENED → CLEANUP_PREFLIGHT → CLEANED

REWORK / BLOCKED / WAITING_USER / ACTIVE_WORKER
  → RETAIN_EVIDENCE, DO_NOT_CLEAN
```

`TECHNICALLY_COMPLETE` alone does not authorize cleanup. Approval alone does not authorize cleanup. Merely opening another chat is not a new task. **For King of Tokyo, actual acceptance plus complete verified gates triggers immediate whole-task retirement; no next-task intake is required.** For other projects using the legacy QA-only cleanup command, both task-specific acceptance and a real next-task intake remain required. The user has authorized the general cleanup policy; do not ask for a second cleanup approval once the applicable task-specific conditions are established. Store the source of actual user acceptance instead of fabricating consent. If a task is unfinished but the user opens a separate task, retain its evidence until it is accepted or explicitly disposed of under its own authorized decision.

## Artifact classes and owner

| Class | Examples | Location | After user acceptance + new task |
|---|---|---|---|
| QA ephemeral | screenshots, videos, recordings, test-result JSON, junit, trace, logs, simulators' extracted views, xcresult, fixture binary, benchmark datasets generated only for QA, temporary report/export | **`tasks/<task-id>/_qa/`** or explicitly registered fresh external QA-only scope | **DELETE**, after guards pass |
| Runtime state | `dispatch-plan.json`, `loop-plan.json`, `loop-state.json` for **that closed task** | task folder until ledger closure | **DELETE**, after verified completion; terminal `STATUS.md` and text receipt remain |
| Product source and reusable tests | source code, Flutter/Swift/Kotlin components, reusable regression tests or test helpers deliberately integrated in project | project source/test tree, **never in QA scope** | **KEEP** |
| Final deliverables | approved files, final documents, final release package, approved design, final reports and customer-visible media | `deliverables/`, repo source or user-specified destination | **KEEP** |
| Minimal closure record | `STATUS.md`, original requirements/spec, user approval quote/provenance, final decision, `CLEANUP-RECEIPT.md` | task folder | **KEEP**, no raw test data |
| Third-party or shared state | user recordings, OS home/lock screen widgets, device data, physical phones, cloud records, repo history, legacy/unregistered folders | outside owned QA scopes | **NEVER AUTO-DELETE** |

A saved golden image or a test case expected to serve future regression is reusable product/test source, **not** disposable evidence. Move it out of `_qa` into the approved project test tree while working, before task acceptance; do not mark a mixed source/QA directory for deletion. Never put a final `.json`, asset, screenshot, or deliverable inside an ephemeral directory simply because it uses the same extension as test output.

## Mandatory capture discipline

1. **Intake:** Initialize the QA scope once before generating evidence:
   `python3 scripts/task-artifact-cleanup.py init tasks/<old-task>`.
   The command creates a private `_qa/manifest.json` and a task-bound nonce. Do not reinitialize/resume with a new marker.
2. **Workers and tools:** Always pass an explicit task-local QA path for build logs, tests, screenshots, mocks, reports, fixtures and recordings: `tasks/<task-id>/_qa/…`. Use a dedicated external directory only if the tool requires a different workspace. **Register a fresh, EMPTY, clearly QA-named directory before writing it**:
   `python3 scripts/task-artifact-cleanup.py register tasks/<old-task> --dir /absolute/workspace/feature-validation --workspace-root /absolute/workspace`.
   Registration refuses existing directories, symlinks, source directories, other tasks and out-of-workspace paths. Do not reuse an old QA folder or mark the entire repository, simulator data folder, or product build tree as disposable. **For Flutter/Gradle/Xcode or similar tools that unavoidably write into a project-local `build/`, run QA inside a disposable COPY of the source checkout within the registered QA directory, not inside the original mutable source checkout.** Copy-only QA worktrees must not contain final edits; sync approved source changes back into the retained project before review. Alternately, configure the tool's supported artifact/build output directory inside the registered QA scope. Place `xcodebuild -derivedDataPath`, `.xcresult`, video, simulator captures, test-reports and APK/IPA fixture output there. For Python commands, set `PYTHONPYCACHEPREFIX=<qa-scope>/pycache` or `PYTHONDONTWRITEBYTECODE=1` to avoid source-tree `__pycache__`. Any tool that cannot be isolated creates an explicit `UNMANAGED_OUTPUT` blocker until owner-reviewed; never claim cleanup covered that path.
3. **Evidence use:** Gate verifiers, independent QA and rework consume live evidence in those directories. A raw receipt can be in `_qa`, but the Orchestrator records status in `STATUS.md`. When a checker needs a retained command/test, keep its **recipe/source test**, not its completed run's screenshots/logs. Never delete during a session, worker run or acceptance decision.
4. **Before acceptance:** Inspect the file inventory and ensure deliverables and reusable goldens have been moved to their final source/delivery destinations. Do **not** delete evidence early to make a gate appear cleaner. Record unresolved/incomplete cases and defer cleanup if they may require evidence.
5. **User acceptance:** Only after the **actual** user has accepted this exact task, create `APPROVAL.md` with these lines, accurately grounded in the user communication:

   ```text
   Decision: USER_APPROVED
   Task ID: <exact-old-task-id>
   Next task: <exact-new-task-id>
   Approval source: <chat/message reference and task ID>
   Approval quote: <exact user's acceptance wording>
   Approved at: <YYYY-MM-DD>
   ```

   Include exact `Task ID: <old-task-id>` and `Next task: <new-task-id>` in `APPROVAL.md`, and record the real user message, not a fabricated quote. Set `Technical closure: COMPLETE` and `Worker state: QUIESCENT` in `STATUS.md` only after all applicable gates and workers are actually finished and no worker retains write ownership. If an execution-loop ledger exists, `execution-loop.py TASK assert-complete` must exit 0. A routed task missing its ledger is blocked. **An editable file is not authenticated user approval.** The actual Orchestrator invocation must also assert the consent it witnessed using `--confirm-user-approval` on the destructive command.
6. **Start next task:** Create a **different** `tasks/<new-task>/00-idea.md` and `STATUS.md`, and run a dry run:
   `python3 scripts/task-artifact-cleanup.py plan tasks/<old-task> --next-task tasks/<new-task>`.
   Read the scope inventory, size and blockers. The plan identifies stray QA-like files inside the old task that were produced outside tracked scopes. Move/classify them; never bypass this check or silently leave them. Legacy QA folders outside the task require manual audit and **cannot be adopted retroactively**.
7. **Mandatory transition:** Once all guards pass, the Orchestrator runs:
   `python3 scripts/task-artifact-cleanup.py transition tasks/<old-task> --next-task tasks/<new-task> --apply --confirm-user-approval`. The final flag is an operator attestation of **observed real user approval**, not an authorization inferred from Markdown. Missing attestation means `CLEANUP_PENDING`.
   It deletes only task-bound QA scopes and the three exact runtime JSONs. It leaves a small `CLEANUP-RECEIPT.md` (counts/bytes/date and task IDs), but **no copied raw screenshots, logs or QA JSON**. A ledger is no longer rerunnable afterward by design; historical verdicts remain in `STATUS.md`, but raw evidence must be regenerated if a future task needs a fresh verification.
8. **Verify:** Confirm every planned scope is gone and product/reusable source/final deliverables remain. Record an error instead of a false cleanup success if any registered scope remains. At next-task bootstrap, report eligible-but-not-cleaned prior tasks as `CLEANUP_PENDING`; continue unrelated authorized work without deleting them.

`execution-loop.py TASK init --previous-task tasks/<old-task>` performs a **read-only preflight** of its explicitly supplied predecessor and reports `CLEANUP_PENDING`, never deleting automatically from editable files. Only when the Orchestrator has independently observed actual task-specific user approval may it pass `--cleanup-confirmed` to the same new-task init command; that explicitly invokes guarded cleanup. If the initial new-task init was already run, invoke `task-artifact-cleanup.py transition --apply --confirm-user-approval` separately rather than reinitializing the ledger. Omission of `--previous-task` does not infer which other task the agent intended to close; the prime must identify it. No hook may invent task identity or user approval.

## Safety properties

- Default mode is `plan` / dry run. Destructive deletion requires `transition --apply --confirm-user-approval`, or `execution-loop init --previous-task --cleanup-confirmed` when the Orchestrator has actually observed task-specific approval. The latter is an operator attestation, NOT cryptographic authentication. Neither bypasses task-specific approval records, complete canonical evidence, and verified closure.
- No wildcard `rm -rf`, `git clean`, `git reset`, deletion by extension, or recursive cleanup of arbitrary `build/`, `/tmp`, repository source, user files, device/emulator profiles, or Figma/cloud artifacts.
- Preflight rejects missing/mismatched marker and inode, wrong task, duplicate/nested external scope, symlink anywhere inside a registered QA directory or control file, unregistered candidate files in the task, incomplete canonical loop, worker not marked QUIESCENT, absent next task, and missing exact-task approval record. A workspace-wide `.qa-global.lock` serializes task registration/deletion, and the per-task SQLite queue lock coordinates execution-loop writes. Other-task manifests/journals must be disjoint; foreign markers and cross-device descendants block deletion. This assumes one authoritative Agent Company OS registry, a trusted operator, and actually quiescent workers on ordinary local filesystems. It is NOT a boundary against malicious same-UID processes, independent registries or same-device bind mounts; local files cannot authenticate chat approval.
- Entire legacy folders populated before this policy **are left untouched**. Their artifacts need explicit ownership/retention classification before any deletion; a retrospective inferred name is not consent.
- The cleanup receipt records only task IDs, byte/file counts, and conditions; it must NOT embed copied logs, screenshots, QA JSON or sensitive identifiers.
- Files in `build/` or `DerivedData/` from an already-active legacy checkout remain unowned and untouched unless isolated before generation; an after-the-fact guessed folder name is not enough.
- A durable `.qa-cleanup-transaction.json` is written before staging. Deletion first renames registered scopes to task-bound quarantine names, then purges them using symlink-attack-resistant filesystem calls. Interrupted deletion returns `PARTIAL_CLEANUP` and requires a resumed invocation with the same task pair. It is never reported as `NO_FILES_DELETED` after staging.
- This is artifact data hygiene, not retention-law erasure or cryptographic secure deletion. Git history, backups, Time Machine, remote CI and cloud providers retain copies independently unless separately authorized and supported by that system.

## Closure acceptance criteria

| Case | Expected result |
|---|---|
| In progress, no approval | KEEP; no deletions |
| User accepts but no new task | KEEP; no deletions |
| New task exists but old task incomplete/blocked | KEEP; report blocker |
| Approved and closed old task + actual next task | DELETE registered QA + exact runtime JSON; KEEP source/deliverables/minimal receipt |
| Unowned directories, symlinks, mismatched marker, or stray evidence | STOP cleanup, do not touch unrelated paths |
| Scope already cleaned | Do not repeat, rely on text receipt |
