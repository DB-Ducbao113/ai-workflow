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
  3. Every executed case and coverage row's evidence path exists on disk and is a non-empty file
     (paths resolve relative to the report's folder, then the working directory).
  4. Every coverage row is PASS, or a canonical conditional control is explicitly
     N/A with an independently checked scope assessment and the gate-ready spec.
     FAIL/BLOCKED rows always block the gate.
  5. The "Not tested / not covered" list (§5) exists; every item on it must be
     marked [OUT OF SCOPE] with approved spec provenance. Accepted-risk labels do not authorize technical PASS.
  6. Section 3 has a positive tally matching its actual test rows, with no failures.
  7. Section 7 has checked conditions, §9 is COMPLETE, and the report names
     distinct author and independent checker identities (structural only).

The required `--gate <key>` also diffs the matrix against the mandatory
items for that gate in `workflow/gate-checklists.json`: a required item with
no matching matrix row is a violation, so a matrix can no longer pass by
omitting an inconvenient item. An omitted or unknown gate key cannot pass.
Depth and truth of the declared evidence remain for the
checker roles and the user.

Exit codes: 0 = submittable · 1 = violations found · 2 = usage/file error.
Pure standard library; no network; deterministic.
"""
import hashlib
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


def evidence_path(cell, base):
    """Allow a literal path or a backticked path with a specific evidence locator."""
    raw = cell.strip()
    match = re.fullmatch(r"`([^`]+)`(?:\s*→\s*.+)?", raw)
    if match:
        raw = match.group(1)
    if not raw or raw.startswith("[") or "`" in raw:
        return None, "evidence cell is empty or not a file path"
    candidate = raw if os.path.isabs(raw) else os.path.join(base, raw)
    if not os.path.isfile(candidate):
        fallback = os.path.join(os.getcwd(), raw)
        if os.path.isfile(fallback):
            candidate = fallback
    if not os.path.isfile(candidate):
        return None, f"evidence file does not exist: {raw}"
    if os.path.getsize(candidate) == 0:
        return None, f"evidence file is empty: {raw}"
    return os.path.realpath(candidate), None


def evidence_digest(path):
    with open(path, "rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main(argv):
    args = argv[1:]
    emit_evidence_json = "--evidence-manifest" in args
    if emit_evidence_json:
        args = [arg for arg in args if arg != "--evidence-manifest"]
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
    verified_evidence_paths = set()

    cl_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "workflow", "gate-checklists.json")
    if not os.path.isfile(cl_path):
        print(f"ERROR: --gate {gate_key}: checklist file not found (workflow/gate-checklists.json).")
        return 2
    try:
        gates = json.load(open(cl_path, encoding="utf-8"))["gates"]
        if not isinstance(gates, dict):
            raise ValueError("gates must be an object")
        if gate_key not in gates:
            print(f"ERROR: unknown gate key '{gate_key}'. Known: {', '.join(sorted(gates))}")
            return 2
        requirements = gates[gate_key]["required"]
        if not isinstance(requirements, list) or not all(
            isinstance(r, dict) and isinstance(r.get("label"), str)
            and isinstance(r.get("match"), list) and r["match"]
            and all(isinstance(p, str) and p for p in r["match"])
            and (not r.get("condition") or isinstance(r["condition"], str))
            for r in requirements
        ):
            raise ValueError("invalid required control definitions")
    except (OSError, ValueError, TypeError, AttributeError, KeyError) as exc:
        print(f"ERROR: invalid canonical checklist: {exc}")
        return 2
    if len({r["label"].casefold() for r in requirements}) != len(requirements):
        problems.append("Duplicate canonical control label in checklist.")
    if not requirements:
        problems.append(f"--gate {gate_key}: canonical checklist has no mandatory items.")
    spec = os.path.join(base, "00-spec-and-routing.md")
    verifier = os.path.join(os.path.dirname(os.path.abspath(__file__)), "verify-spec.py")
    spec_checked = None

    def check_spec():
        nonlocal spec_checked
        if spec_checked is not None:
            return spec_checked
        if not os.path.isfile(spec) or not os.path.isfile(verifier):
            problems.append("Gate 0 or conditional applicability requires the actual companion spec and gate-ready verifier.")
            spec_checked = False
        else:
            check = subprocess.run([sys.executable, verifier, "--gate-ready", spec],
                                   capture_output=True, text=True)
            spec_checked = check.returncode == 0
            if not spec_checked:
                problems.append("Companion spec is not gate-ready: " + check.stdout.strip())
            else:
                oks.append("Companion spec passed structural decision readiness checks.")
        return spec_checked

    # Gate 0 must verify the actual companion spec, not merely a matrix label.
    if gate_key == "orchestrator-intake":
        check_spec()

    # Reject duplicate numbered sections before selecting any one section.
    section_numbers = re.findall(r"^##[ \t]*(\d+)\.", text, re.M)
    for number in sorted(set(section_numbers)):
        if section_numbers.count(number) != 1:
            problems.append(f"Duplicate numbered report section §{number}.")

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
        resolved, err = evidence_path(evidence, base)
        if err:
            problems.append(f"§3 {case_id}: {err}.")
        else:
            verified_evidence_paths.add(resolved)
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
    matched_controls = set()
    assessed_conditions = set()
    listed_conditions = set()
    non_ui_controls_used = set()
    seen_items = set()
    if cov is not None:
        rows = table_rows(cov)
        if not rows:
            problems.append("§4 coverage matrix has no data rows.")
        for i, cells in enumerate(rows, 1):
            if len(cells) != 4:
                problems.append(f"§4 row {i}: expected 4 cells (item, test case, evidence, result), got {len(cells)}.")
                continue
            item, cases, evidence, result = cells[0], cells[1], cells[2], cells[3]
            label = item or f"row {i}"
            if item.casefold() in seen_items:
                problems.append(f"§4 duplicate coverage item: {label}.")
            seen_items.add(item.casefold())
            if not item:
                problems.append(f"§4 row {i}: mandatory item cell is empty.")
            references = []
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
            resolved, err = evidence_path(evidence, base)
            if err:
                problems.append(f"§4 '{label}': {err}")
            else:
                verified_evidence_paths.add(resolved)
            state = result.strip().upper()
            if state == "N/A":
                # N/A is a scope assessment, not a passed product test. Only an
                # exact canonical conditional control may use it.
                conditional = next((r for r in requirements if r["label"] == item and r.get("condition")), None)
                if conditional is None:
                    problems.append(f"§4 '{label}': N/A forbidden for unconditional or unknown control.")
                elif not check_spec():
                    problems.append(f"§4 '{label}': N/A requires gate-ready scope evidence.")
                else:
                    spec_text = open(spec, encoding="utf-8").read()
                    scope = section(spec_text, r"^##\s*11\.")
                    condition = conditional["condition"]
                    scope_case = "TC-SCOPE-" + condition.replace("_", "-").upper()
                    if scope_case not in {ref.upper() for ref in references}:
                        problems.append(f"§4 '{label}': N/A requires dedicated scope-assessment case {scope_case}.")
                    entries = re.findall(r"^[ \t]*-[ \t]*Applicability " + re.escape(condition)
                                         + r":[ \t]*(.+)$",
                                         scope or "", re.M)
                    approved = "Status: APPROVED (Gate 0)" in spec_text.splitlines()[0]
                    if not approved or len(entries) != 1 or not entries[0].startswith("OUT_OF_SCOPE — ") or len(entries[0].split()) < 6 or resolved != os.path.realpath(spec):
                        problems.append(f"§4 '{label}': N/A requires exact approved spec evidence and one substantive applicability record for {condition}.")
                    else:
                        matched_controls.add(item)
                        assessed_conditions.add(condition)
                        non_ui_controls_used.add(item)
            elif state == "PASS" and any(ref.upper().startswith("TC-SCOPE-") for ref in references):
                problems.append(f"§4 '{label}': scope-assessment case cannot authorize a PASS control.")
            elif state != "PASS":
                problems.append(f"§4 '{label}': result is '{result or '(empty)'}', not PASS — the gate cannot be PASS.")
            else:
                for requirement in requirements:
                    if item.casefold() == requirement["label"].casefold():
                        matched_controls.add(requirement["label"])

    # --- checklist diff (--gate) ---------------------------------------------
    missing = 0
    for req in requirements:
        if req["label"] not in matched_controls:
            problems.append(f"Checklist diff ({gate_key}): mandatory item MISSING from coverage matrix: {req['label']}")
            missing += 1
    if not missing and requirements:
        oks.append(f"Checklist diff ({gate_key}): all required controls checked or explicitly scope-assessed.")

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
                if target != "none" and non_ui_controls_used:
                    problems.append(
                        "Non-UI applicability cannot waive controls for a report declared web/mobile: "
                        + ", ".join(sorted(non_ui_controls_used))
                    )

    # --- §5 not tested ----------------------------------------------------------
    nt = section(text, r"^##\s*5\..*[Nn]ot tested")
    if nt is None:
        problems.append("§5 'Not tested / not covered' section is missing (it is mandatory; write 'None.' when empty).")
    else:
        if "[ACCEPTED GAP]" in nt.upper():
            problems.append("§5 [ACCEPTED GAP] cannot authorize technical PASS; authenticated exception handling is not implemented.")
        items = [ln.strip() for ln in nt.splitlines() if ln.strip().startswith(("- ", "* "))]
        nonempty = [ln.strip() for ln in nt.splitlines() if ln.strip()]
        if nonempty != ["None."] and (not items or any(ln not in items for ln in nonempty)):
            problems.append("§5 must contain only explicit exclusion bullets or the single line None.; unclassified text blocks PASS.")
        for it in items:
            if not it[2:].startswith("[OUT OF SCOPE] "):
                problems.append(f"§5 unaccepted gap blocks PASS: {it[2:].strip()[:90]}")
                continue
            exclusion = it[2 + len("[OUT OF SCOPE] "):].strip()
            if not check_spec():
                problems.append("§5 exclusion requires the approved gate-ready companion spec.")
                continue
            spec_text = open(spec, encoding="utf-8").read()
            approved = "Status: APPROVED (Gate 0)" in spec_text.splitlines()[0]
            excluded = section(spec_text, r"^###\s*4\.2\b", (r"^### ", r"^## ")) or ""
            exact = {line.strip()[2:].strip() for line in excluded.splitlines()
                     if line.strip().startswith(("- ", "* "))}
            condition = exclusion.removeprefix("Applicability ")
            if exclusion.startswith("Applicability ") and condition in assessed_conditions:
                listed_conditions.add(condition)
            if not approved or (exclusion not in exact and
                    not (exclusion.startswith("Applicability ") and condition in assessed_conditions)):
                problems.append(f"§5 unsupported exclusion (cite exact approved scope or assessed condition): {exclusion[:90]}")

    conditions = section(text, r"^##\s*7\..*[Cc]onditions")
    if conditions is None:
        problems.append("§7 Conditions to pass this gate is missing.")
    else:
        condition_lines = [ln.strip() for ln in conditions.splitlines() if ln.strip()]
        if not condition_lines or any(not re.fullmatch(r"- \[x\]\s+\S.*", ln, re.I)
                                      for ln in condition_lines):
            problems.append("§7 every condition must be explicitly checked [x]; no missing or unclassified condition.")
    status = section(text, r"^##\s*9\..*[Ss]tatus")
    if status is None or status.strip() != "COMPLETE":
        problems.append("§9 role report status must be exactly COMPLETE before PASS eligibility.")
    if len(re.findall(r"^##[ \t]+Assignment and evidence identity[ \t]*$", text, re.M)) != 1:
        problems.append("Exactly one Assignment and evidence identity section is required.")
    identity = section(text, r"^## Assignment and evidence identity\s*$")
    if identity is None:
        problems.append("Assignment and evidence identity section is missing.")
    else:
        def identity_field(name):
            values = re.findall(r"^[ \t]*-[ \t]*" + re.escape(name) + r":[ \t]*(.*?)[ \t]*$", identity, re.M)
            if len(values) != 1 or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:@/-]*", values[0]):
                problems.append(f"Exactly one concrete {name} identity is required.")
                return None
            if values[0].casefold() in {"unknown", "none", "tbd", "n/a", "placeholder"}:
                problems.append(f"{name} identity is unresolved.")
                return None
            return values[0].casefold()
        author = identity_field("Author")
        checker = identity_field("Independent checker")
        if author is not None and author == checker:
            problems.append("Author and independent checker identities must differ.")
    for condition in sorted(assessed_conditions - listed_conditions):
        problems.append(f"§5 missing explicit exclusion for assessed condition {condition}.")

    if not emit_evidence_json:
        for o in oks:
            print(f"  OK   {o}")
    for p in problems:
        print(f"  FAIL {p}")
    if problems:
        print(f"VERIFY-GATE: FAIL — {len(problems)} violation(s). This report is NOT submittable for a PASS verdict.")
        return 1
    if emit_evidence_json:
        print(json.dumps({"gate": gate_key, "evidence": [
            {"path": path, "sha256": evidence_digest(path)}
            for path in sorted(verified_evidence_paths)
        ]}, sort_keys=True))
    else:
        print("VERIFY-GATE: PASS — coverage matrix complete, evidence verified on disk, no unaccepted gaps.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
