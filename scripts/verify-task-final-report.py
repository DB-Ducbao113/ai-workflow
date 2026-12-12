#!/usr/bin/env python3
"""Validate the four required sections in an Agent Company OS closeout report."""

from __future__ import annotations

from pathlib import Path
import re
import sys

STATUSES = {"PASS", "FAIL", "BLOCKED", "NOT_RUN"}
STOP_REASONS = {
    "VERIFIED_COMPLETE", "BLOCKED_EXTERNAL", "FAILED_TEST",
    "ENVIRONMENT_LIMIT", "USER_DECISION", "PARTIAL_SCOPE",
}


def check(text: str) -> list[str]:
    errors: list[str] = []
    parts = re.split(r"(?m)^## ([1-4])\. [^\n]+\n", text)
    sections: dict[int, str] = {}
    for i in range(1, len(parts) - 1, 2):
        n = int(parts[i])
        if n in sections:
            errors.append(f"duplicate section {n}")
        sections[n] = parts[i + 1]
    for i in range(1, 5):
        if i not in sections:
            errors.append(f"missing section {i}")

    def field(section: int, key: str) -> str:
        vals = re.findall(rf"(?im)^{re.escape(key)}:\s*(.*?)\s*$", sections.get(section, ""))
        if len(vals) != 1 or not vals[0].strip():
            errors.append(f"missing/duplicate {key} in section {section}")
            return ""
        return vals[0].strip()

    complete = field(1, "Plan complete").upper()
    if complete not in {"YES", "NO"}:
        errors.append("Plan complete must be YES or NO")
    planned_str, done_str = field(1, "Planned items"), field(1, "Completed items")
    planned = int(planned_str) if planned_str.isdigit() else -1
    done = int(done_str) if done_str.isdigit() else -1
    if planned < 1 or not 0 <= done <= planned:
        errors.append("invalid planned/completed counts")

    rows = []
    for line in sections.get(2, "").splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(cells) < 4 or not re.fullmatch(r"T-[A-Za-z0-9_-]+", cells[0]):
            continue
        status = cells[2].strip(chr(96) + " ").upper()
        if status not in STATUSES:
            errors.append(f"{cells[0]} invalid status: {status}")
        if len(cells[1]) < 5 or len(cells[3]) < 12:
            errors.append(f"{cells[0]} lacks substantive evidence or blocker")
        rows.append((cells[0], status))
    if not rows or len({x[0] for x in rows}) != len(rows):
        errors.append("missing or duplicate unique task rows")
    if len(rows) != planned:
        errors.append(f"planned {planned} rows but found {len(rows)}")
    passed = sum(status == "PASS" for _, status in rows)
    if passed != done:
        errors.append(f"completed {done} but PASS rows {passed}")
    if complete == "YES" and (passed != planned or done != planned):
        errors.append("YES requires every planned item PASS")
    if complete == "NO" and passed == planned and done == planned:
        errors.append("NO contradicts all items PASS")

    reason = field(3, "Stop reason").upper()
    if reason not in STOP_REASONS:
        errors.append("invalid stop reason")
    detail = field(3, "Stop details")
    if len(detail) < 20:
        errors.append("stop details need a concrete explanation")
    if complete == "YES" and reason != "VERIFIED_COMPLETE":
        errors.append("YES requires VERIFIED_COMPLETE")
    if complete == "NO" and reason == "VERIFIED_COMPLETE":
        errors.append("NO cannot use VERIFIED_COMPLETE")
    field(4, "User action required")
    if len(field(4, "Next action")) < 20:
        errors.append("next action must be specific")
    return errors


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: verify-task-final-report.py <report.md>")
        return 2
    try:
        report = Path(argv[1]).read_text(encoding="utf-8")
    except OSError as exc:
        print(f"REPORT ERROR: {exc}")
        return 2
    errors = check(report)
    for e in errors:
        print("CLOSEOUT FAIL:", e)
    if errors:
        return 1
    print("TASK CLOSEOUT PASS: four complete and consistent report sections")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
