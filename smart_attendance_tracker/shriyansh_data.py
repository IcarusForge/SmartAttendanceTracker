"""SHRIYANSH'S MODULE: CSV storage and daily attendance import.

Owner: Shriyansh Gairola (S26CSEU2095)

This module reads and writes the CSV files, and imports attendance
from a daily CSV file without counting the same day twice.
"""

import csv
from datetime import date, datetime
from pathlib import Path

from config import DATA_FILE, LOG_FILE, DEFAULT_DAILY_FILE
from arpit_calculations import has_semester, classes_left


# ---------------------------------------------------------------
# Saving and loading subjects (subjects.csv)
# ---------------------------------------------------------------

def read_subject_row(row):
    """Check one row from subjects.csv.

    Returns (subject_name, record) if the row is valid, otherwise None.
    """
    try:
        subject = (row.get("subject") or "").strip().title()
        attended = int(row["attended"])
        total = int(row["total"])
        semester_total = int(row.get("semester_total") or 0)
    except (KeyError, TypeError, ValueError):
        return None  # a column is missing or a number is not a number

    # Reject rows that make no sense.
    if subject == "":
        return None
    if attended < 0 or total < 0 or semester_total < 0:
        return None
    if attended > total:
        return None
    if semester_total != 0 and semester_total < total:
        return None

    record = {
        "attended": attended,
        "total": total,
        "semester_total": semester_total,
    }
    return subject, record


def load_data():
    """Load all subjects from subjects.csv into a dictionary.

    If the file does not exist yet, return an empty dictionary (new project).
    """
    data = {}
    if not Path(DATA_FILE).exists():
        return data

    with open(DATA_FILE, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)  # each row becomes a dictionary
        # Line 1 is the header, so the first data row is line 2.
        for line_no, row in enumerate(reader, start=2):
            result = read_subject_row(row)
            if result is None:
                print(f"Warning: invalid subject record on line {line_no}; skipped.")
            else:
                subject, record = result
                data[subject] = record
    return data


def save_data(data):
    """Write all subjects to subjects.csv (replaces the old file)."""
    with open(DATA_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["subject", "attended", "total", "semester_total"])
        for subject, record in data.items():
            writer.writerow([subject, record["attended"], record["total"],
                             record["semester_total"]])


# ---------------------------------------------------------------
# The log of imported days (attendance_log.csv)
# ---------------------------------------------------------------

def load_log():
    """Return a set of (date, subject) pairs that were already imported.

    A set cannot hold duplicates, which makes checking "have I seen this
    before?" very easy.
    """
    done = set()
    if not Path(LOG_FILE).exists():
        return done

    with open(LOG_FILE, newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            if row.get("date") and row.get("subject"):
                done.add((row["date"], row["subject"]))
    return done


def append_log(rows):
    """Add newly imported rows to the end of attendance_log.csv."""
    file_exists = Path(LOG_FILE).exists()
    with open(LOG_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        # Write the header only if the file is new or empty.
        if not file_exists or Path(LOG_FILE).stat().st_size == 0:
            writer.writerow(["date", "subject", "status"])
        writer.writerows(rows)


# ---------------------------------------------------------------
# Checking values from the daily CSV file
# ---------------------------------------------------------------

def valid_date(value):
    """Return the date text if it is YYYY-MM-DD and not in the future,
    otherwise return None."""
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None
    if parsed <= date.today():
        return value
    return None  # future dates are not accepted


def valid_status(value):
    """Return "P" or "A" for a valid status, otherwise None."""
    value = (value or "").strip().lower()
    if value in ("p", "present"):
        return "P"
    if value in ("a", "absent"):
        return "A"
    return None


def has_required_columns(fieldnames):
    """Return True if the header has date, subject and status columns."""
    if not fieldnames:
        return False
    names = []
    for name in fieldnames:
        names.append(name.strip().lower())
    for needed in ("date", "subject", "status"):
        if needed not in names:
            return False
    return True


def clean_row(row):
    """Make the column names lowercase and free of extra spaces."""
    cleaned = {}
    for key, value in row.items():
        if key:
            cleaned[str(key).strip().lower()] = value
    return cleaned


def find_csv_path(path):
    """Turn what the user typed into a real file location."""
    path = Path(path).expanduser()  # expanduser turns "~" into the home folder
    # If only a file name was typed, also look inside the project folder.
    if not path.is_absolute() and not path.is_file():
        project_path = Path(__file__).resolve().parent / path
        if project_path.is_file():
            path = project_path
    return path


# ---------------------------------------------------------------
# Importing the daily attendance file
# ---------------------------------------------------------------

def import_daily_file(data, path=DEFAULT_DAILY_FILE):
    """Import valid rows from a daily CSV file and return a summary.

    Bad rows are reported in the summary; they never crash the program.
    """
    path = find_csv_path(path)

    # The summary that we fill in and return at the end.
    result = {
        "imported": 0,     # rows counted
        "duplicates": 0,   # rows skipped because they were imported before
        "errors": [],      # problems found
        "changed": [],     # subjects whose numbers changed
        "absent": [],      # (date, subject) pairs where you were absent
        "messages": [],
    }

    # Stop early if something basic is wrong.
    if not data:
        result["errors"].append("No subjects exist. Add subjects before importing.")
        return result
    if not path.is_file():
        result["errors"].append(f"File not found: {path}")
        return result

    already = load_log()   # (date, subject) pairs imported earlier
    new_rows = []          # rows imported during this run
    changed = set()        # subjects that were updated

    try:
        with open(path, newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)

            if not has_required_columns(reader.fieldnames):
                result["errors"].append(
                    "CSV must contain these columns: date, subject, status.")
                return result

            # Line 1 is the header, so the first data row is line 2.
            for line_no, row in enumerate(reader, start=2):
                normalized = clean_row(row)
                day = valid_date((normalized.get("date") or "").strip())
                subject = (normalized.get("subject") or "").strip().title()
                status = valid_status(normalized.get("status"))

                # Check the row. "continue" skips to the next row.
                if day is None:
                    result["errors"].append(f"Line {line_no}: invalid or future date.")
                    continue
                if subject not in data:
                    result["errors"].append(
                        f"Line {line_no}: unknown subject '{subject}'.")
                    continue
                if status is None:
                    result["errors"].append(f"Line {line_no}: status must be P or A.")
                    continue

                # Skip rows that were already imported.
                key = (day, subject)
                if key in already:
                    result["duplicates"] += 1
                    continue

                # Skip subjects whose semester is already finished.
                record = data[subject]
                if has_semester(record) and classes_left(record) == 0:
                    result["errors"].append(
                        f"Line {line_no}: {subject} has no classes left in the semester.")
                    continue

                # The row is fine, so update the numbers.
                record["total"] += 1
                if status == "P":
                    record["attended"] += 1
                else:
                    result["absent"].append((day, subject))
                already.add(key)
                new_rows.append([day, subject, status])
                changed.add(subject)

    except (OSError, csv.Error) as error:
        result["errors"].append(f"Could not read CSV: {error}")
        return result

    # Save both files once, after all rows have been processed.
    if new_rows:
        save_data(data)
        append_log(new_rows)

    result["imported"] = len(new_rows)
    result["changed"] = sorted(changed)
    return result
