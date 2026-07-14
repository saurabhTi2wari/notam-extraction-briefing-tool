# NOTAM Extraction & Briefing Tool

**Personal project — portfolio/demo use. Sample NOTAMs are fictional dummy data.**

## Purpose
Parses raw ICAO-format NOTAM text feeds, extracts structured fields (location/FIR,
validity window, affected system, condition), stores them in a searchable database,
categorises them by airport and severity, and auto-generates plain-language briefing
summaries — the kind of digest a dispatcher would read before a flight, rather than
raw NOTAM text.

## How it works
1. **`parser.py`** — reads raw NOTAM blocks (Q/A/B/C/D/E item lines) and extracts:
   - Location (ICAO airport code) and FIR
   - Validity window (`valid_from` / `valid_until`, parsed from ICAO date-time groups)
   - Subject and condition, decoded from the Q-code (e.g. `QMRLC` → Runway / Closed)
   - Free-text description
   - A rule-based **severity** rating (HIGH / MEDIUM / LOW) from keywords and condition
2. **`database.py`** — loads parsed NOTAMs into SQLite so they can be searched by
   location or severity instead of scrolled through as raw text.
3. **`verify.py`** — cross-checks each parsed field back against the original raw
   text (independent of the parsing logic) and reports a match percentage, catching
   extraction errors before they reach a briefing.
4. **`briefing.py`** — groups NOTAMs by airport, orders them HIGH → MEDIUM → LOW,
   and writes a plain-language summary (`briefing_report.txt`).
5. **`main.py`** — runs the full pipeline end to end.

## Run it
```bash
python main.py
```
This parses `sample_notams.txt` (8 sample NOTAMs across VIDP/VABB/VOMM/VECC),
loads them into `notams.db`, prints a verification report, and writes
`briefing_report.txt`.

## Sample output
```
Parsed 8 NOTAMs from feed.

Counts by severity:
  HIGH: 6
  MEDIUM: 2

Verification: 8/8 NOTAMs fully matched source text (100%).
```

## Scope & limitations
- The Q-code subject/condition dictionaries in `parser.py` cover a representative
  subset for demonstration, not the full ICAO Doc 8126 table.
- Severity classification is a simple keyword/condition rule set, not an
  operational risk model.
- All sample NOTAMs are fictional and created for demonstration purposes only.
