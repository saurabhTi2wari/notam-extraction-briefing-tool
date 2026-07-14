"""
parser.py
---------
Parses raw ICAO-format NOTAM text into structured Python dicts.

A NOTAM looks like:

    A1234/26 NOTAMN
    Q) VIDP/QMRLC/IV/NBO/A/000/999/2832N07707E005
    A) VIDP
    B) 2607141200
    C) 2607281800
    E) RWY 10/28 CLSD DUE WIP.

This module extracts the Q-line (FIR, subject/condition Q-code, traffic,
purpose, scope, vertical limits, coordinates), item A (location), item B/C
(validity window), item D (schedule, if present) and item E (free-text
description), then classifies each NOTAM into a severity band.

NOTE: The Q-code dictionaries below cover a representative subset of codes
for demonstration purposes -- not the full ICAO Doc 8126 table.
"""

import re
from datetime import datetime, timezone

# --- Q-code lookup tables (subset, for demo purposes) ----------------------

SUBJECT_CODES = {
    "MR": "Runway",
    "MX": "Taxiway",
    "MN": "Apron/Parking area",
    "OB": "Obstacle",
    "NB": "NDB (Non-Directional Beacon)",
    "NV": "VOR",
    "IL": "ILS",
    "FA": "Aerodrome",
    "LR": "Runway lighting",
    "AL": "Approach lighting",
}

CONDITION_CODES = {
    "LC": "Closed",
    "AS": "Unserviceable",
    "CE": "Erected/Installed",
    "CD": "Displaced",
    "LT": "Limited",
    "XX": "Other",
}

HEADER_RE = re.compile(r"([A-Z]\d{3,4}/\d{2})\s+(NOTAM[NRC])")


def _parse_datetime(value: str):
    """ICAO date-time group is YYMMDDHHMM (Zulu)."""
    try:
        return datetime.strptime(value[:10], "%y%m%d%H%M").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def classify_severity(record: dict) -> str:
    """Rough severity classification from the condition code and free text."""
    desc = (record.get("description") or "").upper()
    condition = (record.get("condition") or "").upper()

    if "PARTIALLY" in desc or "LIMITED" in desc or condition == "LIMITED":
        return "MEDIUM"

    high_kw = ["CLSD", "CLOSED", "U/S", "UNSERVICEABLE", "OUT OF SERVICE", "DANGER"]
    if any(k in desc for k in high_kw) or condition in {"CLOSED", "UNSERVICEABLE"}:
        return "HIGH"

    medium_kw = ["WIP", "WORK IN PROGRESS", "DISPLACED", "REDUCED", "ERECTED"]
    if any(k in desc for k in medium_kw) or condition == "ERECTED/INSTALLED":
        return "MEDIUM"

    return "LOW"


def parse_notam(raw: str) -> dict:
    """Parse a single raw NOTAM block into a structured dict."""
    lines = [ln.strip() for ln in raw.strip().splitlines() if ln.strip()]
    record = {"raw_text": raw.strip()}

    header_match = HEADER_RE.match(lines[0]) if lines else None
    if header_match:
        record["notam_id"], record["series"] = header_match.groups()

    for line in lines[1:]:
        if line.startswith("Q)"):
            parts = line[2:].strip().split("/")
            if len(parts) >= 8:
                q_code = parts[1]
                record["fir"] = parts[0]
                record["q_code"] = q_code
                record["subject"] = SUBJECT_CODES.get(q_code[1:3], q_code[1:3])
                record["condition"] = CONDITION_CODES.get(q_code[3:5], q_code[3:5])
                record["traffic"] = parts[2]
                record["purpose"] = parts[3]
                record["scope"] = parts[4]
                record["lower_limit"] = parts[5]
                record["upper_limit"] = parts[6]
                record["coordinates"] = parts[7]
        elif line.startswith("A)"):
            record["location"] = line[2:].strip()
        elif line.startswith("B)"):
            record["valid_from"] = _parse_datetime(line[2:].strip())
        elif line.startswith("C)"):
            val = line[2:].strip()
            record["valid_until"] = "PERM" if val.upper().startswith("PERM") else _parse_datetime(val)
        elif line.startswith("D)"):
            record["schedule"] = line[2:].strip()
        elif line.startswith("E)"):
            record["description"] = line[2:].strip()

    record["severity"] = classify_severity(record)
    return record


def parse_feed(text: str) -> list:
    """Split a raw feed (multiple NOTAMs separated by blank lines) and parse each."""
    blocks = [b for b in re.split(r"\n\s*\n", text.strip()) if b.strip()]
    return [parse_notam(block) for block in blocks]
