"""ARPIT'S MODULE: attendance calculations and student messages.

Owner: Arpit Chaturvedi (S26CSEU2092)

A "record" in this project is a dictionary that stores one subject's numbers:
    {"attended": 30, "total": 40, "semester_total": 60}
    attended       = classes you were present in
    total          = classes held so far
    semester_total = classes planned for the whole semester (0 = unknown)
"""

import math
from datetime import date

from config import REQUIRED_PERCENT, CAREFUL_LIMIT, MESSAGE_FILE


# ---------------------------------------------------------------
# Basic calculations
# ---------------------------------------------------------------

def percentage(record):
    """Return the attendance percentage (0 if no classes have been held)."""
    total = record["total"]
    if total == 0:
        return 0.0  # avoid dividing by zero
    return record["attended"] / total * 100


def has_shortage(record):
    """Return True if classes have been held and the percentage is below 75."""
    if record["total"] == 0:
        return False
    return percentage(record) < REQUIRED_PERCENT


def classes_needed(record):
    """Return how many classes IN A ROW you must attend to reach 75%.

    We want (attended + x) / (total + x) >= 75 / 100.
    Solving this for x gives:  x >= (75 * total - 100 * attended) / 25
    """
    if percentage(record) >= REQUIRED_PERCENT:
        return 0  # already safe, nothing needed

    top_part = REQUIRED_PERCENT * record["total"] - 100 * record["attended"]
    bottom_part = 100 - REQUIRED_PERCENT
    classes = math.ceil(top_part / bottom_part)  # round UP to a whole class
    return max(0, classes)  # never return a negative number


# ---------------------------------------------------------------
# Semester planning
# ---------------------------------------------------------------

def has_semester(record):
    """Return True if the user told us the semester total (not 0)."""
    return record["semester_total"] > 0


def classes_left(record):
    """Return how many classes remain in the semester."""
    if not has_semester(record):
        return 0
    remaining = record["semester_total"] - record["total"]
    return max(0, remaining)


def must_attend(record):
    """Return the minimum number of remaining classes you must attend
    to finish the semester at 75% or higher."""
    if not has_semester(record):
        return 0
    # Total classes you need to have attended by the end of the semester.
    required_attendance = math.ceil(REQUIRED_PERCENT * record["semester_total"] / 100)
    still_needed = required_attendance - record["attended"]
    return max(0, still_needed)


def can_skip(record):
    """Return how many remaining classes you can miss.

    A NEGATIVE number means recovery is impossible: you would need to
    attend more classes than are left.
    """
    return classes_left(record) - must_attend(record)


def best_possible_percent(record):
    """Return the highest final percentage possible (attend every class left)."""
    if not has_semester(record):
        return percentage(record)
    best_attended = record["attended"] + classes_left(record)
    best_percent = best_attended / record["semester_total"] * 100
    return min(100.0, best_percent)  # never above 100


def classes_can_miss(record):
    """Return how many more classes you can miss and stay at 75% or higher."""
    # Case 1: the semester total is known, so reuse can_skip.
    if has_semester(record):
        return max(0, can_skip(record))

    # Case 2: semester total unknown and you are already below 75%.
    if has_shortage(record):
        return 0

    # Case 3: semester total unknown and you are safe.
    # You can keep missing classes until attended / total drops to 75%.
    most_total_allowed = record["attended"] / (REQUIRED_PERCENT / 100)
    can_miss = math.floor(most_total_allowed - record["total"])
    return max(0, can_miss)


# ---------------------------------------------------------------
# Messages shown to the student
# ---------------------------------------------------------------

def message_with_semester(subject, record, pct):
    """Build the message when the semester total IS known."""
    left = classes_left(record)

    # The semester is over: show the final result.
    if left == 0:
        if pct >= REQUIRED_PERCENT:
            result = "PASSED"
        else:
            result = "SHORT"
        return (f"FINAL: {subject} semester is over. Final attendance "
                f"{pct:.1f}% ({result}).")

    # Recovery is impossible: not enough classes left.
    if can_skip(record) < 0:
        needed_in_a_row = classes_needed(record)
        possible = best_possible_percent(record)
        return (f"CRITICAL: {subject} is at {pct:.1f}%. You need to attend "
                f"{needed_in_a_row} consecutive classes to recover to "
                f"{REQUIRED_PERCENT}%, but only {left} classes remain in "
                f"the semester. Even if you attend every remaining class, "
                f"your final attendance will be only {possible:.1f}%. "
                f"Contact your faculty about the attendance shortage.")

    # Below 75% but recovery is still possible.
    if has_shortage(record):
        return (f"ALERT: {subject} is at {pct:.1f}% (below {REQUIRED_PERCENT}%). "
                f"Attend at least {must_attend(record)} of the remaining "
                f"{left} classes ({can_skip(record)} can be skipped).")

    # Safe, but only a few classes can be skipped.
    if can_skip(record) <= CAREFUL_LIMIT:
        return (f"CAREFUL: {subject} is at {pct:.1f}%. Attend at least "
                f"{must_attend(record)} of the remaining {left} classes. "
                f"You can skip only {can_skip(record)}.")

    # Safe, with plenty of room.
    return (f"GOOD: {subject} is at {pct:.1f}%. {left} classes left; "
            f"you can skip up to {can_skip(record)} and still finish at "
            f"{REQUIRED_PERCENT}%.")


def message_without_semester(subject, record, pct):
    """Build the message when the semester total is NOT known."""
    # Below 75%.
    if has_shortage(record):
        needed = classes_needed(record)
        return (f"ALERT: {subject} is at {pct:.1f}% (below {REQUIRED_PERCENT}%). "
                f"You must attend the next {needed} classes in a row to recover. "
                f"The semester total is not set, so the program cannot check "
                f"whether that many classes are still available. Set the planned "
                f"semester total to enable the feasibility check.")

    # Safe: check how many classes can still be missed.
    miss = classes_can_miss(record)
    if miss <= CAREFUL_LIMIT:
        return f"CAREFUL: {subject} is at {pct:.1f}%. You can miss only {miss} more class(es)."
    return f"GOOD: {subject} is at {pct:.1f}%. You can miss {miss} more class(es)."


def build_message(subject, record):
    """Create a CRITICAL, ALERT, CAREFUL, GOOD or FINAL message for a subject."""
    pct = percentage(record)
    if has_semester(record):
        return message_with_semester(subject, record, pct)
    return message_without_semester(subject, record, pct)


def save_messages(messages):
    """Add a dated batch of messages to the end of daily_messages.txt."""
    # "a" means append: new text goes at the end and old text is kept.
    with open(MESSAGE_FILE, "a", encoding="utf-8") as file:
        file.write(f"--- Messages saved on {date.today()} ---\n")
        for message in messages:
            file.write(message + "\n")
        file.write("\n")  # blank line between batches
