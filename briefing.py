"""
briefing.py
-----------
Turns structured NOTAM records into a plain-language briefing, grouped by
airport and ordered by severity (HIGH > MEDIUM > LOW) -- the kind of digest
a dispatcher would actually read before a briefing, rather than raw NOTAM text.
"""

SEVERITY_ORDER = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}


def _format_dt(dt) -> str:
    if dt is None:
        return "N/A"
    return dt.strftime("%d %b %Y %H:%M") + "Z"


def _summarize(record: dict) -> str:
    subject = record.get("subject", "Unknown")
    condition = record.get("condition", "")
    valid_from = _format_dt(record.get("valid_from"))
    valid_until = "Permanent" if record.get("valid_until") == "PERM" else _format_dt(record.get("valid_until"))
    description = (record.get("description") or "").strip()

    return (
        f"{subject} — {condition}. {description} "
        f"Effective {valid_from} until {valid_until}."
    )


def generate_briefing(records: list) -> str:
    by_location = {}
    for r in records:
        by_location.setdefault(r.get("location", "UNKNOWN"), []).append(r)

    lines = ["AERONAUTICAL BRIEFING SUMMARY", "=" * 60]
    for loc in sorted(by_location):
        lines.append(f"\n{loc}")
        lines.append("-" * len(loc))
        recs = sorted(by_location[loc], key=lambda r: SEVERITY_ORDER.get(r["severity"], 3))
        for r in recs:
            lines.append(f"  [{r['severity']:<6}] {r['notam_id']}: {_summarize(r)}")

    return "\n".join(lines)
