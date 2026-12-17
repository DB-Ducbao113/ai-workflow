#!/usr/bin/env python3
"""verify-spec.py — mechanical checker for SPEC files (Spec law).

Usage:  python3 scripts/verify-spec.py <spec.md>
        python3 scripts/verify-spec.py --gate-ready <spec.md>

A spec (templates/SPEC.template.md) must pass formal checks while being drafted.
Gate 0 additionally requires --gate-ready. It enforces the mechanical half of
the Spec law (workflow/MASTER-WORKFLOW.md):

  1. The header is filled in (no template placeholder).
  2. All 14 sections (§0–§13) are present.
  3. Every section carries substantive content — not an empty body and not
     leftover template placeholders.
  4. §4.2 Out of Scope has at least one specific item and is not the generic
     "everything else".
  5. §5 has unique numeric REQ IDs and substantive requirement text.
  6. §8 Success criteria contain at least one measurable token (a number,
     a threshold, a percentage) — adjectives are not criteria.
  7. Every [TBC] line in §10 names an owner and a settle date.
  8. §11 records the module/layer scope (Scope containment law): the owning
     module(s) and the layers explicitly out of scope, both filled in.
  9. A reported §12 coverage tally reconciles with unique mapped inventory
     rows and Unmapped: 0. Only a draft may explicitly mark it Not applicable.

Gate-ready mode also checks exactly one explicit scope-authority record,
a dated evidence locator, rationale, zero pending material decisions, all 12
reasoned routing answers with mandatory YES implications, and a reconciled
source inventory even for short requests.
It does not authenticate consent or replace independent review.

What it cannot check: whether the content is TRUE or deep enough — a spec
can be formally complete and still shallow. Depth is judged by the checker
roles and the user at Gate 0; this script makes the formal gaps — the ones
agents most often skip — impossible to hide.

Exit codes: 0 = presentable · 1 = violations found · 2 = usage/file error.
Pure standard library; no network; deterministic.
"""
from datetime import date
import os
import re
import sys


def get_section(lines, heading_re, stop_res):
    start = None
    for i, ln in enumerate(lines):
        if re.match(heading_re, ln):
            start = i + 1
            break
    if start is None:
        return None
    body = []
    for ln in lines[start:]:
        if any(re.match(p, ln) for p in stop_res):
            break
        body.append(ln)
    return body


def substantive_words(body):
    """Word count after removing placeholders, ellipses and table chrome."""
    text = "\n".join(body)
    text = re.sub(r"\[[^\]]*\]", " ", text)          # [placeholders]
    text = text.replace("…", " ").replace("...", " ")
    text = re.sub(r"\|?\s*:?-{3,}:?\s*", " ", text)  # table separators
    text = text.replace("|", " ")
    return len(re.findall(r"[A-Za-z0-9]+", text))


