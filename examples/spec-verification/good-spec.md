# SPEC: Fix wrong discount total at checkout — v1 | Date: 2026-11-22 | Status: APPROVED (Gate 0)

## 0. Original request (verbatim)
"Customers say the total at checkout is sometimes higher than the cart showed. Fix it."

## 1. Confirmed playback
The order total computed at checkout can exceed the cart total when a percentage discount code is applied. The user confirmed this playback on 2026-11-22.
- Scope authority: EXISTING_AUTHORIZATION
- Authority evidence: User request fixture in this approved example on 2026-11-22 authorizes correction of the specified checkout calculation.
- Authority rationale: The recorded user request identifies the defect and authorizes a bounded correction to the calculation.
- Pending material decisions: NONE

## 2. Problem & Goal (WHY)
Charging more than the displayed cart total breaks trust and creates refund requests. Goal: the checkout total always equals the cart total for the same items and discount code.

## 3. Users & Context (WHO / WHERE)
Signed-in customers checking out on web and mobile web, using percentage discount codes.

## 4. Scope
### 4.1 In scope
- The discount calculation in the checkout total computation.
### 4.2 Out of scope (mandatory)
- The cart page display (verified correct — it is the reference behavior).
- Tax calculation and shipping fees (unchanged, separately tested).
- The frontend checkout screen (no UI change; the symptom is visible there, the cause is not).
### 4.3 Invariants (must not break)
- Orders already placed keep their recorded totals.
- Fixed-amount discount codes keep working exactly as today.

## 5. Functional requirements
- REQ-01: WHEN a percentage discount code is applied THEN THE SYSTEM SHALL compute the discounted total by rounding once, at the final total, never per line item.
- REQ-02: WHEN the checkout total is computed THEN THE SYSTEM SHALL equal the cart total for identical items and code.

## 6. Non-functional requirements
No new latency: total computation stays under 50 ms at p95. No schema change.

## 7. References & anti-references
Reference: the cart module's rounding behavior (the correct one). Anti-reference: per-line rounding used by the legacy invoice export.

## 8. Success criteria (measurable)
- 100% of the 24 discount regression cases pass, including the 3 reported failing baskets.
- Checkout total equals cart total in 100% of property-based runs (1,000 generated baskets).

## 9. Clarifications
Q: Does the bug affect fixed-amount codes? A (user, 2026-11-22): No — percentage codes only.

## 10. Assumptions & open items
- [ASSUMPTION] The cart total is always the correct reference. Risk: low — cart behavior is covered by existing tests.
- [TBC] Whether the legacy invoice export should adopt the same rounding — owner: BA, settle by 2026-11-29.

## 11. ROUTING DECISION
**Module/layer scope (Scope containment law — mandatory):**
- Owning module(s)/domain in scope: billing/checkout totals service (the discount calculation function)
- Layers/modules explicitly OUT of scope: Frontend checkout screen; cart module; invoice export
- Boundary evidence: the repro basket traced to `computeDiscountedTotal` in the totals service; the cart module produces the correct figure for the same basket.

| Order | Role | Decision | Reason | Input → Output |
|---|---|---|---|---|
| 1 | orchestrator-intake | SELECTED | Owns intake, scope authority, routing, and task closure | User request → approved requirements spec |
| 2 | business-analyst | SELECTED | Discount rules and states require acceptance criteria | Approved spec → business rules |
| 3 | solution-architect | SELECTED | Existing backend calculation boundary requires contract review | Current code → bounded architecture decision |
| 4 | ui-ux-design | SKIPPED | No presentation or interaction changes are authorized | Approved scope → no design deliverable |
| 5 | security-engineer | SELECTED | Checkout total changes can affect customer money | Approved rules → security requirements |
| 6 | developer | SELECTED | Owns the backend discount calculation implementation | Verified boundary → fix and regression tests |
| 7 | code-review | SELECTED | Independent source review is required for this bug fix | Developer diff → review findings |
| 8 | integration-engineer | SKIPPED | No separate third-party or frontend contract changes | Existing integration evidence → no new contract |
| 9 | qa-tester | SELECTED | Reproduction and independent regression are required | Approved criteria → QA report |
| 10 | release-devops | SKIPPED | No deployment or release is authorized in this scope | QA result → no production action |

- Q01: YES — The percentage discount rules and totals behavior need business acceptance criteria.
- Q02: NO — The existing application structure and shared interface contracts remain unchanged.
- Q03: NO — No user-facing layout, screen, interaction, or creative direction changes.
- Q04: YES — The backend checkout calculation contains the reported defect and needs correction.
- Q05: NO — No database schema, persisted records, or migration behavior changes.
- Q06: YES — Incorrect checkout totals can charge or refund customer money.
- Q07: NO — No new frontend, backend, or third-party interface is joined by this change.
- Q08: YES — Customers use checkout and require independent acceptance testing of the fix.
- Q09: NO — Production deployment is not included in this authorized task scope.
- Q10: YES — The reported incorrect total is a bug that needs reproduction before repair.
- Q11: NO — This task changes checkout behavior, not presentation text or public content only.
- Q12: NO — This bug fix does not create video, 3D, motion, or brand direction.

## 12. REQUIREMENT INVENTORY & SOURCE COVERAGE
| Segment | What the user asked (short) | Type | Handled at (REQ/section) | Status |
|---|---|---|---|---|
| S-01 | Total at checkout sometimes higher than cart | requirement | REQ-01, REQ-02 | mapped |
Coverage result: Segments: 1 · Mapped: 1 · Unmapped: 0

## 13. Roadmap
Single phase.
