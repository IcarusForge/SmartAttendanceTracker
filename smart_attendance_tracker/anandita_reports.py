# ======================================================================
# FILE 4 OF 4: anandita_reports.py  (Anandita Pandey)
# Attendance report, semester planner and basic tests.
# Every line of code has a comment above it explaining what it does.
# ======================================================================

# Import the calculation functions we need from Arpit's file.
from arpit_calculations import (percentage, has_shortage, classes_left, build_message,
                                # (continued) more functions from the same file.
                                has_semester, must_attend, can_skip, classes_needed)


# Print a table with every subject's attendance.
def show_report(data):
    # If there are no subjects...
    if not data:
        # ...tell the user...
        print("\nNo attendance data to show. Add a subject first.")
        # ...and stop here.
        return
    # Print the table heading. "<18" = left-align in 18 characters, ">9" = right-align in 9.
    print(f"\n{'Subject':<18}{'Attended':>9}{'Held':>8}{'Semester':>10}{'Left':>7}{'Percent':>10}  Status")
    # Print a line of 79 dashes under the heading.
    print("-" * 79)
    # A dictionary that will store each subject's percentage.
    percentages = {}
    # A list that will store the subjects below 75%.
    low = []
    # Go through every subject and its record.
    for subject, record in data.items():
        # Work out the percentage.
        pct = percentage(record)
        # Store it for later.
        percentages[subject] = pct
        # Assume the status is OK.
        status = "OK"
        # If this subject has a shortage...
        if has_shortage(record):
            # ...change the status...
            status = "SHORTAGE"
            # ...and add the subject to the list of low subjects.
            low.append(subject)
        # Show "-" for the semester total and classes left when they are unknown.
        semester, left = "-", "-"
        # If the semester total is known...
        if has_semester(record):
            # ...show the real numbers as text.
            semester, left = str(record["semester_total"]), str(classes_left(record))
        # Print one table row (".1f" = one digit after the decimal point).
        print(f"{subject:<18}{record['attended']:>9}{record['total']:>8}"
              # The rest of the row: semester total, classes left, percent, status.
              f"{semester:>10}{left:>7}{pct:>9.1f}%  {status}")
    # Start with no best subject yet.
    best = None
    # Start with no weakest subject yet.
    weakest = None
    # Go through every subject and its percentage.
    for subject, pct in percentages.items():
        # If there is no best yet, or this percentage is higher than the best so far...
        if best is None or pct > percentages[best]:
            # ...this subject is the new best.
            best = subject
        # If there is no weakest yet, or this percentage is lower than the weakest so far...
        if weakest is None or pct < percentages[weakest]:
            # ...this subject is the new weakest.
            weakest = subject
    # Print the best subject and its percentage.
    print(f"\nBest subject : {best} ({percentages[best]:.1f}%)")
    # Print the weakest subject and its percentage.
    print(f"Weakest      : {weakest} ({percentages[weakest]:.1f}%)")
    # If at least one subject is below 75%...
    if low:
        # ...print them, joined with commas.
        print("Below 75%    :", ", ".join(low))


# Print one guidance message for every subject.
def semester_planner(data):
    # If there are no subjects...
    if not data:
        # ...tell the user...
        print("\nNo subjects available. Add a subject first.")
        # ...and stop here.
        return
    # Print the heading.
    print("\n===== SEMESTER PLANNER =====")
    # Go through every subject and its record.
    for subject, record in data.items():
        # Print the guidance message for this subject.
        print(build_message(subject, record))


# Check the calculation functions with assert; return a success message.
def run_basic_tests():
    # A record with exactly 75% attendance.
    exactly_75 = {"attended": 3, "total": 4, "semester_total": 8}
    # A record with 50% attendance.
    shortage = {"attended": 2, "total": 4, "semester_total": 8}
    # assert stops the program with an error if the check is False. 3/4 must be 75.0%.
    assert percentage(exactly_75) == 75.0
    # Exactly 75% must NOT count as a shortage.
    assert has_shortage(exactly_75) is False
    # The 50% record must attend 4 of the remaining classes.
    assert must_attend(shortage) == 4
    # The 50% record can skip 0 classes.
    assert can_skip(shortage) == 0
    # With an unknown semester total, 2 of 4 needs 4 classes in a row.
    assert classes_needed({"attended": 2, "total": 4, "semester_total": 0}) == 4
    # A record where recovery is impossible: only 33 classes remain.
    impossible = {"attended": 40, "total": 67, "semester_total": 100}
    # 41 classes in a row would be needed.
    assert classes_needed(impossible) == 41
    # But only 33 classes are left.
    assert classes_left(impossible) == 33
    # So can_skip is negative (-2), which means impossible.
    assert can_skip(impossible) == -2
    # The message must say that only 33 classes remain.
    assert "only 33 classes remain" in build_message("Physics", impossible)
    # The message must show the best possible final percentage, 73.0%.
    assert "73.0%" in build_message("Physics", impossible)
    # A record where recovery is possible: 50 classes remain.
    possible = {"attended": 40, "total": 67, "semester_total": 117}
    # 50 classes are left.
    assert classes_left(possible) == 50
    # Two of them can be skipped.
    assert can_skip(possible) == 2
    # The message must say "attend at least 48" (lower() makes the text lowercase).
    assert "attend at least 48" in build_message("Physics", possible).lower()
    # Every check passed, so return a success message.
    return "All basic calculation tests passed, including impossible-recovery cases."
