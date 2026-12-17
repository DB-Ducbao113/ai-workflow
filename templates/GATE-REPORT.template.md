# GATE REPORT — Gate [N] · [Role] · Task: [task name]
Date: [ ] · Reported by: [role] · Artifact: [file name]

## 1. Objective
[What this gate had to achieve, per the spec and the Routing Decision — one or two sentences.]

## 2. What was done
- [Work performed, in order. Name the artifact(s) produced or changed.]

## 3. Verification results
[How the work was checked, and the evidence: logs, screenshots, file:line references, measured values.
Every claim states its exact scope — what ran, where, and which dimensions it covered.]

UI review target: [web / mobile / none]
UI evidence manifest: [evidence/ui/manifest.json — required for web or mobile]
UI scope rationale: [specific reason when and only when UI review target is none]

For a web or mobile UI design/implementation/QA report, this is a **mandatory** real run + screenshot review under [UI-RUN-SCREENSHOT-CONTRACT.md](../workflow/UI-RUN-SCREENSHOT-CONTRACT.md). Missing evidence blocks Gate 3/5/7. For genuinely non-UI work, declare `none` with a concrete explanation; the Orchestrator cross-checks the actual change scope.

Gate test cases: Total: [N] · PASS: [N] · FAIL: [N] · BLOCKED: [N]

| ID | Result (PASS / FAIL / BLOCKED) | Evidence |
|---|---|---|
| TC-… | | |

[Any FAIL follows the Test-Case Gate law: full stop + a Failure Report. Any BLOCKED case is listed here with its reason — a gate with a BLOCKED case is not PASS.]

## 4. Coverage matrix (mandatory)
[One row per mandatory item of this gate: the role's gate-checklist items, the spec's success criteria, and every standard the gate invokes (for UI work, all five interface states: normal, loading, empty, error, success). A mandatory item with no test case is BLOCKED by definition — leave its Test case cell as `NONE` and its Result as `BLOCKED`; the gate cannot be PASS while any row is not PASS. Evidence paths are relative to this report's folder and must point to real, non-empty files.]

| Mandatory item | Test case(s) | Evidence | Result (PASS / FAIL / BLOCKED) |
|---|---|---|---|
| [item] | TC-… | [evidence file path] | |

## 5. Not tested / not covered (mandatory)
[List everything in this gate's scope that was NOT exercised, with the reason. An empty list must be written as the single line `None.`. An untested mandatory item blocks technical PASS. Record scope/risk decisions separately; an `[ACCEPTED GAP]` label cannot grant technical PASS. Items outside the gate's scope are marked `[OUT OF SCOPE]` and must agree with the routing decision.]

- [Item not tested — reason]

## 6. Open issues & risks
- [Issue / risk, its owner, and what it blocks — or "None known".]

## 7. Conditions to pass this gate
- [ ] [Condition — from the role's gate checklist and the spec's success criteria]

## 8. Recommended next step
[One concrete step: the next gate, a rework item, or a decision the user must make.]

## 9. Status
NOT STARTED / IN PROGRESS / AWAITING APPROVAL / COMPLETE

**Rules: never mark COMPLETE unless every condition in §7 is met, every coverage-matrix row in §4 is PASS, and §5 holds no untested mandatory requirement.** Before the Orchestrator evaluates the verdict, run `python3 scripts/verify-gate.py <this-report.md> --gate <gate-key>` (keys in `workflow/gate-checklists.json`) — a report the script rejects is not submittable, whatever its text claims. This status is the role's own report; the technical gate verdict (PASS / REWORK / STOP) is evaluated and recorded by the Orchestrator from evidence within authorized scope.

## Assignment and evidence identity

Record task ID, worker ID, dispatch ID, author, independent checker, UTC observation time, source/input digests, output/report digests, and verifier commands/exit codes in the task ledger. Observe [worker guards](../workflow/WORKER-GUARDS.md). Changed inputs invalidate affected PASS results. A role report or worker completion claim alone does not unlock handoff.

- Task ID: [task ID]
- Worker ID: [actual worker ID]
- Dispatch ID: [actual dispatch ID]
- Author: [actual author identity]
- Independent checker: [different checker identity]
- UTC observation time: [timestamp]
- Input/source digest: [SHA-256 or documented source identity]
- Output/report digest: [SHA-256]
- Verifier commands and exit codes: [exact commands and results]
