"""
main.py
-------
End-to-end demo:
  1. Read a raw NOTAM feed (sample_notams.txt)
  2. Parse every NOTAM into structured fields (parser.py)
  3. Load them into a searchable SQLite database (database.py)
  4. Verify parsed fields against the original source text (verify.py)
  5. Generate a plain-language briefing summary (briefing.py)

Run:  python main.py
"""

from pathlib import Path

from parser import parse_feed
from database import init_db, insert_records, search, counts_by_severity
from briefing import generate_briefing
from verify import verify_records, summarize_verification

FEED_PATH = Path(__file__).parent / "sample_notams.txt"
DB_PATH = Path(__file__).parent / "notams.db"
BRIEFING_PATH = Path(__file__).parent / "briefing_report.txt"


def main():
    raw_feed = FEED_PATH.read_text()
    records = parse_feed(raw_feed)
    print(f"Parsed {len(records)} NOTAMs from feed.\n")

    # --- Load into searchable database -------------------------------
    conn = init_db(str(DB_PATH))
    insert_records(conn, records)

    print("Counts by severity:")
    for severity, count in counts_by_severity(conn).items():
        print(f"  {severity}: {count}")

    print("\nExample search — HIGH severity NOTAMs at VIDP:")
    for row in search(conn, location="VIDP", severity="HIGH"):
        print(f"  {row}")

    # --- Verify parsed data against source text ------------------------
    print()
    results = verify_records(records)
    print(summarize_verification(results))

    # --- Generate plain-language briefing -------------------------------
    briefing_text = generate_briefing(records)
    BRIEFING_PATH.write_text(briefing_text)
    print(f"\nBriefing written to {BRIEFING_PATH.name}\n")
    print(briefing_text)

    conn.close()


if __name__ == "__main__":
    main()
