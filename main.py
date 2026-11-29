"""Entry point for Assignment 6615: Student Record & Academic Management System."""

import argparse
from datetime import date
from pathlib import Path

from src.crud import (
    create_student,
    delete_student,
    get_all_students,
    get_student_by_id,
    search_students,
    update_student,
)
from src.reports import (
    export_all_reports,
    format_student_table,
    generate_class_summary_report,
    generate_student_transcript,
    generate_subject_report,
)
from src.storage import load_students, save_students
from src.validators import (
    DEFAULT_SUBJECTS,
    prompt_float,
    prompt_int,
    prompt_string,
    validate_email,
    validate_name,
    validate_student_id,
)

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "students.json"
REPORTS_DIR = BASE_DIR / "reports"


def print_banner() -> None:
    """Display the main application header."""
    print("\n" + "=" * 72)
    print("   STUDENT RECORD & ACADEMIC MANAGEMENT SYSTEM  [Assignment 6615]")
    print("   Modular Programming | JSON Persistence | CRUD | Built-in Analytics")
    print("=" * 72)


def print_menu() -> None:
    """Display interactive CLI menu options."""
    print("\nMain Menu:")
    print("  1. Add New Student Record (Create)")
    print("  2. View All Student Records (Read)")
    print("  3. Search Student Records (Search)")
    print("  4. Update Student Record / Marks (Update)")
    print("  5. Delete Student Record (Delete)")
    print("  6. Generate Individual Student Transcript")
    print("  7. Generate Class Performance & Subject Report")
    print("  8. Export Reports to Files (TXT & JSON)")
    print("  9. Exit")


def handle_add_student(students: list[dict], data_file: Path) -> None:
    """Prompt user for new student fields, validate, create, and persist."""
    print("\n--- Add New Student Record ---")
    student_id = prompt_string("Student ID (e.g., STU1016): ", validator=validate_student_id)
    name = prompt_string("Full Name: ", validator=validate_name)
    age = prompt_int("Age (16-80): ", 16, 80)
    department = prompt_string("Department (e.g., Computer Science): ")
    semester = prompt_int("Semester (1-8): ", 1, 8)
    email = prompt_string("Email Address: ", validator=validate_email)
    attendance = prompt_float("Attendance Percentage (0-100): ", 0.0, 100.0)

    print("Enter subject marks (0-100):")
    marks = {}
    for subject in DEFAULT_SUBJECTS:
        marks[subject] = prompt_float(f"  {subject}: ", 0.0, 100.0)

    record = {
        "student_id": student_id,
        "name": name,
        "age": age,
        "department": department,
        "semester": semester,
        "email": email,
        "attendance": attendance,
        "enrolled_date": date.today().isoformat(),
        "marks": marks,
    }
    created = create_student(students, record)
    save_students(data_file, students)
    print(f"\n[Success] Student '{created['name']}' ({created['student_id']}) added and saved.")


def handle_view_students(students: list[dict]) -> None:
    """Display all students sorted by chosen criterion."""
    print("\nSort by: [1] ID  [2] Name  [3] Average Marks (High-Low)  [4] Attendance")
    choice = input("Choose sort option (default 1): ").strip() or "1"
    sort_map = {
        "1": ("student_id", False),
        "2": ("name", False),
        "3": ("average", True),
        "4": ("attendance", True),
    }
    sort_key, reverse = sort_map.get(choice, ("student_id", False))
    ordered = get_all_students(students, sort_by=sort_key, reverse=reverse)
    print(f"\nShowing {len(ordered)} student record(s):")
    print(format_student_table(ordered))


def handle_search_students(students: list[dict]) -> None:
    """Search and display matching students."""
    query = prompt_string("Enter search keyword (ID, Name, or Department): ")
    matches = search_students(students, query)
    print(f"\nFound {len(matches)} matching record(s) for '{query}':")
    print(format_student_table(matches))


def handle_update_student(students: list[dict], data_file: Path) -> None:
    """Update student metadata or subject marks interactively."""
    student_id = prompt_string("Enter Student ID to update: ", validator=validate_student_id)
    current = get_student_by_id(students, student_id)
    print(f"\nEditing Record: {current['student_id']} - {current['name']} ({current['department']})")
    print("Press Enter to keep existing values.\n")

    updates: dict = {}
    new_name = prompt_string(f"Name [{current['name']}]: ", validator=validate_name, allow_blank=True)
    if new_name:
        updates["name"] = new_name

    new_dept = prompt_string(f"Department [{current['department']}]: ", allow_blank=True)
    if new_dept:
        updates["department"] = new_dept

    new_sem = prompt_int(f"Semester [{current['semester']}]: ", 1, 8, allow_blank=True)
    if new_sem is not None:
        updates["semester"] = new_sem

    new_att = prompt_float(f"Attendance % [{current['attendance']}]: ", 0.0, 100.0, allow_blank=True)
    if new_att is not None:
        updates["attendance"] = new_att

    edit_marks = input("Update subject marks? (y/N): ").strip().lower()
    if edit_marks == "y":
        mark_updates = {}
        for subject, old_score in current["marks"].items():
            val = prompt_float(f"  {subject} [{old_score}]: ", 0.0, 100.0, allow_blank=True)
            if val is not None:
                mark_updates[subject] = val
        if mark_updates:
            updates["marks"] = mark_updates

    if not updates:
        print("\n[Info] No changes supplied; record left unchanged.")
        return

    updated = update_student(students, student_id, updates)
    save_students(data_file, students)
    print(f"\n[Success] Student '{updated['student_id']}' updated and saved.")


