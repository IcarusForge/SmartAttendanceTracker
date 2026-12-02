import csv
from datetime import date, datetime
from pathlib import Path
from config import DATA_FILE, LOG_FILE, DEFAULT_DAILY_FILE
from arpit_calculations import has_semester, classes_left

# Check one row of subjects.csv (None if invalid)
def read_subject_row(row):
    try:
        subject = (row.get("subject") or "").strip().title()
        attended = int(row["attended"])
        total = int(row["total"])
        semester_total = int(row.get("semester_total") or 0)
    except (KeyError, TypeError, ValueError):
        return None
    if subject == "" or attended < 0 or total < 0 or semester_total < 0:
        return None
    if attended > total or (semester_total != 0 and semester_total < total):
        return None
    return subject, {"attended": attended, "total": total, "semester_total": semester_total}

# Load all subjects from subjects.csv
def load_data():
    data = {}
    if not Path(DATA_FILE).exists():
        return data
    with open(DATA_FILE, newline="", encoding="utf-8") as file:
        for line_no, row in enumerate(csv.DictReader(file), start=2):
            result = read_subject_row(row)
            if result is None:
                print(f"Warning: invalid subject record on line {line_no}; skipped.")
            else:
                data[result[0]] = result[1]
    return data

# Save all subjects to subjects.csv
def save_data(data):
    with open(DATA_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["subject", "attended", "total", "semester_total"])
        for subject, record in data.items():
            writer.writerow([subject, record["attended"], record["total"], record["semester_total"]])

# Load the (date, subject) pairs already imported
def load_log():
    done = set()
    if not Path(LOG_FILE).exists():
        return done
    with open(LOG_FILE, newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            if row.get("date") and row.get("subject"):
                done.add((row["date"], row["subject"]))
    return done

# Add imported rows to attendance_log.csv
def append_log(rows):
    is_new = not Path(LOG_FILE).exists() or Path(LOG_FILE).stat().st_size == 0
    with open(LOG_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if is_new:
            writer.writerow(["date", "subject", "status"])
        writer.writerows(rows)

# Return the date text if valid and not in the future
def valid_date(value):
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None
    if parsed <= date.today():
        return value
    return None

# Return P or A for a valid status, else None
def valid_status(value):
    value = (value or "").strip().lower()
    if value in ("p", "present"):
        return "P"
    if value in ("a", "absent"):
        return "A"
    return None

# Check the CSV header has date, subject and status
def has_required_columns(fieldnames):
    if not fieldnames:
        return False
    names = []
    for name in fieldnames:
        names.append(name.strip().lower())
    return "date" in names and "subject" in names and "status" in names

# Make column names lowercase without extra spaces
def clean_row(row):
    cleaned = {}
    for key, value in row.items():
        if key:
            cleaned[str(key).strip().lower()] = value
    return cleaned

# Find the file the user typed
def find_csv_path(path):
    path = Path(path).expanduser()
    if not path.is_absolute() and not path.is_file():
        project_path = Path(__file__).resolve().parent / path
        if project_path.is_file():
            path = project_path
    return path

# Import the daily attendance file and return a summary
def import_daily_file(data, path=DEFAULT_DAILY_FILE):
    path = find_csv_path(path)
    result = {"imported": 0, "duplicates": 0, "errors": [], "changed": [], "absent": []}
    if not data:
        result["errors"].append("No subjects exist. Add subjects before importing.")
        return result
    if not path.is_file():
        result["errors"].append(f"File not found: {path}")
        return result

    already = load_log()
    new_rows = []
    changed = set()
    try:
        with open(path, newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            if not has_required_columns(reader.fieldnames):
                result["errors"].append("CSV must contain these columns: date, subject, status.")
                return result
            for line_no, row in enumerate(reader, start=2):
                row = clean_row(row)
                day = valid_date((row.get("date") or "").strip())
                subject = (row.get("subject") or "").strip().title()
                status = valid_status(row.get("status"))
                if day is None:
                    result["errors"].append(f"Line {line_no}: invalid or future date.")
                    continue
                if subject not in data:
                    result["errors"].append(f"Line {line_no}: unknown subject '{subject}'.")
                    continue
                if status is None:
                    result["errors"].append(f"Line {line_no}: status must be P or A.")
                    continue
                if (day, subject) in already:
                    result["duplicates"] += 1
                    continue
                record = data[subject]
                if has_semester(record) and classes_left(record) == 0:
                    result["errors"].append(f"Line {line_no}: {subject} has no classes left in the semester.")
                    continue
                record["total"] += 1
                if status == "P":
                    record["attended"] += 1
                else:
                    result["absent"].append((day, subject))
                already.add((day, subject))
                new_rows.append([day, subject, status])
                changed.add(subject)
    except (OSError, csv.Error) as error:
        result["errors"].append(f"Could not read CSV: {error}")
        return result

    if new_rows:
        save_data(data)
        append_log(new_rows)
    result["imported"] = len(new_rows)
    result["changed"] = sorted(changed)
    return result
