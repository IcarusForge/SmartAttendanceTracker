from config import DEFAULT_DAILY_FILE
from arpit_calculations import build_message, save_messages
from shriyansh_data import load_data, save_data, import_daily_file, valid_status
from anandita_reports import show_report, semester_planner, run_basic_tests

# Ask until the input is not empty
def get_text(prompt):
    while True:
        value = input(prompt).strip()
        if value != "":
            return value
        print("Input cannot be empty. Try again.")

# Ask until a whole number is entered
def get_int(prompt, minimum=0):
    while True:
        try:
            value = int(input(prompt).strip())
        except ValueError:
            print("Invalid input. Enter a whole number.")
            continue
        if value < minimum:
            print(f"Please enter a number greater than or equal to {minimum}.")
            continue
        return value

# Turn the answer into P or A
def read_status(value):
    return valid_status(value)

# Menu option 1: add a subject
def add_subject(data):
    name = get_text("Subject name: ").title()
    if name in data:
        print("Subject already exists.")
        return
    attended = get_int("Classes attended so far: ")
    total = get_int("Total classes held so far: ", minimum=attended)
    while True:
        semester = get_int("Total classes planned in the semester (0 if unknown): ")
        if semester == 0 or semester >= total:
            break
        print("Semester total must be 0 (unknown) or at least the classes already held.")
    data[name] = {"attended": attended, "total": total, "semester_total": semester}
    save_data(data)
    print(f"{name} added successfully.")

# Menu option 2: mark one class
def mark_class(data):
    if not data:
        print("No subjects yet. Add one first.")
        return
    name = get_text("Subject name: ").title()
    if name not in data:
        print("Subject not found.")
        return
    record = data[name]
    if record["semester_total"] and record["total"] >= record["semester_total"]:
        print("All planned classes for this subject have already been counted.")
        return
    status = read_status(input("Did you attend? (P/A): "))
    if status is None:
        print("Invalid status. Type P for present or A for absent.")
        return
    record["total"] += 1
    if status == "P":
        record["attended"] += 1
    save_data(data)
    message = build_message(name, record)
    print(message)
    save_messages([message])

# Menu option 3: import the daily file
def import_attendance(data):
    print("Keep the CSV file in the same folder as main.py, or enter its full path.")
    path = input(f"Daily CSV file name (Enter for {DEFAULT_DAILY_FILE.name}): ").strip()
    if path == "":
        path = DEFAULT_DAILY_FILE
    result = import_daily_file(data, path)
    print(f"\nImported: {result['imported']} | Duplicates skipped: "
          f"{result['duplicates']} | Errors: {len(result['errors'])}")
    for error in result["errors"]:
        print(" -", error)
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

# Print the menu
def show_menu():
    print("\n========== SMART ATTENDANCE TRACKER ==========")
    print("1. Add subject\n2. Mark a class manually\n3. Import daily attendance CSV")
    print("4. Attendance report\n5. Semester planner\n6. Run basic tests\n7. Save and exit")

# Run the program
def main():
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
            break
        else:
            print("Invalid choice. Enter a number from 1 to 7.")
