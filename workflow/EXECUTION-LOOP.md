# Orchestrator execution loop

Scope: [proportionate execution](PROPORTIONATE-EXECUTION.md) gives informational answers zero scaffolding and eligible FAST an explicit completion checklist in its concise record. Do not initialize this queue solely for those lanes. Preserve and complete an existing Standard ledger on resume; a follow-up cannot discard it or waive checks.

The unit of completion is the entire authorized task, not an individual worker,
tool response, gate, progress report, or chat turn. Apply this protocol together
with Step 9 of `skills/orchestrator-intake/SKILL.md`, MASTER-WORKFLOW.md,
UNIFIED-SKILLS.md and WORKER-GUARDS.md. The loop is mandatory for Standard/Deep and existing ledger-backed tasks
regardless of the agent host; host-specific hooks and adapters are optional.
It does not change
their evidence, scope, approval or publication requirements.

## Prepare and resume

The prime owns the task folder. Preserve the original request, approved routing,
STATUS.md, dispatch-plan.json and actual evidence. Build loop-plan.json from the
routed work and all applicable prime-owned checks, including Gate 0, consistency
audit, required gate verification, regression, and authorized release verification.
Include only applicable work and put each selected executable skill in exactly
one worker node. For multi-stage skills keep the same worker and finish all of
its required work units before accepting that node. Record dependencies on
actual prerequisite checks; do not dispatch a dependent worker based on a plan
alone. A prime check is a separate node, not an extra worker.

The graph uses `{"nodes":[{"id":"...","kind":"worker|check","depends_on":["..."]}]}`.
Worker node IDs must equal the selected skill IDs in dispatch-plan.json. Each
required check must be a check node with a concrete acceptance contract in the
spec or STATUS.md. The final check is named closure and must transitively depend
on every other node. The prime independently reconciles the graph against the
approved routing, required gates and all requirement IDs; the graph validator
cannot determine whether an omitted natural-language requirement was mandatory.

Initialize once after the plan exists:

```sh
python3 scripts/execution-loop.py TASK init
python3 scripts/execution-loop.py TASK next
```

Do not reinitialize an interrupted task. Reload its ledger, current artifacts,
host family and worker identities; reconcile any RESERVED or RUNNING attempt
before sending anything. A missing dispatch receipt means an unknown outcome,
not permission to repeat the call. The plan hashes bind the checkpoint to the
recorded routing. For an authorized plan change, preserve the old plan, ledger
and evidence as a versioned snapshot; explicitly reconcile affected work, build
the revised graph, invalidate affected evidence and record the migration.
Automatic cross-plan state migration is not implemented; never copy PASS
without rechecking the original artifacts and their applicability.

## QA evidence disposal after accepted transition

Initialize `tasks/<task>/_qa/` using `scripts/task-artifact-cleanup.py init TASK` before creating disposable evidence. Worker outputs point into that directory or a fresh registered QA-only external scope (see [ARTIFACT-LIFECYCLE.md](ARTIFACT-LIFECYCLE.md)). Preserve all evidence until technical `assert-complete`, explicit acceptance by the user for **that** task, and a different next task's intake. When initializing the new task, pass `--previous-task tasks/<prior-task>` for a non-destructive preflight. Only after separately verifying the actual user approval for the exact task should the Orchestrator use `--cleanup-confirmed` to authorize the scoped cleanup in that same init call. Otherwise report `CLEANUP_PENDING` for an unaccepted/blocked task, never silently discard its data. The next task may continue independent work even when predecessor cleanup cannot occur. Do not reinitialize/presume completion of the old task after deleting its verification ledger.

## Run until closure

In each prime turn, repeat this cycle while authorized actionable work remains:

1. Ingest actual worker reports and tool outcomes; correlate task, worker and
   dispatch IDs. Persist raw evidence and a ledger transition before moving on.
2. Run `execution-loop.py TASK next`. CONTINUE means execute a listed action,
   not provide a terminal summary. Perform independent ready actions while other
   branches are running. Send concise progress commentary without closing the
   turn. Never conclude merely because a worker reports PASS or a tool returns.
