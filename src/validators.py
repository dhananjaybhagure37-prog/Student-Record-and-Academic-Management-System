"""Input validation and exception-safe CLI prompt utilities."""

import re
from typing import Iterable


DEFAULT_SUBJECTS = (
    "Mathematics",
    "Programming",
    "Data Structures",
    "Database Systems",
    "Operating Systems",
)


def validate_student_id(student_id: str) -> str:
    """Validate and normalize a student ID (e.g., STU1001)."""
    if not isinstance(student_id, str):
        raise TypeError("Student ID must be a string.")
    cleaned = student_id.strip().upper()
    if not re.fullmatch(r"[A-Z]{2,5}\d{3,6}", cleaned):
        raise ValueError(
            "Invalid Student ID format. Expected 2-5 letters followed by 3-6 digits (e.g., STU1016)."
        )
    return cleaned


def validate_name(name: str) -> str:
    """Validate a student full name."""
    if not isinstance(name, str):
        raise TypeError("Name must be a string.")
    cleaned = " ".join(name.strip().split())
    if len(cleaned) < 2:
        raise ValueError("Student name must contain at least 2 characters.")
    if any(ch.isdigit() for ch in cleaned):
        raise ValueError("Student name cannot contain digits.")
    return cleaned


def validate_email(email: str) -> str:
    """Validate an email address string."""
    if not isinstance(email, str):
        raise TypeError("Email must be a string.")
    cleaned = email.strip().lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", cleaned):
        raise ValueError("Invalid email format (expected user@domain.com).")
    return cleaned


def validate_age(age: int) -> int:
    """Validate student age within realistic university bounds (16-80)."""
    if isinstance(age, bool) or not isinstance(age, int):
        raise TypeError("Age must be an integer.")
    if not (16 <= age <= 80):
        raise ValueError("Age must be between 16 and 80.")
    return age


def validate_semester(semester: int) -> int:
    """Validate academic semester (1-8)."""
    if isinstance(semester, bool) or not isinstance(semester, int):
        raise TypeError("Semester must be an integer.")
    if not (1 <= semester <= 8):
        raise ValueError("Semester must be between 1 and 8.")
    return semester


def validate_attendance(attendance: float) -> float:
    """Validate attendance percentage between 0 and 100."""
    if isinstance(attendance, bool) or not isinstance(attendance, (int, float)):
        raise TypeError("Attendance must be a numeric percentage.")
    value = round(float(attendance), 2)
    if not (0.0 <= value <= 100.0):
        raise ValueError("Attendance percentage must be between 0.0 and 100.0.")
    return value


def validate_marks(marks: dict[str, float], subjects: Iterable[str] = DEFAULT_SUBJECTS) -> dict[str, float]:
    """Validate a mapping of subject names to scores in [0, 100]."""
    if not isinstance(marks, dict) or not marks:
        raise ValueError("Marks must be a non-empty dictionary of subject scores.")

    validated: dict[str, float] = {}
    for subject in subjects:
        if subject not in marks:
            raise ValueError(f"Missing marks for required subject: '{subject}'.")
        score = marks[subject]
        if isinstance(score, bool) or not isinstance(score, (int, float)):
            raise TypeError(f"Score for '{subject}' must be numeric.")
        numeric_score = round(float(score), 2)
        if not (0.0 <= numeric_score <= 100.0):
            raise ValueError(f"Score for '{subject}' must be between 0 and 100.")
        validated[subject] = numeric_score
    return validated


def validate_student_record(record: dict) -> dict:
    """Validate and normalize a full student record dictionary."""
    if not isinstance(record, dict):
        raise TypeError("Student record must be a dictionary.")

    required_keys = {"student_id", "name", "age", "department", "semester", "email", "attendance", "marks"}
    missing = required_keys - set(record.keys())
    if missing:
        raise ValueError(f"Missing required student fields: {sorted(missing)}")

    department = " ".join(str(record["department"]).strip().split())
    if len(department) < 2:
        raise ValueError("Department name must contain at least 2 characters.")

    subjects = tuple(record["marks"].keys()) if isinstance(record.get("marks"), dict) and record["marks"] else DEFAULT_SUBJECTS
    # Ensure canonical subjects are always present when using default schema
    target_subjects = DEFAULT_SUBJECTS if set(DEFAULT_SUBJECTS).issubset(set(subjects)) else subjects

    return {
        "student_id": validate_student_id(record["student_id"]),
        "name": validate_name(record["name"]),
        "age": validate_age(int(record["age"])),
        "department": department,
        "semester": validate_semester(int(record["semester"])),
        "email": validate_email(record["email"]),
        "attendance": validate_attendance(float(record["attendance"])),
        "enrolled_date": str(record.get("enrolled_date", "")).strip() or "2026-09-01",
        "marks": validate_marks(record["marks"], target_subjects),
    }


def prompt_string(prompt_text: str, validator=None, allow_blank: bool = False) -> str:
    """Prompt the user repeatedly until valid string input is supplied."""
    while True:
        try:
            raw = input(prompt_text).strip()
            if allow_blank and raw == "":
                return ""
            if validator is not None:
                return validator(raw)
            if not raw:
                raise ValueError("Input cannot be empty.")
            return raw
        except ValueError as exc:
            print(f"  [Invalid Input] {exc}")


def prompt_int(prompt_text: str, min_val: int, max_val: int, allow_blank: bool = False):
    """Prompt the user repeatedly for an integer within [min_val, max_val]."""
    while True:
        raw = input(prompt_text).strip()
        if allow_blank and raw == "":
            return None
        try:
            value = int(raw)
            if not (min_val <= value <= max_val):
                raise ValueError(f"Please enter an integer between {min_val} and {max_val}.")
            return value
        except ValueError as exc:
            print(f"  [Invalid Input] {exc}")


def prompt_float(prompt_text: str, min_val: float, max_val: float, allow_blank: bool = False):
    """Prompt the user repeatedly for a floating-point number within [min_val, max_val]."""
    while True:
        raw = input(prompt_text).strip()
        if allow_blank and raw == "":
            return None
        try:
            value = float(raw)
            if not (min_val <= value <= max_val):
                raise ValueError(f"Please enter a number between {min_val} and {max_val}.")
            return round(value, 2)
        except ValueError as exc:
            print(f"  [Invalid Input] {exc}")
