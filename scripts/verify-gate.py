#!/usr/bin/env python3
"""verify-gate.py — mechanical checker for GATE-REPORT files.

Usage:  python3 scripts/verify-gate.py <report.md> --gate <gate-key>
        gate keys: orchestrator-intake, business-analyst, solution-architect,
        ui-ux-design, security-engineer, developer, code-review,
        integration-engineer, qa-tester, release-devops

A gate report (templates/GATE-REPORT.template.md) is eligible for an
Orchestrator verdict only when this script exits 0. It enforces the Coverage law and the
Claim-scoping law (workflow/MASTER-WORKFLOW.md, Test-Case Gate law §7–9):

  1. The coverage matrix (§4) exists and has at least one row.
  2. Every coverage row references a unique, recorded PASS test case in section 3.
  3. Every coverage row's evidence path exists on disk and is a non-empty file
     (paths resolve relative to the report's folder, then the working directory).
  4. Every coverage row's result is PASS (FAIL/BLOCKED rows block the gate).
  5. The "Not tested / not covered" list (§5) exists; every item on it must be
     marked [OUT OF SCOPE]. Accepted-risk labels do not authorize technical PASS.
  6. Section 3 has a positive tally matching its actual test rows, with no failures.

The required `--gate <key>` also diffs the matrix against the mandatory
items for that gate in `workflow/gate-checklists.json`: a required item with
no matching matrix row is a violation, so a matrix can no longer pass by
omitting an inconvenient item. An omitted or unknown gate key cannot pass.
Depth and truth of the declared evidence remain for the
checker roles and the user.

Exit codes: 0 = submittable · 1 = violations found · 2 = usage/file error.
Pure standard library; no network; deterministic.
"""
import json
import os
import re
import subprocess
import sys


def section(text, start_pat, end_pats=("^## ",)):
    """Return the body of the section whose heading matches start_pat."""
    lines = text.splitlines()
    start = None
    for i, ln in enumerate(lines):
        if re.match(start_pat, ln):
            start = i + 1
            break
    if start is None:
        return None
    body = []
    for ln in lines[start:]:
        if any(re.match(p, ln) for p in end_pats):
            break
        body.append(ln)
    return "\n".join(body)


def table_rows(sec):
    """Data rows from every markdown table in a section (list of cell lists)."""
    rows = []
    in_table = False
    for ln in sec.splitlines():
        s = ln.strip()
        if s.startswith("|") and s.endswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(re.fullmatch(r":?-{3,}:?", c or "---") for c in cells):
                in_table = True
                continue
            if in_table:
                rows.append(cells)
        elif in_table:
            in_table = False
    return rows


