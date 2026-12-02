import math
from datetime import date
from config import REQUIRED_PERCENT, CAREFUL_LIMIT, MESSAGE_FILE

# Attendance percentage of one subject
def percentage(record):
    if record["total"] == 0:
        return 0.0
    return record["attended"] / record["total"] * 100

# True if attendance is below the required percentage
def has_shortage(record):
    return record["total"] > 0 and percentage(record) < REQUIRED_PERCENT

# Classes in a row needed to reach the required percentage
def classes_needed(record):
    if percentage(record) >= REQUIRED_PERCENT:
        return 0
    top = REQUIRED_PERCENT * record["total"] - 100 * record["attended"]
    return max(0, math.ceil(top / (100 - REQUIRED_PERCENT)))

# True if the semester total is known
def has_semester(record):
    return record["semester_total"] > 0

# Classes still left in the semester
def classes_left(record):
    if not has_semester(record):
        return 0
    return max(0, record["semester_total"] - record["total"])

# Minimum remaining classes the student must attend
def must_attend(record):
    if not has_semester(record):
        return 0
    needed = math.ceil(REQUIRED_PERCENT * record["semester_total"] / 100)
    return max(0, needed - record["attended"])

# Remaining classes that can be skipped (negative = cannot recover)
def can_skip(record):
    return classes_left(record) - must_attend(record)

# Best final percentage if every remaining class is attended
def best_possible_percent(record):
    if not has_semester(record):
        return percentage(record)
    best = (record["attended"] + classes_left(record)) / record["semester_total"] * 100
    return min(100.0, best)

# Classes that can still be missed without going below the limit
def classes_can_miss(record):
    if has_semester(record):
        return max(0, can_skip(record))
    if has_shortage(record):
        return 0
    most_total_allowed = record["attended"] / (REQUIRED_PERCENT / 100)
    return max(0, math.floor(most_total_allowed - record["total"]))

# Message when the semester total is known
def message_with_semester(subject, record, pct):
    left = classes_left(record)
    if left == 0:
        result = "SHORT"
        if pct >= REQUIRED_PERCENT:
            result = "PASSED"
        return f"FINAL: {subject} semester is over. Final attendance {pct:.1f}% ({result})."
    if can_skip(record) < 0:
        return (f"CRITICAL: {subject} is at {pct:.1f}%. You need to attend {classes_needed(record)} "
                f"consecutive classes to recover to {REQUIRED_PERCENT}%, but only {left} classes remain "
                f"in the semester. Even if you attend every remaining class, your final attendance "
                f"will be only {best_possible_percent(record):.1f}%. "
                f"Contact your faculty about the attendance shortage.")
    if has_shortage(record):
        return (f"ALERT: {subject} is at {pct:.1f}% (below {REQUIRED_PERCENT}%). Attend at least "
                f"{must_attend(record)} of the remaining {left} classes ({can_skip(record)} can be skipped).")
    if can_skip(record) <= CAREFUL_LIMIT:
        return (f"CAREFUL: {subject} is at {pct:.1f}%. Attend at least {must_attend(record)} of the "
                f"remaining {left} classes. You can skip only {can_skip(record)}.")
    return (f"GOOD: {subject} is at {pct:.1f}%. {left} classes left; you can skip up to "
            f"{can_skip(record)} and still finish at {REQUIRED_PERCENT}%.")

# Message when the semester total is not known
def message_without_semester(subject, record, pct):
    if has_shortage(record):
        return (f"ALERT: {subject} is at {pct:.1f}% (below {REQUIRED_PERCENT}%). You must attend the next "
                f"{classes_needed(record)} classes in a row to recover. The semester total is not set, so "
                f"the program cannot check whether that many classes are still available. Set the planned "
                f"semester total to enable the feasibility check.")
    miss = classes_can_miss(record)
    if miss <= CAREFUL_LIMIT:
        return f"CAREFUL: {subject} is at {pct:.1f}%. You can miss only {miss} more class(es)."
    return f"GOOD: {subject} is at {pct:.1f}%. You can miss {miss} more class(es)."

# Choose the message for a subject
def build_message(subject, record):
    pct = percentage(record)
    if has_semester(record):
        return message_with_semester(subject, record, pct)
    return message_without_semester(subject, record, pct)

# Add messages to daily_messages.txt
def save_messages(messages):
    with open(MESSAGE_FILE, "a", encoding="utf-8") as file:
        file.write(f"--- Messages saved on {date.today()} ---\n")
        for message in messages:
            file.write(message + "\n")
        file.write("\n")
