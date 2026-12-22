# GATE REPORT — Gate 7 · QA / Tester · Task: Local URL normalizer (fictional non-UI example)
Date: 2026-12-17 · Reported by: qa-tester · Artifact: 07-test-report.md

## 1. Objective
Verify the approved local CLI URL normalization behavior and its documented input error, with the UI and security scopes independently assessed as absent.

## 2. What was done
- Ran the bounded fixture cases against the final local CLI source and reviewed the scope inventory.
- Kept this headless structural example distinct from the negative guest-login UI example.

## 3. Verification results
This fictional fixture checks report structure and scope handling only. It does not claim that a production application or an actual UI was tested.

Gate test cases: Total: 5 · PASS: 5 · FAIL: 0 · BLOCKED: 0

| ID | Result | Evidence |
|---|---|---|
| TC-QA-01 | PASS | evidence/headless-traceability.log |
| TC-QA-02 | PASS | evidence/headless-bug-count.log |
| TC-QA-03 | PASS | evidence/headless-reverification.log |
| TC-SCOPE-UI-SURFACE | PASS | 00-spec-and-routing.md |
| TC-SCOPE-SECURITY-VALIDATION | PASS | 00-spec-and-routing.md |

UI review target: none
UI evidence manifest: N/A
UI scope rationale: The approved task changes an offline command-line function; it has no browser, mobile, or other visual interface.

## 4. Coverage matrix (mandatory)

| Mandatory item | Test case(s) | Evidence | Result |
|---|---|---|---|
| Traceability: every AC has a test case | TC-QA-01 | evidence/headless-traceability.log | PASS |
| UI state: normal | TC-SCOPE-UI-SURFACE | 00-spec-and-routing.md | N/A |
| UI state: loading | TC-SCOPE-UI-SURFACE | 00-spec-and-routing.md | N/A |
| UI state: empty | TC-SCOPE-UI-SURFACE | 00-spec-and-routing.md | N/A |
| UI state: error | TC-SCOPE-UI-SURFACE | 00-spec-and-routing.md | N/A |
| UI state: success | TC-SCOPE-UI-SURFACE | 00-spec-and-routing.md | N/A |
| Responsive checked at spec viewports | TC-SCOPE-UI-SURFACE | 00-spec-and-routing.md | N/A |
| Frontend coverage: design/content, compatibility, interaction/motion and recovery | TC-SCOPE-UI-SURFACE | 00-spec-and-routing.md | N/A |
| Mandatory security tests run in full | TC-SCOPE-SECURITY-VALIDATION | 00-spec-and-routing.md | N/A |
| Open P0/P1 bugs = 0 at conclusion | TC-QA-02 | evidence/headless-bug-count.log | PASS |
| Fixed bugs re-verified with reproducing cases | TC-QA-03 | evidence/headless-reverification.log | PASS |
| Independent UI screenshot and simulator/browser review (or explicit non-UI classification) | TC-SCOPE-UI-SURFACE | 00-spec-and-routing.md | N/A |

## 5. Not tested / not covered
- [OUT OF SCOPE] Applicability ui_surface
- [OUT OF SCOPE] Applicability security_validation

## 6. Open issues & risks
- This structural example is not evidence that the CLI has been executed for a live product task.

## 7. Conditions to pass this gate
- [x] The three applicable QA checklist controls have separate evidence.
- [x] The absent UI and security runtime scopes have distinct approved applicability evidence.

## 8. Recommended next step
Use the applicable release routing for an actual authorized task.

## 9. Status
COMPLETE

## Assignment and evidence identity
- Task ID: 2026-12-17-example-url-normalizer
- Worker ID: example-qa-worker
- Dispatch ID: example-qa-dispatch
- Author: example-qa-author
- Independent checker: example-independent-checker
- UTC observation time: 2026-12-17T00:00:00Z
- Input/source digest: Example-only fictional source fixture.
- Output/report digest: Example-only fictional report fixture.
- Verifier commands and exit codes: python3 scripts/verify-gate.py examples/gate-verification/good-report.md --gate qa-tester (example command; run from repository root).
