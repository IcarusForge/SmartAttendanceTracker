from pathlib import Path

# Folder and file names used by the program
PROJECT_DIR = Path(__file__).resolve().parent
DATA_FILE = PROJECT_DIR / "subjects.csv"
LOG_FILE = PROJECT_DIR / "attendance_log.csv"
MESSAGE_FILE = PROJECT_DIR / "daily_messages.txt"
DEFAULT_DAILY_FILE = PROJECT_DIR / "daily_attendance.csv"
# Attendance rule
REQUIRED_PERCENT = 75
# Show CAREFUL when this many classes (or fewer) can be skipped
CAREFUL_LIMIT = 2
