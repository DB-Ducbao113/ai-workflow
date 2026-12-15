# Orchestrator and worker guard rules

The Orchestrator owns assignments, worker supervision, technical gate decisions,
and recovery. A worker produces work and evidence; it cannot authorize its own
handoff, redefine its prerequisites, or mark the task complete.

## Disposable QA evidence ownership

Every worker generating screenshots, test logs, result JSON, video/trace, fixture app binaries or other QA scratch output must receive one explicitly task-owned `tasks/<task>/_qa/` destination or a **pre-registered empty QA-only external directory**. A worker may not choose an unregistered persistent output folder or place final deliverables in the disposable scope. On handoff, it reports all produced paths, distinguishes reusable source/goldens from ephemeral evidence, and identifies any output outside its registered scope. Ownership is scoped to the task, not the worker; the Orchestrator alone invokes [post-acceptance cleanup](ARTIFACT-LIFECYCLE.md) after user acceptance and a new task transition. Never clean during review/rework or while the worker is active.

## Skill-level continuity contract

The Orchestrator's mandatory Step 9 in `skills/orchestrator-intake/SKILL.md`
governs completion in every agent host. A role worker completes only its assigned
work unit; it must hand back the artifact, executed checks, evidence paths,
unresolved defects and the next dependent action. The Orchestrator then resumes
the task-level loop, including independent checks and downstream work. A worker's
terminal response cannot close the parent task. If no worker system is exposed,
the Orchestrator executes the role's authorized steps itself and records the
real verification boundary; it cannot invent an independent worker review.

Any interrupted role must leave its last verified checkpoint and explicit
resume step. A worker that cannot resume is replaced only after its old attempt
is safely isolated. Completion is permitted only after the final routed task,
all required checks, and the `closure` node pass.

