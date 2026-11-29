# System Documentation — Assignment 6615

## 1. Overview

The **Student Record and Academic Management System (Assignment 6615)** is designed using **modular programming** principles in Python. Instead of placing all logic in a single script, functionality is organized into cohesive modules inside `src/`, each with well-defined inputs, outputs, and error-handling contracts.

---

## 2. Module Architecture

| Module | Primary Responsibility | Key Functions |
|---|---|---|
| `main.py` | CLI loop, user menu routing, `--demo` runner | `main()`, `run_demo()`, `handle_*()` |
| `src/validators.py` | Strict input & record validation, safe CLI prompts | `validate_student_id()`, `validate_marks()`, `validate_student_record()`, `prompt_int()`, `prompt_float()` |
| `src/storage.py` | Persistent JSON I/O, atomic writes, backup & recovery | `ensure_data_file()`, `load_dataset()`, `load_students()`, `save_students()`, `export_text_report()` |
| `src/crud.py` | In-memory CRUD, sorting, and keyword searching | `create_student()`, `get_student_by_id()`, `get_all_students()`, `search_students()`, `update_student()`, `delete_student()` |
| `src/calculations.py` | Grade, GPA, pass/detention status & class analytics | `calculate_total_and_average()`, `determine_grade_and_gpa()`, `check_academic_status()`, `compute_class_statistics()` |
| `src/reports.py` | Formatted ASCII tables, transcripts & file export | `format_student_table()`, `generate_student_transcript()`, `generate_class_summary_report()`, `export_all_reports()` |

---

## 3. Data Schema (`data/students.json`)

The JSON store uses a structured root object containing `metadata` and `students`:

```json
{
  "metadata": {
    "system_name": "Student Record and Academic Management System",
    "assignment": "6615",
    "academic_term": "Fall 2026",
    "subjects": ["Mathematics", "Programming", "Data Structures", "Database Systems", "Operating Systems"]
  },
  "students": [
    {
      "student_id": "STU1001",
      "name": "Aarav Sharma",
      "age": 20,
      "department": "Computer Science",
      "semester": 4,
      "email": "aarav.sharma@university.edu",
      "attendance": 94.0,
      "enrolled_date": "2025-01-15",
      "marks": {
        "Mathematics": 91,
        "Programming": 95,
        "Data Structures": 89,
        "Database Systems": 92,
        "Operating Systems": 88
      }
    }
  ]
}
```

---

## 4. Built-In Python Functions Matrix

| Built-In Function | Where Used | Purpose |
|---|---|---|
| `sum()` | `calculations.py` | Sums subject scores and class averages |
| `len()` | `calculations.py`, `crud.py`, `reports.py` | Counts subjects, records, and median positions |
| `min()` / `max()` | `calculations.py`, `reports.py` | Finds highest/lowest scoring subjects and class toppers |
| `sorted()` | `calculations.py`, `crud.py`, `reports.py` | Sorts students by ID, name, GPA, or average |
| `round()` / `abs()` | `calculations.py`, `validators.py` | Rounds averages/GPA and computes score spread |
| `zip()` | `calculations.py` | Pairs subject names with obtained scores cleanly |
| `enumerate()` | `crud.py`, `calculations.py`, `reports.py` | Tracks list indices during updates and ranked reports |
| `map()` | `calculations.py` | Transforms raw records into metric-enriched records |
| `filter()` | `calculations.py`, `crud.py` | Filters passing students, at-risk students, and search results |
| `all()` / `any()` | `calculations.py`, `crud.py`, `validators.py` | Checks subject pass conditions, duplicate IDs, and attendance flags |
| `isinstance()` | `validators.py`, `storage.py`, `crud.py` | Verifies input data types prior to processing |

---

## 5. Exception Handling Strategy

- **Input & Domain Validation (`ValueError`, `TypeError`):** Invalid IDs (`1234`), non-numeric marks, marks outside `[0, 100]`, invalid email syntax, or duplicate `student_id` entries raise descriptive exceptions caught by the CLI prompt loops or operation handlers.
- **Record Lookup (`KeyError`):** Searching for a non-existent `student_id` or unknown subject raises `KeyError`, returning a clean user message without terminating the menu loop.
- **Persistent Storage Safety (`FileNotFoundError`, `json.JSONDecodeError`, `OSError`):**
  - Missing JSON files are initialized automatically.
  - Corrupted JSON files are preserved via timestamped `.bak` backups before raising an informative `ValueError`.
  - Saves write first to a `.json.tmp` staging file and atomically replace the target via `os.replace()`.