def handle_delete_student(students: list[dict], data_file: Path) -> None:
    """Confirm and delete a student record."""
    student_id = prompt_string("Enter Student ID to delete: ", validator=validate_student_id)
    target = get_student_by_id(students, student_id)
    confirm = input(f"Confirm deletion of {target['student_id']} ({target['name']})? (yes/no): ").strip().lower()
    if confirm in {"yes", "y"}:
        removed = delete_student(students, student_id)
        save_students(data_file, students)
        print(f"\n[Success] Deleted record: {removed['student_id']} ({removed['name']}).")
    else:
        print("\n[Cancelled] Deletion aborted.")


def handle_reports_menu(students: list[dict]) -> None:
    """Display either full class summary or single-subject ranked report."""
    print("\nReport Options: [1] Full Class Summary  [2] Single Subject Ranked Report")
    choice = input("Select option (default 1): ").strip() or "1"
    if choice == "2":
        subject = prompt_string(f"Enter Subject ({', '.join(DEFAULT_SUBJECTS)}): ")
        print("\n" + generate_subject_report(students, subject))
    else:
        print("\n" + generate_class_summary_report(students))


def run_demo(data_file: Path = DATA_FILE, reports_dir: Path = REPORTS_DIR) -> None:
    """Execute a non-destructive automated demonstration of all features."""
    print_banner()
    print("[DEMO MODE] Loading persistent JSON dataset without modifying original file...\n")
    students = [dict(s, marks=dict(s["marks"])) for s in load_students(data_file)]

    print("1. Viewing All Students (sorted by Average Marks):")
    print(format_student_table(get_all_students(students, sort_by="average", reverse=True)))

    print("\n2. Searching Students matching 'Data Science':")
    print(format_student_table(search_students(students, "Data Science")))

    print("\n3. Demonstrating In-Memory CRUD (Create -> Update -> Transcript -> Delete):")
    demo_record = {
        "student_id": "STU1099",
        "name": "Elena Vance",
        "age": 20,
        "department": "Computer Science",
        "semester": 4,
        "email": "elena.vance@university.edu",
        "attendance": 90.0,
        "marks": {
            "Mathematics": 88,
            "Programming": 93,
            "Data Structures": 86,
            "Database Systems": 90,
            "Operating Systems": 84,
        },
    }
    create_student(students, demo_record)
    update_student(students, "STU1099", {"marks": {"Mathematics": 92}, "attendance": 92.5})
    print(generate_student_transcript(get_student_by_id(students, "STU1099")))
    delete_student(students, "STU1099")
    print("[Demo CRUD] Temporary record STU1099 created, updated, printed, and deleted cleanly.")

    print("\n4. Class Performance & Subject Summary Report:")
    print(generate_class_summary_report(students))

    exported = export_all_reports(students, reports_dir)
    print("\n5. Exported Reports:")
    for path in exported:
        print(f"  - {path}")


def main() -> None:
    """Main interactive CLI entry point."""
    parser = argparse.ArgumentParser(description="Student Record and Academic Management System (6615)")
    parser.add_argument("--demo", action="store_true", help="Run non-destructive automated feature demonstration")
    args = parser.parse_args()

    if args.demo:
        run_demo()
        return

    print_banner()
    try:
        students = load_students(DATA_FILE)
        print(f"Loaded {len(students)} student record(s) from '{DATA_FILE.name}'.")
    except (ValueError, RuntimeError) as exc:
        print(f"[Fatal Error] Could not load dataset: {exc}")
        return

    while True:
        print_menu()
        choice = input("\nSelect an option (1-9): ").strip()
        try:
            if choice == "1":
                handle_add_student(students, DATA_FILE)
            elif choice == "2":
                handle_view_students(students)
            elif choice == "3":
                handle_search_students(students)
            elif choice == "4":
                handle_update_student(students, DATA_FILE)
            elif choice == "5":
                handle_delete_student(students, DATA_FILE)
            elif choice == "6":
                sid = prompt_string("Enter Student ID for transcript: ", validator=validate_student_id)
                print("\n" + generate_student_transcript(get_student_by_id(students, sid)))
            elif choice == "7":
                handle_reports_menu(students)
            elif choice == "8":
                files = export_all_reports(students, REPORTS_DIR)
                print("\n[Success] Reports exported:")
                for file_path in files:
                    print(f"  -> {file_path}")
            elif choice == "9":
                print("\nSaving changes and exiting Student Academic Management System. Goodbye!")
                break
            else:
                print("  [Invalid Choice] Please enter a number between 1 and 9.")
        except (ValueError, KeyError, TypeError, RuntimeError) as exc:
            print(f"\n  [Operation Error] {exc}")
        except KeyboardInterrupt:
            print("\n\n[Interrupted] Exiting safely.")
            break


if __name__ == "__main__":
    main()