Before any worker reservation, run `python3 scripts/validate-skill-registry.py --verify-dispatch-plan <path> --dispatch-target <skill-id> <slot>` to validate the task-local dispatch plan under the [selective allocation policy](UNIFIED-SKILLS.md#selective-routing-and-worker-allocation). Bind the assignment to exactly one selected canonical skill ID and its dedicated slot; reject unselected skills, duplicate active slots, unrelated context and conflicting write ownership. Check actual prerequisites before starting the worker. Record the real worker ID and dispatch attempt in STATUS.md; a logical slot is not a real host worker identity. Do not prestart future dependent workers.

## Mandatory checks before each action

Persist each assignment transition and raw receipt in the task ledger under [EXECUTION-LOOP.md](EXECUTION-LOOP.md). Reconcile an unknown reservation or timed-out message before retrying; never infer completion from queued, invited, waking, or sleeping alone. Keep the task open until all required checks and closure succeed.

| Action | Preconditions | Failure route |
| --- | --- | --- |
| Reserve/dispatch new assignment | Authorized scope, complete routing and prerequisites, unique dispatch ID, bounded allowlist; reserve or create worker with execution held if supported | Do not release work until prerequisites are verified |
| Start/resume assigned work | Reserved assignment, fresh actual worker observation and matching task/worker/dispatch IDs; verify running observation immediately once the worker starts | Keep the dependent branch BLOCKED; inspect its owner and continue independent work |
| Accept worker output | Fresh completed-worker observation, exact assignment IDs, current input/output digests, independent review, successful gate verification | Reject the handoff; retain evidence and return to the owning role |
| Mark gate PASS | Every mandatory case executed and PASS, full coverage, nonempty evidence, no unresolved required check, independent checker | REWORK, WAITING_USER, or BLOCKED with owner/resumeStage/nextAction |
| Advance to dependent work | All declared prerequisites PASS for their current input versions; explicit applicability decisions for skipped roles | Do not dispatch that branch |
| Publish/deploy | Applicable upstream gates PASS, independently verified pre-publication readiness, current source/rollback checks, explicit publication authorization; final Gate 8 completion requires subsequent publication verification | Preserve the prepared result and report the actual missing condition |

1. **Fail closed.** Missing, malformed, expired, unavailable, UNKNOWN, NOT_RUN,
   NOT_VERIFIED, FAIL, BLOCKED, or STALE evidence cannot satisfy a prerequisite.
   A missing worker API or unsupported heartbeat remains UNKNOWN; never invent it.
2. **Bind every attempt.** Each assignment has a task ID, worker ID, unique dispatch
   ID, owner role, allowlist, dependencies, input versions/digests, output contract,
   check plan, and resume route. Reassignment creates a new dispatch ID. Ignore
   late results from an old attempt even if their filenames match.
3. **Observe workers through their tool.** Query the actual host worker API before
   dispatch/resume and acceptance; save its response through the host adapter. A newly created worker cannot have a running observation before creation: reserve the assignment first, observe actual startup and validate it before accepting results or dependent progress. If the host starts work immediately, authorize only the bounded prerequisites-checked assignment at creation and validate the first running observation promptly; quarantine results if unavailable. Do not invent a running worker to satisfy a precondition.
   Observation age is at most 120 seconds; running progress/heartbeat age is at
   most 300 seconds, with at most 10 seconds of future clock tolerance. During
   active supervision re-query within 60 seconds or use the tool's event/wait
   mechanism with a timeout no longer than 60 seconds. Timestamps describe actual
   observations/progress, never the time an old record was reread.
4. **Handle stalled work explicitly.** Expired observations or progress block new
   dependent work. Inspect tool state and preserve partial output. Resume the same
   attempt when supported and responsive. On confirmed failed wake, refusal,
   terminal error, or lost worker, record WORKER_FAILED and follow the mandatory
   replacement loop in EXECUTION-LOOP.md. Before replacement, cancel or safely
   quarantine the prior attempt and revoke its ownership so two workers cannot
   write the same scope. Spawn a fresh worker in the same skill slot with a new
   dispatch ID; do not repeatedly wake the retired worker. Do not claim host
   cancellation when only logical retirement is supported.
   Do not relaunch a paid or irreversible operation whose outcome is unknown.
5. **Keep verification independent.** Author and checker must be different agents
   or separately recorded review executions; the maker's own PASS is a submission,
   not an Orchestrator verdict. If independent review is unavailable, record the
   gap and keep the required review BLOCKED. Never relabel a worker as a reviewer
   merely to satisfy a field.
6. **Invalidate changed evidence.** Record SHA-256 for inputs, outputs, reports, and
   observation payloads. Recompute before accepting or advancing. Changed source,
   contract, scope, report, or required check makes affected gates and dependent
   work STALE until the owning checks and independent review are rerun. Unaffected
   branches may continue. A raw log/file existing does not prove its claim true.
7. **No silent exceptions.** Do not omit required tests, change expected results,
   lower thresholds, hide failures in aggregate totals, classify mandatory work
   out of scope, or use a skip to erase a dependency. Record role applicability
   in routing before dispatch. A material expansion not already authorized or a reserved risk decision needs the
   user's explicit decision, reason, affected requirements, and an audit record;
   it is not a technical PASS and cannot bypass missing publication permission.
8. **Record every decision.** The Orchestrator writes the action, assignment IDs,
   input/output versions, checker, command and exit code, evidence paths/digests,
   result, time, failure owner, blockedAtStage, resumeStage, and nextAction. Keep
   prior attempts and failures; corrections append a superseding record. Apply the canonical decision and recovery law: actually ask the missing user decision, recover technical failures, and never treat a blocked prerequisite as terminal cancellation.

## Required verifier calls

After obtaining an observation from the real worker tool, the host adapter writes
the record described in `templates/WORKER-OBSERVATION.md`. Run:

```sh
python scripts/verify-worker.py TASK/worker.json --task TASK_ID --dispatch DISPATCH_ID --worker WORKER_ID --expect running
python scripts/verify-worker.py TASK/worker.json --task TASK_ID --dispatch DISPATCH_ID --worker WORKER_ID --expect completed
python scripts/verify-gate.py TASK/gate-report.md --gate ROLE_KEY
```

Use the first worker check at actual startup and before resuming dependent work, the second before acceptance, and
the gate check before PASS/handoff. All applicable commands must exit zero. The
assignment IDs come from the Orchestrator's ledger, not from a worker's proposed
result. A worker-check success means only that the recorded observation is
eligible; it does not establish gate PASS or authorize publication.

## Enforcement boundary

These scripts validate files and return failure codes. The current repository
does not provide a daemon, authenticated worker adapter, state-transition API,
or GitHub branch protection configuration. A host integration must invoke the
checks at every transition, retain authoritative assignments outside worker
write access, and enforce artifact ownership. An agent with unrestricted write
access to all records and verifier code can still tamper with them. Host access
controls and protected required CI checks are necessary for a security boundary.
Do not describe these rules or successful CI as an already running worker monitor.