def main(argv):
    args = argv[1:]
    gate_key = None
    if "--gate" in args:
        i = args.index("--gate")
        if i + 1 >= len(args):
            print("ERROR: --gate needs a gate key (see usage).")
            return 2
        gate_key = args[i + 1]
        args = args[:i] + args[i + 2:]
    if not gate_key:
        print("ERROR: --gate is mandatory; a report cannot skip the canonical checklist.")
        return 2
    if len(args) != 1:
        print(__doc__.splitlines()[2])
        print(__doc__.splitlines()[3])
        return 2
    path = args[0]
    if not os.path.isfile(path):
        print(f"ERROR: report not found: {path}")
        return 2
    text = open(path, encoding="utf-8").read()
    base = os.path.dirname(os.path.abspath(path))
    problems = []
    oks = []

    # --- §3 executed test rows and tally --------------------------------------
    verification = section(text, r"^##\s*3\..*[Vv]erification")
    test_results = {}
    test_id_pattern = re.compile(r"TC-[A-Za-z0-9][A-Za-z0-9_-]*", re.I)
    actual = {"PASS": 0, "FAIL": 0, "BLOCKED": 0}
    test_rows = table_rows(verification) if verification is not None else []
    if verification is None:
        problems.append("§3 Verification results section is missing.")
    if not test_rows:
        problems.append("§3 has no executed test-case rows.")
    for i, cells in enumerate(test_rows, 1):
        if len(cells) != 3:
            problems.append(f"§3 row {i}: expected 3 cells (ID, result, evidence), got {len(cells)}.")
            continue
        case_id, result, evidence = cells
        case_id = case_id.strip("` ").upper()
        result = result.strip().upper()
        if not test_id_pattern.fullmatch(case_id):
            problems.append(f"§3 row {i}: invalid test-case ID '{case_id}'.")
        elif case_id in test_results:
            problems.append(f"§3 duplicate test-case ID: {case_id}.")
        else:
            test_results[case_id] = result
        if result not in actual:
            problems.append(f"§3 {case_id}: invalid result '{result or '(empty)'}'.")
        else:
            actual[result] += 1
            if result != "PASS":
                problems.append(f"§3 {case_id}: result is {result}; the gate cannot be PASS.")
        if not evidence.strip("`[] "):
            problems.append(f"§3 {case_id}: evidence cell is empty.")
    tally_matches = re.findall(r"Gate test cases:\s*Total:\s*(\d+)\s*·\s*PASS:\s*(\d+)\s*·\s*FAIL:\s*(\d+)\s*·\s*BLOCKED:\s*(\d+)", verification or "")
    if len(tally_matches) != 1:
        problems.append("§3 must contain exactly one numeric test-case tally.")
    else:
        total, passed, failed, blocked = map(int, tally_matches[0])
        if total <= 0:
            problems.append("§3 tally must contain at least one test case.")
        if failed or blocked:
            problems.append(f"§3 tally shows FAIL: {failed}, BLOCKED: {blocked} — the gate cannot be PASS.")
        declared = (total, passed, failed, blocked)
        executed = (len(test_rows), actual["PASS"], actual["FAIL"], actual["BLOCKED"])
        if declared != executed:
            problems.append(f"§3 tally does not match executed rows: declared {declared}, actual {executed}.")
        elif total > 0 and total == passed:
            oks.append(f"§3 tally matches executed rows: {passed}/{total} PASS.")

    # --- §4 coverage matrix ----------------------------------------------------
    cov = section(text, r"^##\s*4\..*[Cc]overage")
    if cov is None:
        problems.append("§4 Coverage matrix section is missing.")
    if cov is not None:
        rows = table_rows(cov)
        if not rows:
            problems.append("§4 coverage matrix has no data rows.")
        for i, cells in enumerate(rows, 1):
            if len(cells) < 4:
                problems.append(f"§4 row {i}: expected 4 cells (item, test case, evidence, result), got {len(cells)}.")
                continue
            item, cases, evidence, result = cells[0], cells[1], cells[2], cells[3]
            label = item or f"row {i}"
            if not item:
                problems.append(f"§4 row {i}: mandatory item cell is empty.")
            if not cases or cases.upper() == "NONE":
                problems.append(f"§4 '{label}': no test case — automatically BLOCKED (Coverage law).")
            else:
                references = re.split(r"[,;\s/]+", cases.replace("`", "").strip())
                for case in references:
                    case = case.upper()
                    if not test_id_pattern.fullmatch(case):
                        problems.append(f"§4 '{label}': invalid test-case reference '{case}'. Use explicit IDs.")
                    elif case not in test_results:
                        problems.append(f"§4 '{label}': undefined test-case reference {case}.")
                    elif test_results[case] != "PASS":
                        problems.append(f"§4 '{label}': referenced test case {case} is not PASS.")
            ev = evidence.strip("`[] ")
            if not ev:
                problems.append(f"§4 '{label}': evidence cell is empty.")
            else:
                cand = ev if os.path.isabs(ev) else os.path.join(base, ev)
                if not os.path.isfile(cand):
                    cand2 = os.path.join(os.getcwd(), ev)
                    cand = cand2 if os.path.isfile(cand2) else cand
                if not os.path.isfile(cand):
                    problems.append(f"§4 '{label}': evidence file does not exist: {ev}")
                elif os.path.getsize(cand) == 0:
                    problems.append(f"§4 '{label}': evidence file is empty: {ev}")
            if result.strip().upper() != "PASS":
                problems.append(f"§4 '{label}': result is '{result or '(empty)'}', not PASS — the gate cannot be PASS.")

    # --- checklist diff (--gate) ---------------------------------------------
    if gate_key:
        cl_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "workflow", "gate-checklists.json")
        if not os.path.isfile(cl_path):
            problems.append(f"--gate {gate_key}: checklist file not found (workflow/gate-checklists.json).")
        else:
            try:
                gates = json.load(open(cl_path, encoding="utf-8")).get("gates", {})
                requirements = gates.get(gate_key, {}).get("required", [])
                if not isinstance(gates, dict) or not isinstance(requirements, list):
                    raise ValueError("gates must be an object and required must be a list")
            except (OSError, ValueError, TypeError, AttributeError) as e:
                print(f"ERROR: invalid canonical checklist: {e}")
                return 2
            if gate_key not in gates:
                print(f"ERROR: unknown gate key '{gate_key}'. Known: {', '.join(sorted(gates))}")
                return 2
            if not requirements:
                problems.append(f"--gate {gate_key}: canonical checklist has no mandatory items.")
            matrix_items = []
            if cov is not None:
                matrix_items = [r[0].lower() for r in table_rows(cov) if r]
            missing = 0
            for req in requirements:
                pats = [p.lower() for p in req.get("match", [])]
                if not any(any(p in item for p in pats) for item in matrix_items):
                    problems.append(f"Checklist diff ({gate_key}): mandatory item MISSING from coverage matrix: {req.get('label')}")
                    missing += 1
            if not missing:
                oks.append(f"Checklist diff ({gate_key}): all mandatory items present in the matrix.")

    # --- mandatory live UI proof for design/developer/QA ------------------------
    # The report declares the real product surface; no screenshots means no PASS
    # for a web/mobile design, regardless of a superficially green test tally.
    if gate_key in ("ui-ux-design", "developer", "qa-tester"):
        ui_targets = re.findall(r"^UI review target:\s*(\S+)\s*$", text, re.I | re.M)
        if len(ui_targets) != 1 or ui_targets[0].lower() not in ("web", "mobile", "none"):
            problems.append("UI review target: exactly one of web, mobile, none is mandatory for Gate 3/5/7.")
        else:
            target = ui_targets[0].lower()
            if target == "none":
                rationales = re.findall(r"^UI scope rationale:\s*(.+)$", text, re.I | re.M)
                if len(rationales) != 1 or len(rationales[0].strip()) < 20:
                    problems.append("Non-UI gate requires a concrete UI scope rationale; web/mobile work cannot be declared none.")
                else:
                    oks.append("UI review target none has an explicit non-UI scope rationale (scope independently reviewable).")
            else:
                proofs = re.findall(r"^UI evidence manifest:\s*(.+)$", text, re.I | re.M)
                if len(proofs) != 1:
                    problems.append("UI evidence manifest: path is mandatory for web/mobile Gate 3/5/7.")
                else:
                    value = proofs[0].strip().strip("`")
                    if not value or os.path.isabs(value) or ".." in value.replace("\\", "/").split("/"):
                        problems.append("UI evidence manifest must be a safe, report-relative path.")
                    else:
                        manifest = os.path.join(base, value)
                        if not os.path.isfile(manifest):
                            problems.append(f"UI evidence manifest does not exist: {value}")
                        else:
                            result = subprocess.run(
                                [sys.executable,
                                 os.path.join(os.path.dirname(__file__), "verify-ui-evidence.py"),
                                 manifest, "--surface", target],
                                capture_output=True, text=True, check=False,
                            )
                            if result.returncode:
                                problems.append("UI evidence validation FAILED: " +
                                                (result.stdout.strip() or result.stderr.strip())[:1200])
                            else:
                                oks.append(result.stdout.strip())

    # --- §5 not tested ----------------------------------------------------------
    nt = section(text, r"^##\s*5\..*[Nn]ot tested")
    if nt is None:
        problems.append("§5 'Not tested / not covered' section is missing (it is mandatory; write 'None.' when empty).")
    else:
        if "[ACCEPTED GAP]" in nt.upper():
            problems.append("§5 [ACCEPTED GAP] cannot authorize technical PASS; authenticated exception handling is not implemented.")
        items = [ln.strip() for ln in nt.splitlines() if ln.strip().startswith(("- ", "* "))]
        if not items and "None." not in nt:
            problems.append("§5 lists no items and does not state 'None.' — the section must be explicit.")
        for it in items:
            if "[OUT OF SCOPE]" not in it:
                problems.append(f"§5 unaccepted gap blocks PASS: {it[2:].strip()[:90]}")

    for o in oks:
        print(f"  OK   {o}")
    for p in problems:
        print(f"  FAIL {p}")
    if problems:
        print(f"VERIFY-GATE: FAIL — {len(problems)} violation(s). This report is NOT submittable for a PASS verdict.")
        return 1
    print("VERIFY-GATE: PASS — coverage matrix complete, evidence verified on disk, no unaccepted gaps.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
