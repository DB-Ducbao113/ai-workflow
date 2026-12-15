# Synthetic 24-hour rehearsal — NOT an organizer prompt

## Fictional brief (not eligible for any official competition)

Build a minimal browser demo for a campus team that wants to log
broken water fountains, list reports by building, and mark a report
as resolved. The demo must have a useful empty state, validation
for missing building/title, a recoverable persistence failure and
an obvious indication when sample data is used.

This fictional brief exists **only** to exercise Hackathon Mode:
requirements slicing, source/acceptance hashing, conflict-free
team assignments, offline startup, negative tests, demo rehearsal
and pitch evidence. It is not the PPJ sponsor challenge.

## Rehearsal acceptance examples

| AC | Expected externally observable result |
| --- | --- |
| AC-01 | User creates one valid report and sees it in the selected building |
| AC-02 | Empty building displays a clear empty state |
| AC-03 | Missing title/building input is rejected and explained |
| AC-04 | Persistence failure does not destroy already confirmed input |
| AC-05 | The fallback demo explicitly discloses that its data is synthetic |

The test runner should write a real log for each case and preserve
exact test command, expected vs observed result, source revision
and environment. A generic `tests pass` string is insufficient.

## Rehearsal success boundary

Local CLI `check --profile rehearsal` may report
`LOCAL_PREFLIGHT_PASS` when its required file/hash assertions
are satisfied, but **cannot** certify actual UI acceptance, Gate
PASS, organizer compliance or a real hackathon submission.

The event-specific official rules, scoring criteria, PPJ theme and
AI/reusable-code permissions remain unknown until sourced from the
organizer. Preserve the separation between this synthetic fixture
and eventual contest work.
