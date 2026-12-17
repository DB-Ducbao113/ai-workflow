# SPEC: Preserve delimiters in the local URL normalizer — v1 | Date: 2026-12-17 | Status: APPROVED (Gate 0)

## 0. Original request (verbatim)
> Fix the local URL normalizer so reserved delimiters are preserved.

## 1. Confirmed playback
The existing local CLI changes reserved URL delimiters while normalizing paths. This example records an approved bounded command-line-only correction.
- Scope authority: EXPLICIT_DECISION
- Authority evidence: The user request quoted in this approved fixture on 2026-12-17 authorizes this local CLI correction.
- Authority rationale: The request names one reproducible command-line transformation and its intended behavior.
- Pending material decisions: NONE

## 2. Problem & Goal (WHY)
The CLI corrupts reserved URL delimiters during normalization. Preserve them while retaining canonical normalization of ordinary path characters.

## 3. Users & Context (WHO / WHERE)
Developers run this offline command-line utility against local URL fixtures. The utility has no user interface, server, credential store, payment flow, or personal data.

## 4. Scope
### 4.1 In scope
- The local URL normalization function and its regression tests.
### 4.2 Out of scope
- Browser/UI rendering, responsive layouts, mobile applications, authentication, exposed APIs, deployment, and production data.
### 4.3 Invariants
- The CLI input/output contract and existing command names remain unchanged.

## 5. Functional requirements
- REQ-01: WHEN a local URL contains a reserved path delimiter THEN THE SYSTEM SHALL preserve that delimiter in normalized output.
- REQ-02: WHEN an unsupported percent escape is supplied THEN THE SYSTEM SHALL return the existing documented input error.

## 6. Non-functional requirements
The local CLI remains deterministic and requires no network access.

## 7. References & anti-references
Reference: the documented URL normalization behavior. Anti-reference: treating a reserved delimiter as an ordinary path separator.

## 8. Success criteria
- 100% of 250 URL normalization fixtures preserve their expected reserved delimiters.
- All 3 malformed percent-escape fixtures return the documented error.

## 9. Clarifications
No unresolved user decisions remain for this bounded fixture.

## 10. Assumptions & open items
No open items.

## 11. ROUTING DECISION
**Module/layer scope:**
- Owning module(s)/domain in scope: local CLI URL normalization function and its regression tests
- Layers/modules explicitly OUT of scope: browser UI; mobile UI; server; authentication; deployment
- Boundary evidence: the approved fixture request and the isolated local CLI function define the bounded scope.
- Applicability ui_surface: OUT_OF_SCOPE — This local CLI has no visual, browser, mobile, or other user interface.
- Applicability security_validation: OUT_OF_SCOPE — The offline local transformation has no security requirements, credentials, external API, server, or runtime exposure.

| Order | Role | Decision | Reason | Input → Output |
|---|---|---|---|---|
| 1 | orchestrator-intake | SELECTED | Required owner of intake, scope, routing, and closure | User request → approved spec |
| 2 | business-analyst | SKIPPED | The existing command contract fully specifies these input rules | Request → direct measurable acceptance criteria |
| 3 | solution-architect | SKIPPED | One isolated function changes without architecture or API design | Current local source → bounded source survey |
| 4 | ui-ux-design | SKIPPED | This offline command-line utility exposes no interface | Approved scope → no design artifact |
| 5 | security-engineer | SKIPPED | No auth, sensitive data, money, credentials, or public API | Approved scope → no security artifact |
| 6 | developer | SELECTED | Owns the authorized local behavior and regression tests | Reproducing case → bounded fix |
| 7 | code-review | SELECTED | An independent reviewer checks the final diff | Developer diff → review findings |
| 8 | integration-engineer | SKIPPED | No components or external interfaces need joining | Local CLI → no integration change |
| 9 | qa-tester | SELECTED | Independently verifies the two measurable criteria | Final source → QA coverage report |
| 10 | release-devops | SKIPPED | No deployment or release operation is in scope | QA result → no release action |

- Q01: NO — The existing command contract completely specifies this deterministic transformation.
- Q02: NO — No shared architecture, routing, state system, or component contract changes.
- Q03: NO — This task has no visual or interactive presentation surface.
- Q04: NO — It changes a local CLI function without server-side logic or APIs.
- Q05: NO — It changes no database, schema, or persisted records.
- Q06: NO — It involves no credentials, permissions, sensitive data, money, or public API.
- Q07: NO — It joins no frontend, backend, or third-party interfaces.
- Q08: YES — A distributed utility needs independent verification against its stated behavior.
- Q09: NO — The scope includes no production or live service deployment.
- Q10: YES — The reported wrong output is a bug requiring reproduction and regression.
- Q11: NO — This changes command behavior rather than presentation text or content.
- Q12: NO — It creates no open-ended design or creative artifact.

## 12. REQUIREMENT INVENTORY & SOURCE COVERAGE
| Segment | What the user asked (short) | Type | Handled at (REQ/section) | Status |
|---|---|---|---|---|
| S-01 | Preserve reserved delimiters in local URL normalization | requirement | REQ-01, REQ-02 | mapped |
Coverage result: Segments: 1 · Mapped: 1 · Unmapped: 0

## 13. Roadmap
Single phase.
