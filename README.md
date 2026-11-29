# Assignment 6615: Student Record and Academic Management System

**Topic:** Modular Programming and Persistent Data Management in Python

A complete, beginner-friendly, menu-driven CLI application for managing student academic records with JSON file persistence, full CRUD operations, academic calculations powered by Python built-in functions, exception handling, and automated report generation.

---

## Key Features

- **Modular Architecture:** Clean separation of responsibilities across `validators.py`, `storage.py`, `crud.py`, `calculations.py`, and `reports.py`.
- **JSON Persistent Data Management:** Automatic directory/file initialization, atomic temp-file writes (`os.replace`), `.bak` safety backups, and corrupted-JSON detection.
- **Complete CRUD Workflow:** Create, Read (with multi-key sorting), Search (ID, name, department, email), Update (metadata & individual subject marks), and Delete (with confirmation).
- **Python Built-In Functions:** Demonstrates practical usage of `len()`, `sum()`, `min()`, `max()`, `sorted()`, `round()`, `abs()`, `enumerate()`, `zip()`, `map()`, `filter()`, `any()`, `all()`, and `isinstance()`.
- **Exception Handling:** Explicit validation and safe recovery for `ValueError`, `KeyError`, `TypeError`, `FileNotFoundError`, `json.JSONDecodeError`, and `OSError`.
- **Academic Reporting:** Individual student transcripts, ranked subject sheets, class performance summary, grade distribution, and `.txt`/`.json` report exports.

---

## Project Structure

```text
Assignment_6615/
├── main.py                       # Interactive CLI entry point & --demo mode
├── requirements.txt              # Standard library dependencies note
├── data/
│   └── students.json             # Preloaded realistic dataset (15 students)
├── src/
│   ├── __init__.py
│   ├── validators.py             # Input & record schema validators
│   ├── storage.py                # JSON persistence, backups, report export
│   ├── calculations.py           # GPA, grades, status & class stats
│   ├── crud.py                   # Create, Read, Search, Update, Delete functions
│   └── reports.py                # Formatted tables, transcripts & summaries
├── reports/
│   ├── class_summary_report.txt  # Exported plain-text class report
│   └── transcripts_summary.json  # Exported enriched JSON summary
├── tests/
│   ├── __init__.py
│   └── test_student_system.py    # Automated unittest suite
├── docs/
│   ├── documentation.md          # Complete system & module reference
│   ├── algorithms.md             # Step-by-step formal algorithms
│   ├── pseudocode.md             # Structured pseudocode
│   ├── flowcharts.md             # Mermaid & rendered PNG flowcharts
│   └── images/                   # High-resolution flowchart PNGs
└── screenshots/                  # Verified application screenshots
```

---

## Setup & Installation

1. Ensure **Python 3.10+** is installed:
   ```bash
   python --version
   ```
2. Navigate to the project folder:
   ```bash
   cd Assignment_6615
   ```
3. (Optional) Verify environment requirements:
   ```bash
   pip install -r requirements.txt
   ```
   *(All modules use the Python Standard Library; no third-party packages are required.)*

---

## Usage

### Run Interactive Application
```bash
python main.py
```

### Run Non-Destructive Feature Demo
```bash
python main.py --demo
```

### Run Automated Unit Tests
```bash
python -m unittest discover -s tests -v
```

---

## Grading Scale & Rules

| Percentage Range | Letter Grade | GPA (4.0 Scale) |
|---|---|---|
| 90.00 – 100.00 | A+ | 4.00 |
| 80.00 – 89.99 | A | 3.70 |
| 75.00 – 79.99 | B+ | 3.30 |
| 70.00 – 74.99 | B | 3.00 |
| 60.00 – 69.99 | C+ | 2.50 |
| 50.00 – 59.99 | C | 2.00 |
| 40.00 – 49.99 | D | 1.50 |
| Below 40.00 | F | 0.00 |

- **Subject Pass Mark:** `>= 40` in every subject (`all(...)`).
- **Attendance Eligibility:** `>= 75%` attendance required to avoid detention.

---

## Documentation & Visual Artifacts

- [System Documentation](docs/documentation.md)
- [Algorithms](docs/algorithms.md)
- [Pseudocode](docs/pseudocode.md)
- [Flowcharts](docs/flowcharts.md)

### Application Screenshots

| Main Menu | View & Sort Records |
|---|---|
| ![Main Menu](screenshots/01_main_menu.png) | ![View Students](screenshots/02_view_students.png) |

| CRUD Operations & Transcript | Class Performance Report |
|---|---|
| ![Add and Update](screenshots/03_add_and_update_student.png) | ![Academic Reports](screenshots/04_academic_reports.png) |
