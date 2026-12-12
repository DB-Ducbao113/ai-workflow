# Task Completion Report

## 1. Plan completion
Plan complete: NO
Planned items: 1
Completed items: 0

Count a planned item complete only after its required verification is PASS.

## 2. Itemized results
| ID | Deliverable / test | Status | Concrete evidence or unresolved defect |
| --- | --- | --- | --- |
| T-01 | Example task | BLOCKED | Missing renderer, no executable runtime available |

Allowed: PASS / FAIL / BLOCKED / NOT_RUN. Include every authorized step
and separately meaningful test or release/push, even if unable to run.

## 3. Reason for stopping
Stop reason: BLOCKED_EXTERNAL
Stop details: Identify precisely what prevented further execution and why a verified PASS could not be established.

Stop reason vocabulary: VERIFIED_COMPLETE / BLOCKED_EXTERNAL / FAILED_TEST /
ENVIRONMENT_LIMIT / USER_DECISION / PARTIAL_SCOPE.

## 4. User support / next action
User action required: NONE
Next action: Name the next executable step or explain that nothing remains after verification.

Use the same four headings in the user's language in final chat responses.
For durable records: python3 scripts/verify-task-final-report.py <report.md>.
