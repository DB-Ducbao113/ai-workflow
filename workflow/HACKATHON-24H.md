# Hackathon Mode — 24-hour execution without bypassing gates

## Scope and source order

This is a **timeboxing overlay** on the single
`orchestrator-intake` / `MASTER-WORKFLOW.md` system, not a new
workflow authority. Every task still uses the canonical spec,
routing, requirement inventory, conditional control applicability,
independent checker, security and QA evidence. In a 24-hour event,
cut optional **scope** and unnecessary handoffs, never mandatory
checks. A blocked test blocks its dependent work and release.

1. Organizer regulations and prompt (when verifiably available).
2. Owner-provided event announcement and decisions.
3. Task's approved canonical spec, code/host evidence.
4. This operational guide, frozen reusable templates, source-only
   external reference materials.

An unknown official rule stays `UNKNOWN`. No synthetic challenge,
mock data, third-party design, previously developed application or
unreviewed AI-generated source may be claimed eligible without the
actual event rules.

## Planning clock

| Hour | Activity / gate owner | Required outcome and fallback |
| --- | --- | --- |
| 00–02 | Orchestrator / optional BA | Organizer prompt verified; one user, one pain, one testable solution; unknown constraints recorded |
| 02–04 | Architect/UI/UX/Security/QA as routed | Minimal contract, demo storyboard, negative tests authored before implementation |
| 04–13 | Developer, optional FE/BE/AI specialists | End-to-end feature running locally; continuous integrations, functional smoke |
| 13–18 | Integration and QA | Real running core path, failure/offline/retry cases, reviewed mocks/data |
| 18–21 | Security/Code Review/QA | Stable demo revision, secret/permission scans, defects fixed and rechecked, rollback/backup |
| 21–23 | Product/pitch + demo operator | Timed presentation and fallback recording, accuracy verified against actual source |
| 23–24 | Release (only if authorized) | Official format/deadline check, final preflight, actual submission receipt |

Hours are relative from the event's confirmed starting signal; the
user's announcement dates alone do not establish the exact starting
hour. All independent branches may overlap where dependencies permit.
Use the active task ledger; a planning slot is **never** a Gate PASS.

## Non-negotiable 24-hour cut rules

- **Early scope freeze:** One happy path + minimum failure recovery.
  Nice-to-have features are deferred unless required by organizer.
- **At H13:** Stop speculative architecture changes; fix the core
  integrated journey first. A known broken core journey remains
  BLOCKED, not an accepted gap.
- **At H18:** Treat presentation hardware/network, expired tokens,
  cold-start setup, access to artifact links, and backup as high risk.
- **At H21:** Prioritize repeatable demo and pitch practice; no
  last-minute high-risk feature merges without targeted/full rechecks.
- **At H23:** Freeze the artifact; a necessary hotfix requires a
  scoped failure report, re-verification and new artifact digest.
- **Always:** When an upstream prerequisite fails, keep that
  dependency blocked while other genuinely independent work
  continues. Do not force an optimistic gate status to meet a clock.

## Team-of-3/4/5 operational assignments

Create stable team member IDs (not inferred names). Divide capability
ownership according to actual stack and attendance. A team of 3
requires cross-functional members but still a *different* checker for
each code change; this may be another human teammate. A team of 5 can
assign separate UI/UX, frontend, backend/AI, integration QA and
product/pitch responsibilities. The actual Orchestrator is a tool
role, not a sixth contest participant.

For each assignment capture its requirement IDs, allowlisted
files/features, accepted dependency, owner and independent checker.
Use reviewed interfaces to prevent conflict, short-lived branches,
frequent merge/retest and a known-good checkpoint. Never have two
workers concurrently edit the same implementation file.

## Demo and submission quality

1. Run from a fresh clone/cold machine, or record exactly why this
   cannot be tested. A warm local developer browser is insufficient.
2. Show input → processing → meaningful output; state precisely which
   steps use mock data and which call live backends or AI.
3. Test a missing internet/API quota/credential path and recover with
   honest offline evidence; do not silently pass prerecorded output
   as a real-time inference.
4. Make slides match shipped behavior, real validation results and
   eligible code ownership. Disclose trade-offs and limitations.
5. Validate links/permissions, README, license and media sizes against
   organizer's actual submission format. Don't upload private
   credentials, unapproved user data or full proprietary source to
   third-party AI tools.
6. Keep source, tests, screenshots and task evidence private as
   appropriate. Package only the actual authorized deliverables.
7. A local preflight status is **not** a real judge score, GitHub
   branch-protection PASS, host-observed QA review or submission
   acknowledgment.

## Integration contract with the portable sprint kit

`scripts/hackathon-kit.py` keeps a local `.hackathon/session.json`
and SHA-bound evidence artifacts. Its `check` command reports
`LOCAL_PREFLIGHT_PASS` or `BLOCKED` for the declared profile:
`rehearsal` (synthetic task, no organizer eligibility claims) or
`contest` (local organizer-rule copies and challenge source
required). Even a contest-profile local pass remains **REVIEW_REQUIRED**
for organizer authenticity, independent Gate verdicts, live demo,
and official submission. No file-based CLI can authenticate a
reviewer or the actual event organizer by itself.

Use [the rehearsal script](../examples/hackathon/synthetic-challenge.md)
and event-specific
[2026 readiness profile](../docs/hackathon/IT-HACKATHON-2026.md).
Revisit the organizer document when a theme, schedule, permitted
tool set or judging rubric is announced; revise affected requirements
and invalidate any evidence from an older prompt revision.