3. DISPATCH or REUSE_OR_DISPATCH: verify the exact skill/slot, prerequisites and
   scope. Record RESERVE with a unique attempt and evidence **before** the host
   call; use the existing worker only when suitable and responsive. Record START only with actual
   worker identity and applicable host observation. Keep RESERVED if uncertain.
4. RECONCILE: inspect real host state or consume a delivered event, preserving
   partial evidence. Do not repeatedly issue the same dispatch, busy-poll, or
   use artificial terminal commands solely to await a worker. Use a supported
   bounded host event/wait mechanism when available. If no such mechanism is
   available, do independent work, then make a fresh observation. A sleeping
   worker with a new queued message is not proof of a new completed attempt.
5. SUBMIT only a matching result with its actual receipt and artifact. VERIFY
   means run the applicable independent checks and verifiers against current
   evidence. ACCEPT only after those succeed; record a separate verification
   artifact, not the author's claim. A work-unit acceptance is not a gate PASS.
   For a failed submission, record REWORK, issue the failure report, return the
   exact defect to the same skill worker when responsive and repeat the full affected checks.
   If it refuses, fails to wake, disappears, or cannot perform the correction,
   immediately enter worker recovery below; do not end the task or keep waking
   the same failed worker.
6. RUN_CHECK: perform the prime-owned check under its existing authority and
   record SUBMIT then ACCEPT with independent evidence where required. Record
   BLOCK or WAIT_USER when an actual prerequisite or reserved decision cannot
   be resolved; include evidence, recovery already attempted and next action.
   Continue other ready branches. INVALIDATE changed accepted artifacts and
   their downstream dependents before advancing; reconcile and quarantine any
   affected active attempt before a replacement.
7. Run next again after each transition. Do not send a completion message until
   the returned decision is COMPLETE and the canonical final closure audit has
   confirmed every authorized requirement, required gate, verification and
   publication condition. A progress report, submitted output, pending worker,
   failed check or unverified gate cannot substitute for closure.

Every record requires a nonempty task-local evidence file and a reason. Examples:

```sh
python3 scripts/execution-loop.py TASK record developer RESERVE --attempt dev-01 --evidence dispatch-preflight.log --reason "Validated slot and prerequisites"
python3 scripts/execution-loop.py TASK record developer START --attempt dev-01 --worker worker-1 --evidence host-start.json --reason "Observed actual start"
python3 scripts/execution-loop.py TASK record developer SUBMIT --attempt dev-01 --worker worker-1 --evidence dev-result.json --reason "Correlated report"
python3 scripts/execution-loop.py TASK record developer ACCEPT --attempt dev-01 --evidence independent-review.log --reason "Applicable independent checks passed"
```

These commands illustrate the sequence only; do not invent receipts. Each record
atomically persists current state and journal history and emits the next action.
The CLI is a deterministic queue and structural completion guard, not a host
adapter, authenticated receipt verifier or independent reviewer. Existing
verify-worker.py, verify-spec.py and verify-gate.py remain binding. Keep STATUS.md
and canonical gate verdicts aligned with the journal. Only the prime writes it.

## Interruption and legitimate checkpoints

### Mandatory worker replacement

An observed failed wake, refusal, terminal error, or confirmed lost worker is
a recoverable assignment failure, not a task-level blocker. Record WORKER_FAILED
against the exact current attempt with the real host evidence. The queue returns
CANCEL_OR_ISOLATE. Cancel the worker through the supported host API when available
and verify termination. If cancellation is unavailable, independently establish
that the old worker cannot modify the replacement's scope (for example, a
confirmed inactive read-only assignment with its outputs rejected, or enforced
write isolation). Never represent logical retirement as host cancellation.
Record QUARANTINE with separate evidence; the queue returns SPAWN_REPLACEMENT,
not CHECKPOINT. Spawn a fresh worker for the same skill and logical slot, with a
new dispatch ID, the original scoped assignment, failure report, preserved
checkpoint, valid inputs and acceptance criteria. Do not wake a retired worker.
The new worker resumes from the last independently accepted checkpoint; repeat
the affected checks before accepting its result. Late reports from retired
attempts cannot unlock dependencies. Continue other independent branches while
recovering. If a new replacement fails, apply the same loop while safe recovery
remains possible; do not endlessly repeat a demonstrably unavailable host action.
Checkpoint only after concrete recovery options are exhausted or a required
decision is missing. A failed wake alone is never permission to duplicate an
uncertain write, irreversible operation or external side effect.

