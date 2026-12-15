#!/usr/bin/env python3
"""Validate page-level UX coverage records, not visual aesthetics.

Exit 0 = complete documented coverage with independent visual review.
Exit 2 = well-formed but pending/failed/uncovered mandatory checks.
Exit 1 = malformed/missing evidence or invalid schema.
"""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
STATUSES = ("default", "loading", "empty", "error", "success")
REQUIRED_CHECKS = ("interaction", "keyboard", "accessibility", "visual_hierarchy")
VALID = ("PASS", "PENDING", "FAIL", "NOT_APPLICABLE")
WIDTHS = {320, 390, 1440}
IP_CLASSES = ("private-preview", "public-preview", "production")
SOURCE_HANDLING = ("local-only", "excluded-from-deliverable", "server-protected")
IP_DISTRIBUTION = ("not-authorized", "approved")


def evidence(path, errors):
    if not isinstance(path, str) or not path.strip():
        errors.append("evidence path missing")
        return
    candidate = (ROOT / path).resolve()
    if not candidate.is_relative_to(ROOT):
        errors.append("evidence path escapes repository: " + path)
    elif not candidate.is_file():
        errors.append("evidence path does not exist: " + path)


def check_entry(name, entry, errors, blockers):
    if not isinstance(entry, dict) or entry.get("result") not in VALID:
        errors.append(name + ": must specify a valid result")
        return
    result = entry["result"]
    if result == "PASS":
        evidence(entry.get("evidence"), errors)
    elif result == "NOT_APPLICABLE":
        if not isinstance(entry.get("note"), str) or len(entry["note"].strip()) < 12:
            errors.append(name + ": NOT_APPLICABLE needs a substantive reason")
    else:
        blockers.append(name + " = " + result)

def check_ip_protection(record, artifact, errors, blockers):
    if not isinstance(record, dict):
        errors.append("ip_protection: mandatory source/IP review missing")
        return
    classification = record.get("classification")
    source = record.get("source_handling")
    distribution = record.get("distribution")
    status = record.get("result")
    if classification not in IP_CLASSES:
        errors.append("ip_protection.classification: invalid/missing")
    if source not in SOURCE_HANDLING:
        errors.append("ip_protection.source_handling: invalid/missing")
    if distribution not in IP_DISTRIBUTION:
        errors.append("ip_protection.distribution: invalid/missing")
    if status not in ("PASS", "PENDING", "FAIL"):
        errors.append("ip_protection.result: PASS/PENDING/FAIL required")
        return
    if classification in ("private-preview", "public-preview"):
        label = record.get("watermark", "")
        if not isinstance(label, str) or len(label.strip()) < 14 or (
            "©" not in label and "copyright" not in label.lower()
        ):
            errors.append("ip_protection.watermark: owner copyright notice required")
    if classification == "private-preview" and distribution == "approved":
        errors.append("private-preview cannot be approved for distribution")
    if classification == "public-preview" and source != "excluded-from-deliverable":
        blockers.append("public preview has not excluded private source")
    if classification == "production" and source == "local-only":
        blockers.append("production cannot rely on local-only source handling")
    if (classification in ("private-preview", "public-preview") and
            isinstance(artifact, str) and artifact.endswith((".html", ".htm"))):
        target = (ROOT / artifact).resolve()
        if target.is_relative_to(ROOT) and target.is_file():
            contents = target.read_text(encoding="utf-8", errors="replace")
            if "data-ip-watermark=" not in contents:
                errors.append("ip_protection: actual HTML lacks static watermark")
            if classification == "public-preview" and any(
                indicator in contents
                for indicator in ('<script id="data"', 'sourcePrefix',
                                  '.worktrees/', 'lib/features/',
                                  '-----BEGIN PRIVATE KEY-----')
            ):
                blockers.append("public HTML contains potential private source")
    if status == "PASS":
        evidence(record.get("evidence"), errors)
    else:
        blockers.append("ip_protection = " + status)


def verify(data):
    errors, blockers = [], []
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        return ["schema_version must be 1"], []
    for name in ("page", "artifact_path", "purpose", "first_action", "design_source"):
        if not isinstance(data.get(name), str) or len(data[name].strip()) < 8:
            errors.append("missing/substantively empty: " + name)
    evidence(data.get("artifact_path"), errors)
    states = data.get("statuses")
    if not isinstance(states, dict):
        errors.append("statuses must be a mapping")
    else:
        for name in STATUSES:
            check_entry("state." + name, states.get(name), errors, blockers)
    for name in REQUIRED_CHECKS:
        check_entry(name, data.get(name), errors, blockers)
    check_ip_protection(data.get("ip_protection"), data.get("artifact_path"),
                        errors, blockers)
    responsive = data.get("responsive")
    if not isinstance(responsive, list):
        errors.append("responsive must be a list")
    else:
        widths = set()
        for item in responsive:
            if not isinstance(item, dict) or not isinstance(item.get("width"), int):
                errors.append("invalid responsive viewport entry")
                continue
            width = item["width"]
            if width in widths:
                errors.append(f"duplicate responsive width: {width}")
            widths.add(width)
            result = item.get("result")
            if result not in ("PASS", "PENDING", "FAIL"):
                errors.append(f"viewport {width}: invalid result")
            elif result == "PASS":
                evidence(item.get("screenshot"), errors)
            else:
                blockers.append(f"viewport {width} = {result}")
        if not WIDTHS.issubset(widths):
            errors.append("missing required viewport coverage: " +
                          str(sorted(WIDTHS - widths)))
    defects = data.get("critical_open_defects")
    if not isinstance(defects, list) or not all(
            isinstance(item, str) for item in defects):
        errors.append("critical_open_defects must be a string array")
    elif defects:
        blockers.append("critical open defects: " + ", ".join(defects))
    review = data.get("independent_review")
    if not isinstance(review, dict) or review.get("result") not in VALID:
        errors.append("independent_review requires result")
    elif review.get("result") == "PASS":
        if not isinstance(review.get("reviewer"), str) or len(
                review["reviewer"].strip()) < 3:
            errors.append("independent reviewer identity missing")
        evidence(review.get("evidence"), errors)
    else:
        blockers.append("independent visual review pending")
    if not isinstance(data.get("not_tested"), list):
        errors.append("not_tested must be a list")
    elif data["not_tested"]:
        blockers.append("unverified UX scope explicitly listed")
    return errors, blockers


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 scripts/verify-page-ux.py path/to/UX_REVIEW.json")
        return 1
    path = Path(sys.argv[1])
    try:
        data = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError) as exc:
        print("UX_REVIEW: ERROR", str(exc))
        return 1
    errors, blockers = verify(data)
    for item in errors:
        print("ERROR:", item)
    for item in blockers:
        print("BLOCKED:", item)
    if errors:
        print("UX_REVIEW: INVALID")
        return 1
    if blockers:
        print("UX_REVIEW: BLOCKED", len(blockers), "unverified items")
        return 2
    print("UX_REVIEW: COVERAGE_COMPLETE — screenshot inspection is still required")
    return 0


if __name__ == "__main__":
    sys.exit(main())