def main(argv):
    args = argv[1:]
    gate_ready = "--gate-ready" in args
    if gate_ready:
        args = [a for a in args if a != "--gate-ready"]
    if len(args) != 1 or argv[1:].count("--gate-ready") > 1 or args[0].startswith("--"):
        print("usage: python3 scripts/verify-spec.py [--gate-ready] <spec.md>")
        return 2
    path = args[0]
    if not os.path.isfile(path):
        print(f"ERROR: spec not found: {path}")
        return 2
    text = open(path, encoding="utf-8").read()
    lines = text.splitlines()
    problems, oks = [], []

    # 1. header
    if "[Task name]" in text:
        problems.append("Header still carries the template placeholder '[Task name]'.")
    elif not lines or not lines[0].startswith("# SPEC:"):
        problems.append("First line is not a filled '# SPEC: <name>' header.")

    # 2 + 3. sections present and substantive
    sections = {}
    numbers = re.findall(r"^##[ \t]*(\d+)\.", text, re.M)
    for number in sorted(set(numbers)):
        if numbers.count(number) != 1:
            problems.append(f"Duplicate numbered spec section §{number}.")
    for n in range(14):
        body = get_section(lines, rf"^##\s*{n}\.", (r"^##\s",))
        sections[n] = body
        if body is None:
            problems.append(f"Section §{n} is missing.")
        elif substantive_words(body) < 2:
            problems.append(f"Section §{n} has no substantive content (empty or placeholders only).")
    if all(sections[n] is not None for n in range(14)):
        oks.append("All 14 sections present.")

    def sec_text(n):
        return "\n".join(sections[n] or [])

    # Drafts may be incomplete with respect to user decisions. Gate readiness
    # cannot be asserted merely because all template sections are populated.
    if gate_ready:
        def field(label):
            values = re.findall(r"^[ \t]*-[ \t]*" + re.escape(label) + r":[ \t]*(.*?)[ \t]*$",
                                sec_text(1), re.M)
            if len(values) != 1:
                problems.append(f"§1 requires exactly one {label} field.")
                return ""
            return values[0].strip()

        authority = field("Scope authority")
        evidence = field("Authority evidence")
        rationale = field("Authority rationale")
        pending = field("Pending material decisions")
        if authority not in {"EXISTING_AUTHORIZATION", "EXPLICIT_DECISION"}:
            problems.append("§1 scope authority unresolved; WAITING_USER is not gate-ready.")
        dates = re.findall(r"\b\d{4}-\d{2}-\d{2}\b", evidence)
        def valid_date(value):
            try:
                date.fromisoformat(value)
                return True
            except ValueError:
                return False
        if substantive_words([evidence]) < 4 or not dates or not all(valid_date(d) for d in dates):
            problems.append("§1 authority evidence requires a dated substantive source locator and scope.")
        if substantive_words([rationale]) < 4:
            problems.append("§1 authority rationale must be substantive.")
        if pending != "NONE":
            problems.append("§1 pending material decisions must be NONE before Gate 0 PASS.")
        if not problems:
            oks.append("§1 decision readiness structurally checked; independently verify actual authorization.")

    # 4. out of scope specific
    s4 = get_section(lines, r"^###\s*4\.2", (r"^###\s", r"^##\s")) or []
    s4t = "\n".join(s4)
    if "everything else" in s4t.lower():
        problems.append("§4.2 Out of Scope is generic ('everything else') — name the specific exclusions.")
    bullets = [ln for ln in s4 if ln.strip().startswith(("- ", "* "))]
    if not bullets and substantive_words(s4) < 4:
        problems.append("§4.2 Out of Scope lists no specific excluded item.")

    # 5. requirement IDs
    req_lines = re.findall(r"^[ \t]*(?:[-*][ \t]+|\|[ \t]*)?(REQ-[0-9]+)[ \t]*(?::|\|)[ \t]*(.*)$",
                           sec_text(5), re.M)
    req_ids = [key for key, _ in req_lines]
    if not req_ids or len(set(req_ids)) != len(req_ids) or any(substantive_words([body]) < 3 for _, body in req_lines):
        problems.append("§5 requires unique numeric REQ IDs with substantive requirement text.")


    # 6. measurable success criteria
    criteria = [
        (line.strip(), line)
        for line in (sections[8] or [])
        if line.strip().startswith(("- ", "* "))
    ]
    if not criteria:
        problems.append("§8 requires at least one explicit success criterion bullet.")
    for criterion, raw in criteria:
        measured = re.sub(
            r"^(?:[-*]\s+)?(?:\[[ xX]\]\s*)?(?:SC-\d+\s*:\s*)?",
            "", criterion, flags=re.I
        )
        if not re.search(r"\d|%|<|>", measured):
            problems.append(
                f"§8 criterion is not mechanically measurable (exclude its SC identifier): {criterion[:100]}"
            )
        elif substantive_words([measured]) < 4:
            problems.append(f"§8 criterion needs a measurable condition: {criterion[:100]}")

    # 7. TBC owner + date
    for ln in (sections[10] or []):
        if "[TBC]" in ln:
            if "owner" not in ln.lower() or not re.search(r"\d{4}-\d{2}-\d{2}", ln):
                problems.append(f"§10 [TBC] without owner and/or settle date: {ln.strip()[:80]}")

    # 8. module/layer scope in §11
    s11 = sec_text(11)
    for label, pat in (("Owning module(s)", r"Owning module\(s\)/domain in scope:\s*(.+)"),
                       ("Layers explicitly OUT", r"Layers/modules explicitly OUT of scope:\s*(.+)")):
        m = re.search(pat, s11)
        val = re.sub(r"\[[^\]]*\]", " ", m.group(1)) if m else ""
        if len(re.findall(r"[A-Za-z0-9]+", val)) < 2:
            problems.append(f"§11 module/layer scope: '{label}' is missing or unfilled (Scope containment law).")

    if gate_ready:
        route_answers = re.findall(r"^[ \t]*-[ \t]*Q(0[1-9]|1[0-2]):[ \t]*(YES|NO)[ \t]*—[ \t]*(.*)$", s11, re.M)
        if (sorted(q for q, _, _ in route_answers) != [f"{n:02d}" for n in range(1, 13)]
                or any(substantive_words([reason]) < 3 for _, _, reason in route_answers)):
            problems.append("§11 requires exactly one reasoned YES/NO answer for each Q01–Q12.")
        core_roles = {"orchestrator-intake", "business-analyst", "solution-architect", "ui-ux-design",
                      "security-engineer", "developer", "code-review", "integration-engineer", "qa-tester", "release-devops"}
        routes = []
        for line in s11.splitlines():
            if not line.strip().startswith("|"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) == 5 and cells[1] in core_roles:
                routes.append(cells)
        if {r[1] for r in routes} != core_roles or len(routes) != len(core_roles):
            problems.append("§11 requires exactly one route decision for each canonical core role.")
        for order, role, decision, reason, handoff in routes:
            if decision not in {"SELECTED", "SKIPPED"} or substantive_words([reason]) < 3 or substantive_words([handoff]) < 2:
                problems.append(f"§11 route for {role} needs a resolved decision, substantive reason and handoff/substitution.")
            if role == "orchestrator-intake" and decision != "SELECTED":
                problems.append("§11 Orchestrator cannot be skipped for a Gate 0 spec.")
        # The deterministic YES implications of the canonical routing matrix.
        # An independent reviewer still determines whether the answers are true
        # and whether additional task-type/risk rules activate other roles.
        mandatory_by_yes = {
            "01": {"business-analyst"}, "02": {"solution-architect"},
            "03": {"ui-ux-design"}, "04": {"solution-architect", "developer"},
            "05": {"solution-architect"}, "06": {"security-engineer"},
            "07": {"integration-engineer"}, "08": {"qa-tester"},
            "09": {"release-devops"}, "10": {"qa-tester", "developer"},
            "11": {"qa-tester"}, "12": {"ui-ux-design"},
        }
        selected = {r[1] for r in routes if r[2] == "SELECTED"}
        for question, answer, _ in route_answers:
            if answer == "YES":
                for role in sorted(mandatory_by_yes[question] - selected):
                    problems.append(f"§11 Q{question}=YES requires SELECTED role {role}.")


    # 9. coverage zero-drop
    s12 = sec_text(12)
    totals = re.findall(r"Segments:[ \t]*(\d+)[ \t]*·[ \t]*Mapped:[ \t]*(\d+)[ \t]*·[ \t]*Unmapped:[ \t]*(\d+)", s12)
    unmapped_mentions = re.findall(r"\bUnmapped:[ \t]*\d+", s12)
    if totals:
        if len(totals) != 1 or len(unmapped_mentions) != 1:
            problems.append("§12 must contain exactly one coverage tally.")
        else:
            segments, mapped, unmapped = map(int, totals[0])
            segment_rows = re.findall(r"^[ \t]*\|[ \t]*(S-\d+)[ \t]*\|([^\n]+)$", s12, re.M)
            ids = [key for key, _ in segment_rows]
            if segments <= 0 or segments != mapped + unmapped or unmapped != 0:
                problems.append("§12 inconsistent coverage counts or Unmapped is not 0.")
            elif len(ids) != segments or len(set(ids)) != segments:
                problems.append("§12 coverage tally must match unique inventory segment rows.")
            elif any(not re.search(r"\|[ \t]*mapped[ \t]*\|[ \t]*$", row, re.I) for _, row in segment_rows):
                problems.append("§12 inventory rows must record mapped status.")
            else:
                req_defined = set(re.findall(r"\bREQ-\d+\b", sec_text(5)))
                row_issues = []
                for key, row in segment_rows:
                    cells = [cell.strip() for cell in row.split("|")]
                    # The first split cell is the text following the S-ID.
                    description = cells[0] if len(cells) > 0 else ""
                    handled = cells[2] if len(cells) > 2 else ""
                    kind = cells[1] if len(cells) > 1 else ""
                    if substantive_words([description]) < 2 or substantive_words([kind]) < 1:
                        row_issues.append(f"{key} has no substantive source description or type")
                        continue
                    if not handled or handled in {"-", "—", "none", "n/a"}:
                        row_issues.append(f"{key} has no handled-at destination")
                        continue
                    destinations = set(re.findall(r"\bREQ-\d+\b", handled))
                    if destinations - req_defined:
                        row_issues.append(
                            f"{key} maps to undefined requirement(s): {', '.join(sorted(destinations - req_defined))}"
                        )
                    elif not destinations and substantive_words([handled]) < 2:
                        row_issues.append(f"{key} has no substantive handled-at destination")
                if row_issues:
                    problems.extend("§12 coverage: " + issue + "." for issue in row_issues)
                else:
                    oks.append("§12 coverage: tally, mapped source rows, destinations and REQ references reconcile.")
    elif unmapped_mentions or gate_ready:
        problems.append("§12 requires one consistent numeric segment/mapped/unmapped tally and inventory.")
    elif "Not applicable" not in s12:
        problems.append("§12 reports no coverage result and is not marked Not applicable.")

    for o in oks:
        print(f"  OK   {o}")
    for p in problems:
        print(f"  FAIL {p}")
    if problems:
        print(f"VERIFY-SPEC: FAIL — {len(problems)} violation(s). Repair within scope or ask the specific missing material decision; no Gate 0 PASS.")
        return 1
    print("VERIFY-SPEC: PASS — spec is formally complete (all sections, measurable criteria, owned TBCs, module scope, zero-drop coverage).")
    if gate_ready:
        print("GATE-READY: structural decision checks PASS; not authentication, independent review, or a gate verdict.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
