# Mandatory closeout report after every task

This contract covers execution tasks. Informational answers are not task closeouts and need no status matrix/report. For eligible FAST, the four facts below fit in its single record and a brief final response; no separate FINAL-REPORT file or formal headings are required. Standard/Deep durable reports retain the template/verifier below. See [proportionate execution](PROPORTIONATE-EXECUTION.md).

Every task ends with an evidence-backed four-part final response in the user's
language, even when incomplete. Do not equate ending a chat turn with ending
the work, or a successful commit with a fully tested product.

1. **Plan complete: YES / NO?** Include planned and verified-complete counts.
   Any in-scope FAIL, BLOCKED, NOT_RUN or deferred item requires NO.
2. **What passed and what failed?** Enumerate each deliverable/test in a short
   status matrix: PASS, FAIL, BLOCKED or NOT_RUN; include concrete evidence
   (actual output file, screenshot, test log or remote commit) and unresolved defects.
3. **Why did work stop?** State VERIFIED_COMPLETE or a precise external block,
   test failure, environment limit, reserved user decision or partial scope.
   Chat duration is not a valid stop reason. Record remaining work in the
   project checkpoint.
4. **What user support or next action is required?** Name exactly what the
   user must do, or NONE. When incomplete, name the next executable step and
   ownership; never promise background progress without an automation.

Use [TASK-FINAL-REPORT.template.md](../templates/TASK-FINAL-REPORT.template.md)
for machine-verifiable project closeout records and run:

    python3 scripts/verify-task-final-report.py path/to/report.md

The checker enforces completeness and internal consistency only. The
Orchestrator and independent QA still assess the truth of supplied evidence.
