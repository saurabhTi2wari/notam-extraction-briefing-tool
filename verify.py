"""
verify.py
---------
Cross-checks parsed fields back against the original raw NOTAM text, so
parsing errors surface immediately instead of silently corrupting the
briefing. Each record is re-checked independently of the parser logic
(simple substring/regex checks against raw_text) to catch extraction bugs.
"""

import re


def verify_record(record: dict) -> dict:
    raw = record.get("raw_text", "")
    checks = {
        "notam_id": bool(record.get("notam_id")) and record["notam_id"] in raw,
        "location": bool(record.get("location")) and re.search(
            r"A\)\s*" + re.escape(record["location"]), raw
        ) is not None,
        "q_code": bool(record.get("q_code")) and record["q_code"] in raw,
        "description": bool(record.get("description")) and record["description"] in raw,
    }
    return {
        "notam_id": record.get("notam_id"),
        "checks": checks,
        "match": all(checks.values()),
    }


def verify_records(records: list) -> list:
    return [verify_record(r) for r in records]


def summarize_verification(results: list) -> str:
    total = len(results)
    matched = sum(1 for r in results if r["match"])
    lines = [f"Verification: {matched}/{total} NOTAMs fully matched source text ({matched/total*100:.0f}%)."]
    for r in results:
        if not r["match"]:
            failed_fields = [k for k, v in r["checks"].items() if not v]
            lines.append(f"  MISMATCH {r['notam_id']}: failed fields -> {', '.join(failed_fields)}")
    return "\n".join(lines)
