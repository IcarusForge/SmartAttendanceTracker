from pathlib import Path

# The folder where this file lives (the project folder).
# Path(...) is Python's tool for working with file locations.
PROJECT_DIR = Path(__file__).resolve().parent

# Files the program creates and reads. All of them live in the project folder.
# The "/" below is not division: it joins a folder and a file name together.
DATA_FILE = PROJECT_DIR / "subjects.csv"                   # saved subjects
LOG_FILE = PROJECT_DIR / "attendance_log.csv"              # imported days
MESSAGE_FILE = PROJECT_DIR / "daily_messages.txt"          # saved messages
DEFAULT_DAILY_FILE = PROJECT_DIR / "daily_attendance.csv"  # default CSV to import

# The minimum attendance percentage a student must have.
REQUIRED_PERCENT = 75

# If you can skip this many classes (or fewer), the program says "CAREFUL".
CAREFUL_LIMIT = 2
