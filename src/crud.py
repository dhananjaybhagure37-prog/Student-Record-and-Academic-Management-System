"""CRUD (Create, Read, Update, Delete) operations for student records."""

from typing import Any

from src.calculations import enrich_student_metrics
from src.validators import (
    validate_age,
    validate_attendance,
    validate_email,
    validate_marks,
    validate_name,
    validate_semester,
    validate_student_id,
    validate_student_record,
)


def find_student_index(students: list[dict[str, Any]], student_id: str) -> int:
    """Locate the list index of a student by ID (case-insensitive) or raise KeyError."""
    normalized_id = validate_student_id(student_id)
    for index, record in enumerate(students):
        if record.get("student_id", "").upper() == normalized_id:
            return index
    raise KeyError(f"Student with ID '{normalized_id}' was not found.")


def create_student(students: list[dict[str, Any]], student_data: dict[str, Any]) -> dict[str, Any]:
    """Validate and append a new student record to the dataset."""
    validated = validate_student_record(student_data)
    new_id = validated["student_id"]

    if any(existing.get("student_id", "").upper() == new_id for existing in students):
        raise ValueError(f"A student with ID '{new_id}' already exists.")

    students.append(validated)
    return validated


def get_student_by_id(students: list[dict[str, Any]], student_id: str) -> dict[str, Any]:
    """Retrieve a single student record by ID."""
    index = find_student_index(students, student_id)
    return students[index]


def get_all_students(
    students: list[dict[str, Any]],
    sort_by: str = "student_id",
    reverse: bool = False,
) -> list[dict[str, Any]]:
    """Return all student records enriched with calculated metrics and sorted."""
    enriched = [enrich_student_metrics(student) for student in students]
    valid_sort_keys = {"student_id", "name", "department", "semester", "average", "gpa", "attendance"}
    key_name = sort_by if sort_by in valid_sort_keys else "student_id"
    return sorted(enriched, key=lambda item: item[key_name], reverse=reverse)


def search_students(students: list[dict[str, Any]], query: str) -> list[dict[str, Any]]:
    """Search students by ID, name, or department (case-insensitive substring match)."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Search query cannot be empty.")

    needle = query.strip().lower()
    matches = list(
        filter(
            lambda s: needle in s.get("student_id", "").lower()
            or needle in s.get("name", "").lower()
            or needle in s.get("department", "").lower()
            or needle in s.get("email", "").lower(),
            students,
        )
    )
    return [enrich_student_metrics(match) for match in matches]


def update_student(
    students: list[dict[str, Any]],
    student_id: str,
    updates: dict[str, Any],
) -> dict[str, Any]:
    """Update specific fields or subject marks for an existing student."""
    if not isinstance(updates, dict) or not updates:
        raise ValueError("Updates dictionary cannot be empty.")

    index = find_student_index(students, student_id)
    updated_record = dict(students[index])
    updated_marks = dict(updated_record["marks"])

    if "name" in updates:
        updated_record["name"] = validate_name(updates["name"])
    if "age" in updates:
        updated_record["age"] = validate_age(int(updates["age"]))
    if "department" in updates:
        dept = " ".join(str(updates["department"]).strip().split())
        if len(dept) < 2:
            raise ValueError("Department name must contain at least 2 characters.")
        updated_record["department"] = dept
    if "semester" in updates:
        updated_record["semester"] = validate_semester(int(updates["semester"]))
    if "email" in updates:
        updated_record["email"] = validate_email(updates["email"])
    if "attendance" in updates:
        updated_record["attendance"] = validate_attendance(float(updates["attendance"]))
    if "marks" in updates:
        if not isinstance(updates["marks"], dict) or not updates["marks"]:
            raise ValueError("Updated marks must be a non-empty dictionary.")
        for subject, score in updates["marks"].items():
            if subject not in updated_marks:
                raise KeyError(f"Unknown subject '{subject}' for student '{updated_record['student_id']}'.")
            updated_marks[subject] = score
        updated_record["marks"] = validate_marks(updated_marks, updated_marks.keys())

    students[index] = updated_record
    return updated_record


def delete_student(students: list[dict[str, Any]], student_id: str) -> dict[str, Any]:
    """Delete a student record by ID and return the removed record."""
    index = find_student_index(students, student_id)
    return students.pop(index)