For Chat On Steroids, the current agents interface exposes spawn, message,
status and finish, but no cancel action. Use logical retirement only after
safe isolation is established; otherwise preserve the blocker and continue
independent work. A fresh worker is preferred over another wake of a worker
whose delivery already failed.

Example transition sequence (use actual receipts, not these placeholder names):

```sh
python3 scripts/execution-loop.py TASK record developer WORKER_FAILED --attempt dev-01 --worker FAMILY/worker-1 --evidence wake-failure.json --reason "Host reported failed wake"
python3 scripts/execution-loop.py TASK record developer QUARANTINE --attempt dev-01 --worker FAMILY/worker-1 --evidence isolation.json --reason "Old write ownership revoked or safely isolated"
python3 scripts/execution-loop.py TASK next
```

The next action is SPAWN_REPLACEMENT when prerequisites remain valid. Reserve a
new attempt before calling the host and bind the new actual worker ID at START.
The old worker ID is retained in the retired list and cannot be rebound.
When an invitation fails before START, record the actual worker ID from the
failure receipt if available; never manufacture a running observation.

CONTINUE is an active obligation, not a promise of background work. If the host
has no way to wait for a result in an active turn, a worker times out, a real
user decision is missing, or an execution/context limit prevents further
progress, preserve the complete checkpoint. Record observed evidence, pending
attempt IDs, recovery attempted, owner and precise next action. BLOCK or
WAIT_USER is not PASS or cancellation. A timed-out or ambiguously delivered
dispatch must not be repeated until reconciled. QUARANTINE clears an old worker
binding only after independently established revocation of its write ownership;
RESUME then makes the same skill eligible for a fresh attempt. A blocked live
attempt can instead RESUME to its previous state when recovery succeeds.
After WORKER_FAILED and QUARANTINE the replacement node is automatically
ready; no extra RESUME is required.
For an unknown reservation with no worker ID, record QUARANTINE with its exact
attempt and independently established evidence that no live worker owns the
assignment; omit the worker ID rather than invent one. A mere timeout does not
establish this. Use host-family-qualified worker IDs where the host reuses local
worker labels across families.

CHECKPOINT is returned only when no immediately actionable node remains and a
held node explains the interruption. If a platform limit interrupts while the
queue still says CONTINUE, persist that exact queue and explicitly report the
interruption rather than claiming completion. On the next invocation resume
the recorded task and attempts. Never require the user to restate the request.
Explicit cancellation uses the terminal STOP rule in MASTER-WORKFLOW.md;
temporary blockage, timeout and context exhaustion do not cancel work.

The current Chat On Steroids worker tool delivers reports on later tool calls
and does not itself restart an idle prime. This repository cannot guarantee
automatic continuation after a chat closes. Host support for durable events and
resumption is required for that guarantee. Do not claim that the file-based
loop is a running background service or that a pending message was received.

## Runtime completion guard

### Canonical Gate acceptance

Check nodes named `gate-0`, `gate-1`, `gate-2`, `gate-3`, `gate-4`,
`gate-5`, `gate-5b`, `gate-6`, `gate-7`, or `gate-8` are guarded by
`scripts/verify-gate.py` at `ACCEPT`. Submit the actual task-local Markdown
Gate report with `record GATE SUBMIT --evidence <report.md>`; pass a separate
independent review receipt to `record GATE ACCEPT --evidence <review-receipt>`.
The controller resolves each Gate to its fixed canonical role, checks the
submitted report against its canonical checklist, and rejects `ACCEPT` when
any required test, evidence file, status, or coverage row is invalid. A
different review receipt hash alone can no longer grant Gate PASS.

