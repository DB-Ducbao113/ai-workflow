# Gate verification examples

Three filled-in fictional QA gate reports checked by `scripts/verify-gate.py`.
The gate key is mandatory on every invocation:

```bash
python3 scripts/verify-gate.py examples/gate-verification/good-report.md --gate qa-tester         # exits 0
python3 scripts/verify-gate.py examples/gate-verification/bad-report.md --gate qa-tester          # exits 1
python3 scripts/verify-gate.py examples/gate-verification/missing-item-report.md --gate qa-tester # exits 1
```

- **good-report.md** — a non-UI command-line example: the three applicable QA
  controls have executed PASS rows with evidence under `evidence/`, and the
  absent UI/security surfaces use approved scope assessments from
  `00-spec-and-routing.md`.
- **bad-report.md** — the 2026-11-20 failure pattern: a 40/40 green suite
  presented as proof of overall frontend quality. The script rejects it because
  the loading state has no test case (automatic BLOCKED), one evidence path
  does not exist, and the not-tested list holds unaccepted mandatory gaps.
- **missing-item-report.md** — internally consistent (every declared row
  passes, evidence exists, no gaps listed) but it quietly omits the mandatory
  "UI state: error" row, omits the UI target/identity record and declares no
  complete status. With `--gate qa-tester` the script diffs the matrix against
  `workflow/gate-checklists.json` and rejects it, naming the missing item.

Always pass `--gate <key>`: the script verifies every mandatory checklist item
for that gate, not only the rows the report declares.
