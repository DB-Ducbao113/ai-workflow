# Harness Engineering operating contract

This document maps the existing AI Workflow implementation to three planes. It does not claim that a host enforces a policy merely because the policy is documented.

## Control plane

The sole task coordinator is `orchestrator-intake`. Its source of truth is the task's spec, routing decision, `STATUS.md`, `dispatch-plan.json`, and `loop-plan.json`. Core gate owners retain their existing responsibilities; specialist skills advise the selected owner and cannot independently approve a gate.

Before dispatch, identify each requirement, the affected modules and callers, current API/database contracts, acceptance criteria, dependency order, file ownership and allowed operations. Validate the dispatch plan with `scripts/validate-skill-registry.py --verify-dispatch-plan`. Workers may share read access, but overlapping writes require serialized ownership or isolated worktrees and an explicit integration step. Do not treat a prompt as an exclusive filesystem lock.

## Execution plane

`scripts/harness-policy.py` provides a fail-closed, task-scoped operation preflight. A host adapter can invoke `python3 scripts/harness-policy.py POLICY.json --worker WORKER_ID --operation write --target /absolute/path` and must refuse execution on nonzero exit. Its JSON policy contains `workers[ID]` with `status: active`, `operations`, `read_paths`, and `write_paths`; `approved_operations` separately enumerates explicitly approved sensitive operations. This is a preflight only: it does not intercept shell commands, enforce operating-system permissions, or eliminate path-check/time-of-use races. For real security, the adapter must enforce the same restrictions at the operation boundary with restricted OS credentials and protected policy storage.

Retrieve project instructions and relevant files incrementally. Inspect callers and architecture boundaries before editing; preserve unrelated changes. Use `scripts/execution-loop.py` to persist task progress and recover from interrupted sessions. Record a checkpoint before context compaction, worker replacement, or a major handoff.

Hooks are reminders and lifecycle signals, not access-control boundaries. Actual tool restrictions, filesystem allowlists, database privileges, secret handling, and production deployment approval must be enforced by the host or execution environment. An unavailable host capability is `BLOCKED` or `NOT_RUN`, never `PASS`.

For any operation that changes a public API, persistent schema, authentication, payment, or shared state, record the affected contracts and run integration checks before acceptance. Do not create new abstraction layers without an identified responsibility and an existing-code comparison.

## Evidence plane

For each acceptance criterion, record its exact test or observation, tested revision or working-tree state, result (`PASS`, `FAIL`, `BLOCKED`, `NOT_RUN`), checker, and artifact path. Run the relevant static analysis, unit, integration, regression and runtime checks. UI work also follows the real screenshot contract. Distinguish product tests from behavioral evaluations of agent decisions.

The implementation worker cannot independently certify its own work. Reviewers verify the diff and callers; the Orchestrator validates the resulting evidence before accepting a gate. Run the canonical verifiers and `scripts/execution-loop.py TASK assert-complete` before claiming the parent task is complete. A successful build, a worker's completion message, or a hook success is insufficient.

## Mandatory feedback loop

When a regression or process violation occurs, capture the triggering change, violated contract, reproduction, root cause, corrective change and regression test. Update a scoped rule or skill only when the evidence supports generalization. Re-run behavioral evaluations after changing routing, instructions or model selection. Keep human approval for release or other reserved operations.

## Host verification matrix

| Capability | Repository evidence | Additional real-host evidence required |
| --- | --- | --- |
| Task routing | Spec, routing matrix, dispatch validation | Actual task dispatch and owner scope |
| Lifecycle hooks | Hook definitions and unit tests | Host registration, event delivery and recovery trace |
| Tool governance | Written worker guards | Denied unauthorized tool call in target host |
| Isolation | Worktree guidance | Concurrent write collision test and isolation proof |
| State recovery | Execution-loop ledger tests | Resume after actual interrupted session |
| Quality gates | Gate and report validators | Real feature, regression and independent review evidence |
| Observability | Recorded task/worker artifacts | Correlated host events, latency, token/cost availability |

## Prioritization

1. Enforce tool permissions and sensitive operation boundaries in the host.
2. Verify state recovery and ownership under real multi-agent concurrency.
3. Make architecture and regression checks executable for each target project.
4. Collect correlated metrics and run behavioral evaluations against known failures.

The host verification matrix is intentionally incomplete until real host traces exist. Do not convert an unverified row to `PASS` based on this document.
