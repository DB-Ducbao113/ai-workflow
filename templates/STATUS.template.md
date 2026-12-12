# STATUS — [Task name]
Completion level: [ ] (WRITTEN → SYNTAX-CHECKED → RUN → TESTED → DEPLOYED → USER-ACCEPTED — per Constitution §14, every completion claim names its level)

SDD mode: [Canonical OS / Spec Kit — record authoritative artifact and requirement IDs]
Registry revision: [commit / digest]
Selected skills: [canonical IDs, owner/gate, triggers, prerequisites and evidence paths]
Retired aliases resolved: [if any]

| Gate | Role | Artifact | Status (⏳/🔁/✅/⛔) | Approved by | Date |
|---|---|---|---|---|---|
| 0 | Orchestrator | 00-spec-and-routing.md | ⏳ | | |
## Waiting on whom for what: · ## Open risks:

## Worker assignments and observations

| Task / stage | Worker ID | Dispatch ID | Owner / allowlist | Dependencies / input digests | Observed status / UTC time | Last progress | Observation path / SHA-256 | Checker / result |
|---|---|---|---|---|---|---|---|---|

## Decision ledger

Append each action and verifier command/exit code, input/output/report digests, evidence, and verdict. For blocked work record owner, blockedAtStage, resumeStage, and nextAction. Preserve old attempts and failures; do not replace history with a new PASS. Follow [worker guards](../workflow/WORKER-GUARDS.md).

## Terminal closeout requirements

Before closing any task, generate the four-part report from `templates/TASK-FINAL-REPORT.template.md`. Verify planned/completed item counts and every PASS/FAIL/BLOCKED/NOT_RUN status, real evidence, exact stop reason, user support and executable next action. Run `python3 scripts/verify-task-final-report.py <report.md>` and preserve outstanding work in this STATUS record.
