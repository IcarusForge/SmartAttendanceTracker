"""ANANDITA'S MODULE: attendance reports and semester planner.

Owner: Anandita Pandey (S26CSEU1991)
"""

from arpit_calculations import (
    percentage, has_shortage, classes_left, build_message, has_semester,
    must_attend, can_skip, classes_needed,
)


def show_report(data):
    """Print a table with every subject's attendance."""
    if not data:
        print("\nNo attendance data to show. Add a subject first.")
        return

    # Print the table heading.
    # In "{'Subject':<18}", "<18" means: left-align inside 18 characters.
    # In "{'Attended':>9}", ">9" means: right-align inside 9 characters.
    print(f"\n{'Subject':<18}{'Attended':>9}{'Held':>8}{'Semester':>10}"
          f"{'Left':>7}{'Percent':>10}  Status")
    print("-" * 79)

    percentages = {}   # subject -> percentage
    low = []           # subjects below 75%

    # Print one row for each subject.
    for subject, record in data.items():
        pct = percentage(record)
        percentages[subject] = pct

        if has_shortage(record):
            status = "SHORTAGE"
            low.append(subject)
        else:
            status = "OK"

        # Show "-" when the semester total is unknown.
        if has_semester(record):
            semester = str(record["semester_total"])
            left = str(classes_left(record))
        else:
            semester = "-"
            left = "-"

        # ".1f" means: show one digit after the decimal point.
        print(f"{subject:<18}{record['attended']:>9}{record['total']:>8}"
              f"{semester:>10}{left:>7}{pct:>9.1f}%  {status}")

    # Find the best and the weakest subject.
    best = None
    weakest = None
    for subject, pct in percentages.items():
        if best is None or pct > percentages[best]:
            best = subject
        if weakest is None or pct < percentages[weakest]:
            weakest = subject

    print(f"\nBest subject : {best} ({percentages[best]:.1f}%)")
    print(f"Weakest      : {weakest} ({percentages[weakest]:.1f}%)")
    if low:
        print("Below 75%    :", ", ".join(low))


def semester_planner(data):
    """Print one guidance message for every subject."""
    if not data:
        print("\nNo subjects available. Add a subject first.")
        return

    print("\n===== SEMESTER PLANNER =====")
    for subject, record in data.items():
        print(build_message(subject, record))


def run_basic_tests():
    """Run small checks on the calculation functions.

    "assert" stops the program with an AssertionError if a check is False.
    If every assert passes, we return a success message.
    """
    # Test 1: exactly 75% is safe, and a 50% record has a shortage.
    exactly_75 = {"attended": 3, "total": 4, "semester_total": 8}
    shortage = {"attended": 2, "total": 4, "semester_total": 8}
    assert percentage(exactly_75) == 75.0
    assert has_shortage(exactly_75) is False
    assert must_attend(shortage) == 4
    assert can_skip(shortage) == 0
    assert classes_needed({"attended": 2, "total": 4, "semester_total": 0}) == 4

    # Test 2: 40 attended out of 67 needs 41 classes in a row to recover.
    # Only 33 classes remain, so recovery is impossible.
    impossible = {"attended": 40, "total": 67, "semester_total": 100}
    assert classes_needed(impossible) == 41
    assert classes_left(impossible) == 33
    assert can_skip(impossible) == -2
    assert "only 33 classes remain" in build_message("Physics", impossible)
    assert "73.0%" in build_message("Physics", impossible)

    # Test 3: with 50 classes remaining, recovery is possible.
    possible = {"attended": 40, "total": 67, "semester_total": 117}
    assert classes_left(possible) == 50
    assert can_skip(possible) == 2
    assert "attend at least 48" in build_message("Physics", possible).lower()

    return "All basic calculation tests passed, including impossible-recovery cases."
