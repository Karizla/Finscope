"""Read and validate FinScope's demo headline data."""

import csv
from io import StringIO
from pathlib import Path


DEMO_DATA_PATH = Path(__file__).resolve().parent / "data" / "demo_headlines.csv"
REQUIRED_COLUMNS = {"headline_id", "headline", "data_type"}
DEMO_DATA_TYPE = "demo_synthetic"


def load_demo_headlines():
    """Load demo headlines and reject rows that are not clearly marked demo."""
    with DEMO_DATA_PATH.open(encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        if reader.fieldnames is None or not REQUIRED_COLUMNS.issubset(reader.fieldnames):
            raise ValueError(
                "Demo CSV must include headline_id, headline, and data_type columns."
            )

        rows = list(reader)

    if not rows:
        raise ValueError("Demo CSV must contain at least one headline.")

    for row_number, row in enumerate(rows, start=2):
        if not row["headline_id"].strip() or not row["headline"].strip():
            raise ValueError(f"Demo CSV row {row_number} has a blank ID or headline.")
        if row["data_type"].strip() != DEMO_DATA_TYPE:
            raise ValueError(
                f"Demo CSV row {row_number} must use data_type '{DEMO_DATA_TYPE}'."
            )

    return rows


def parse_uploaded_csv(file_bytes):
    """Read a user CSV with a headline column and optional reference labels."""
    try:
        csv_text = file_bytes.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise ValueError("Save the CSV as UTF-8, then upload it again.") from error

    reader = csv.DictReader(StringIO(csv_text))
    if reader.fieldnames is None:
        raise ValueError("The CSV is empty or has no header row.")

    headers = [header.strip().lower() if header else "" for header in reader.fieldnames]
    if any(not header for header in headers):
        raise ValueError("Every CSV column needs a name.")
    if len(headers) != len(set(headers)):
        raise ValueError("CSV column names must be unique, ignoring capitalization.")
    reader.fieldnames = headers

    if "headline" not in headers:
        raise ValueError("The CSV needs a column named 'headline'.")

    rows = []
    for row_number, row in enumerate(reader, start=2):
        if None in row:
            raise ValueError(f"CSV row {row_number} has more values than its header.")

        headline = (row.get("headline") or "").strip()
        if not headline:
            raise ValueError(f"CSV row {row_number} has a blank headline.")

        rows.append(
            {
                "headline": headline,
                "data_type": "user_uploaded",
                "reference_sentiment": (row.get("reference_sentiment") or "").strip(),
                "reference_event_type": (
                    row.get("reference_event_type") or ""
                ).strip(),
            }
        )

    if not rows:
        raise ValueError("The CSV needs at least one headline row.")

    return rows
