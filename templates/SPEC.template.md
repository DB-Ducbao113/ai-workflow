# SPEC: [Task name] — v1 | Date: [ ] | Status: DRAFT / APPROVED (Gate 0)

## 0. Original request (verbatim)
> [The requester's exact words]

## 1. Confirmed playback
[5-7 lines + confirmation date]
- Scope authority: [EXISTING_AUTHORIZATION / EXPLICIT_DECISION]
- Authority evidence: [dated message/task record, exact authorized scope, and source locator]
- Authority rationale: [why that source authorizes this task and these boundaries]
- Pending material decisions: [NONE, or list the decision owner and blocking item]

## 2. Problem & Goal (WHY)
- Real problem: · Goal: · If we don't do it: 

## 3. Users & Context (WHO / WHERE)
## 4. Scope
### 4.1 In scope · ### 4.2 Out of scope (mandatory) · ### 4.3 Invariants (must not break)
## 5. Functional requirements (EARS: WHEN … THE SYSTEM SHALL …)
- REQ-01: …
## 6. Non-functional requirements (performance / security / platforms — whichever apply)
## 7. References & anti-references
## 8. Success criteria (measurable)
- [ ] SC-01: …
## 9. Clarifications
| # | Question | Answer | Impact |
|---|---|---|---|
## 10. Assumptions & open items
- [ASSUMPTION] … · [TBC] …
## 11. ROUTING DECISION (per workflow/ROUTING-MATRIX.md)
**Module/layer scope (Scope containment law — mandatory):**
- Owning module(s)/domain in scope: [name the code/business module that owns this change]
- Layers/modules explicitly OUT of scope: [e.g. "Frontend — symptom is visible there, cause is in the billing module"]
- Boundary evidence: [how the owning code was located — file/function/repro]

**Decision-tree answers (all 12 required; give a substantive reason for each):**
- Q01: [YES/NO] — [reason]
- Q02: [YES/NO] — [reason]
- Q03: [YES/NO] — [reason]
- Q04: [YES/NO] — [reason]
- Q05: [YES/NO] — [reason]
- Q06: [YES/NO] — [reason]
- Q07: [YES/NO] — [reason]
- Q08: [YES/NO] — [reason]
- Q09: [YES/NO] — [reason]
- Q10: [YES/NO] — [reason]
- Q11: [YES/NO] — [reason]
- Q12: [YES/NO] — [reason]

**Applicability assessments:** Add a line only for a specific conditional
control genuinely absent from the approved task scope, then list that control
as N/A in the later gate report:
- Applicability [canonical condition ID]: OUT_OF_SCOPE — [specific absence and evidence locator]

| Order | Role | Mandatory / Conditional / Skipped | Reason | Input → Output |
|---|---|---|---|---|
| 1 | orchestrator-intake | SELECTED | Required owner of intake, routing, and closure | User request → approved spec |
| 2 | business-analyst | [SELECTED / SKIPPED] | [reason] | [input → deliverable or substitution] |
| 3 | solution-architect | [SELECTED / SKIPPED] | [reason] | [input → deliverable or substitution] |
| 4 | ui-ux-design | [SELECTED / SKIPPED] | [reason] | [input → deliverable or substitution] |
| 5 | security-engineer | [SELECTED / SKIPPED] | [reason] | [input → deliverable or substitution] |
| 6 | developer | [SELECTED / SKIPPED] | [reason] | [input → deliverable or substitution] |
| 7 | code-review | [SELECTED / SKIPPED] | [reason] | [input → deliverable or substitution] |
| 8 | integration-engineer | [SELECTED / SKIPPED] | [reason] | [input → deliverable or substitution] |
| 9 | qa-tester | [SELECTED / SKIPPED] | [reason] | [input → deliverable or substitution] |
| 10 | release-devops | [SELECTED / SKIPPED] | [reason] | [input → deliverable or substitution] |
## 12. REQUIREMENT INVENTORY & SOURCE COVERAGE (mandatory for long/detailed input — Orchestrator Step 1b)
| Segment | What the user asked (short) | Type | Handled at (REQ/section) | Status |
|---|---|---|---|---|
| S-01 | … | requirement / constraint / preference / clarify / out-of-scope / conflict | REQ-01 | mapped |
Coverage result: Segments: [N] · Mapped: [N] · Unmapped: [must be 0]
## 13. Roadmap (phases — fill in when the work ships in more than one phase; otherwise "Single phase")
| Phase | Scope | Acceptance milestone |
|---|---|---|
| 1 | … | … |

---
**Completeness rule (Spec law):** this spec is complete only when every section above carries substantive content, every REQ is testable as written, success criteria are measurable, every [TBC] has an owner + settle date, Out of Scope is specific, §12 reads "Unmapped: 0" (when applicable), and §11 records the module/layer scope. Before presenting the spec for approval, run `python3 scripts/verify-spec.py <this-file>` — a spec the script rejects is not complete, whatever its prose claims.
