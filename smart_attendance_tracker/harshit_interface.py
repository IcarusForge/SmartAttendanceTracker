"""HARSHIT'S MODULE: input validation, subject actions and menu.

Owner: Harshit Singh (S26CSEU2113)
"""

from config import DEFAULT_DAILY_FILE
from arpit_calculations import build_message, save_messages
from shriyansh_data import load_data, save_data, import_daily_file
from anandita_reports import show_report, semester_planner, run_basic_tests


# ---------------------------------------------------------------
# Helpers for reading what the user types
# ---------------------------------------------------------------

def get_text(prompt):
    """Keep asking until the user types something that is not empty."""
    while True:
        value = input(prompt).strip()
        if value != "":
            return value
        print("Input cannot be empty. Try again.")


def get_int(prompt, minimum=0):
    """Keep asking until the user types a whole number >= minimum."""
    while True:
        text = input(prompt).strip()

        # Try to turn the text into a whole number.
        try:
            value = int(text)
        except ValueError:
            print("Invalid input. Enter a whole number.")
            continue  # go back to the start of the loop

        if value < minimum:
            print(f"Please enter a number greater than or equal to {minimum}.")
            continue
        return value


def read_status(value):
    """Return "P" or "A" for a valid answer, otherwise None."""
    value = value.strip().lower()
    if value in ("p", "present"):
        return "P"
    if value in ("a", "absent"):
        return "A"
    return None


# ---------------------------------------------------------------
# Menu actions
# ---------------------------------------------------------------

def add_subject(data):
    """Option 1: ask for a subject's numbers and add it."""
    name = get_text("Subject name: ").title()
    if name in data:
        print("Subject already exists.")
        return

    attended = get_int("Classes attended so far: ")
    total = get_int("Total classes held so far: ", minimum=attended)

    # Keep asking until the semester total is valid.
    while True:
        semester = get_int(
            "Total classes planned in the semester (0 if unknown): ")
        if semester == 0 or semester >= total:
            break
        print("Semester total must be 0 (unknown) or at least the classes already held.")

    data[name] = {
        "attended": attended,
        "total": total,
        "semester_total": semester,
    }
    save_data(data)
    print(f"{name} added successfully.")


def mark_class(data):
    """Option 2: mark one class as present or absent."""
    if not data:
        print("No subjects yet. Add one first.")
        return

    name = get_text("Subject name: ").title()
    if name not in data:
        print("Subject not found.")
        return

    record = data[name]

    # Do not allow more classes than the semester plan.
    if record["semester_total"] and record["total"] >= record["semester_total"]:
        print("All planned classes for this subject have already been counted.")
        return

    status = read_status(input("Did you attend? (P/A): "))
    if status is None:
        print("Invalid status. Type P for present or A for absent.")
        return

    # Update the numbers.
    record["total"] += 1
    if status == "P":
        record["attended"] += 1
    save_data(data)

    # Show and save the guidance message.
    message = build_message(name, record)
    print(message)
    save_messages([message])


def import_attendance(data):
    """Option 3: import attendance from a daily CSV file."""
    print("Keep the CSV file in the same folder as main.py, or enter its full path.")
    raw_path = input(f"Daily CSV file name (Enter for {DEFAULT_DAILY_FILE.name}): ").strip()

    # If the user just pressed Enter, use the default file.
    if raw_path:
        path = raw_path
    else:
        path = DEFAULT_DAILY_FILE

    result = import_daily_file(data, path)

    # Show the summary.
    print(f"\nImported: {result['imported']} | Duplicates skipped: "
          f"{result['duplicates']} | Errors: {len(result['errors'])}")
    for error in result["errors"]:
        print(" -", error)

    # Collect the messages to show the student.
    messages = []
    for day, subject in result["absent"]:
        messages.append(f"You were absent in {subject} on {day}.")
    for subject in result["changed"]:
        messages.append(build_message(subject, data[subject]))

    if messages:
        print("\n===== MESSAGES FOR YOU =====")
        for message in messages:
            print(message)
        save_messages(messages)
        print("Messages saved in daily_messages.txt.")
    elif result["imported"] == 0:
        print("No new attendance records were imported.")


# ---------------------------------------------------------------
# The main menu
# ---------------------------------------------------------------

def show_menu():
    """Print the menu options."""
    print("\n========== SMART ATTENDANCE TRACKER ==========")
    print("1. Add subject")
    print("2. Mark a class manually")
    print("3. Import daily attendance CSV")
    print("4. Attendance report")
    print("5. Semester planner")
    print("6. Run basic tests")
    print("7. Save and exit")


def main():
    """Load the saved data, then keep showing the menu until the user exits."""
    data = load_data()

    while True:
        show_menu()
        choice = input("Choose (1-7): ").strip()

        if choice == "1":
            add_subject(data)
        elif choice == "2":
            mark_class(data)
        elif choice == "3":
            import_attendance(data)
        elif choice == "4":
            show_report(data)
        elif choice == "5":
            semester_planner(data)
        elif choice == "6":
            try:
                print(run_basic_tests())
            except AssertionError:
                print("A basic test failed. Please check the calculation module.")
        elif choice == "7":
            save_data(data)
            print("Data saved. Goodbye!")
            break  # leave the while loop, which ends the program
        else:
            print("Invalid choice. Enter a number from 1 to 7.")