After acceptance, every queue evaluation rechecks the Gate report. The checker
returns a machine-readable SHA-256 manifest of every §3 test and §4 coverage
evidence file. The controller also records digests of the companion spec,
canonical checklist and two verifier scripts. Missing, empty, or changed
nonempty evidence, as well as changed policy inputs, produces `INVALIDATE`;
dependents cannot advance until the affected Gate has been independently
reverified. Historical ledgers without the current gate-verification record
are treated as STALE when a canonical Gate was previously marked PASS. Generic
check nodes may use the simpler receipt path for non-Gate checks.

This is a file-backed structural enforcement step. Worker observation identity
and reviewer independence still require real host records, a separate checker,
and `verify-worker.py`. The file system and verifier code must be protected
against unauthorized writes for an authenticated security boundary. A truthful
`assert-complete` still requires an independently reviewed, exhaustive plan.

Release-tag CI requires all 15 distinct host workflow evaluations plus matching
artifact/source digests, verified upstream gates and separate prepublication
readiness/authorization via `scripts/verify-os-release.py`; see `docs/EVALS.md`.
Gate 8 can be pending until publication is independently checked. The plugin
packager normalizes ZIP timestamps and permissions
so the same source bytes yield the same release artifact digest across builds.

Run `python3 scripts/execution-loop.py TASK assert-complete` immediately before
claiming success. Its exit codes are 0 for structural COMPLETE, 2 for an open
task (including CHECKPOINT), and 1 for an invalid ledger or execution error.
The ordinary `next` command remains an inspection command, so its exit 0 is
not a completion signal. Canonical gate and independent verification evidence
are still mandatory; the exit code cannot prove that all requirements were
included in the plan or that an agent's evidence is truthful.

Initialization and mutation are serialized by a task-local SQLite lock. A
process exit releases the OS lock; the atomic JSON ledger remains authoritative.
Do not remove `.loop-lock.sqlite3` while any task process may be active. This
prevents concurrent controller calls from losing journal entries or reserving
the same slot twice; it does not establish remote worker write isolation.

On a Codex host that supports trusted Stop hooks, bind the hook command to an
explicit task directory and the actual prime session ID. An example is in
`examples/runtime-guard/codex-hooks.example.json`. The hook consumes the host
event JSON from stdin. It ignores other sessions and event types. CONTINUE emits
a block decision and a next-action prompt; COMPLETE permits the stop; CHECKPOINT
surfaces an incomplete status; invalid state requests recovery. The host must
load and trust this hook for it to run. Do not bind it globally to an unrelated
session or apply it to workers. Explicit user interruption, cancellation,
permissions, host limits and real blockers remain authoritative. Do not bypass
other host stop policies or simulate unavailable worker receipts.

The hook is not a scheduler and cannot wake a closed ChatGPT/Chat On Steroids
conversation. For that runtime, the prime still follows the loop manually until
closure or a real checkpoint. A future durable host adapter must deliver worker
events, enforce attempt ownership, and resume the correct prime; its integration
requires live end-to-end verification before claiming autonomous continuation.

## Portable lifecycle integration

The Orchestrator skill additionally bundles `scripts/lifecycle_hook.py` within
its own directory and registers Claude Code hooks through skill frontmatter.
The Codex plugin registers matching hooks through its plugin manifest. See
`docs/HOOKS-RUNTIME.md` for the binding protocol, event contract and tests.
These generic hooks query this same ledger and preserve small per-session
checkpoints; they never dispatch workers, override a terminal host stop or
mark a gate PASS. Do not enable both the legacy single-task Stop example above
and the portable Stop Hook for the same task/session: duplicate guard decisions
can cause redundant continuation prompts.
