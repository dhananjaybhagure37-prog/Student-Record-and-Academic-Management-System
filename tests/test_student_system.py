"""Automated unit tests for Assignment 6615."""

import json
import tempfile
import unittest
from pathlib import Path

from src.calculations import (
    calculate_total_and_average,
    check_academic_status,
    compute_class_statistics,
    determine_grade_and_gpa,
    find_subject_extremes,
)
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
    generate_class_summary_report,
    generate_student_transcript,
    generate_subject_report,
)
from src.storage import load_students, save_students
from src.validators import validate_email, validate_marks, validate_student_id


SAMPLE_STUDENT = {
    "student_id": "stu1050",
    "name": "  Test   Student  ",
    "age": 20,
    "department": "Computer Science",
    "semester": 4,
    "email": "TEST.STUDENT@UNIVERSITY.EDU",
    "attendance": 88.5,
    "enrolled_date": "2026-01-15",
    "marks": {
        "Mathematics": 85,
        "Programming": 92,
        "Data Structures": 78,
        "Database Systems": 88,
        "Operating Systems": 82,
    },
}


class TestValidatorsAndCalculations(unittest.TestCase):
    """Test validation rules and built-in function calculations."""

    def test_valid_and_invalid_student_id(self):
        self.assertEqual(validate_student_id("stu1001"), "STU1001")
        with self.assertRaises(ValueError):
            validate_student_id("12345")

    def test_valid_and_invalid_email(self):
        self.assertEqual(validate_email("User@Domain.COM"), "user@domain.com")
        with self.assertRaises(ValueError):
            validate_email("invalid-email")

    def test_validate_marks_boundaries(self):
        with self.assertRaises(ValueError):
            validate_marks({"Mathematics": 105}, ["Mathematics"])
        with self.assertRaises(ValueError):
            validate_marks({"Mathematics": -1}, ["Mathematics"])

    def test_calculations_and_status(self):
        total, avg = calculate_total_and_average(SAMPLE_STUDENT["marks"])
        self.assertEqual(total, 425.0)
        self.assertEqual(avg, 85.0)

        grade, gpa = determine_grade_and_gpa(avg)
        self.assertEqual(grade, "A")
        self.assertEqual(gpa, 3.7)

        self.assertEqual(check_academic_status(SAMPLE_STUDENT["marks"], 88.5), "Pass")
        self.assertEqual(check_academic_status(SAMPLE_STUDENT["marks"], 70.0), "Detained (Low Attendance)")

        failing_marks = dict(SAMPLE_STUDENT["marks"], Mathematics=32)
        self.assertEqual(check_academic_status(failing_marks, 80.0), "Fail")

        extremes = find_subject_extremes(SAMPLE_STUDENT["marks"])
        self.assertEqual(extremes["highest_subject"], "Programming")
        self.assertEqual(extremes["lowest_subject"], "Data Structures")


class TestCrudAndJsonPersistence(unittest.TestCase):
    """Test CRUD workflow, exception handling, and JSON storage."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.json_path = Path(self.temp_dir.name) / "students.json"
        self.students = []

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_crud_lifecycle_and_exceptions(self):
        created = create_student(self.students, dict(SAMPLE_STUDENT))
        self.assertEqual(created["student_id"], "STU1050")
        self.assertEqual(created["name"], "Test Student")
        self.assertEqual(created["email"], "test.student@university.edu")

        # Duplicate ID must raise ValueError
        with self.assertRaises(ValueError):
            create_student(self.students, dict(SAMPLE_STUDENT))

        # Read & Search
        fetched = get_student_by_id(self.students, "stu1050")
        self.assertEqual(fetched["name"], "Test Student")
        self.assertEqual(len(search_students(self.students, "Computer")), 1)
        self.assertEqual(len(get_all_students(self.students)), 1)

        # Update
        updated = update_student(self.students, "STU1050", {"attendance": 95.0, "marks": {"Mathematics": 95}})
        self.assertEqual(updated["attendance"], 95.0)
        self.assertEqual(updated["marks"]["Mathematics"], 95.0)

        # Save & Reload JSON
        save_students(self.json_path, self.students)
        reloaded = load_students(self.json_path)
        self.assertEqual(len(reloaded), 1)
        self.assertEqual(reloaded[0]["marks"]["Mathematics"], 95.0)

        # Delete & missing record KeyError
        removed = delete_student(self.students, "STU1050")
        self.assertEqual(removed["student_id"], "STU1050")
        with self.assertRaises(KeyError):
            get_student_by_id(self.students, "STU1050")

    def test_corrupted_json_creates_backup_and_raises(self):
        self.json_path.write_text("{ invalid json !!", encoding="utf-8")
        with self.assertRaises(ValueError):
            load_students(self.json_path)
        backups = list(Path(self.temp_dir.name).glob("*.bak"))
        self.assertEqual(len(backups), 1)


class TestReportsAndDataset(unittest.TestCase):
    """Test report generation against the bundled realistic dataset."""

    def test_bundled_dataset_reports_and_export(self):
        project_root = Path(__file__).resolve().parents[1]
        students = load_students(project_root / "data" / "students.json")
        self.assertGreaterEqual(len(students), 15)

        stats = compute_class_statistics(students)
        self.assertEqual(stats["total_students"], len(students))
        self.assertGreater(stats["class_average"], 0)

        transcript = generate_student_transcript(students[0])
        self.assertIn("OFFICIAL STUDENT ACADEMIC TRANSCRIPT", transcript)

        summary = generate_class_summary_report(students)
        self.assertIn("SUBJECT-WISE PERFORMANCE SUMMARY", summary)

        sub_report = generate_subject_report(students, "Mathematics")
        self.assertIn("SUBJECT REPORT: MATHEMATICS", sub_report)

        with tempfile.TemporaryDirectory() as tmp_reports:
            exported = export_all_reports(students, tmp_reports)
            self.assertEqual(len(exported), 2)
            for p in exported:
                self.assertTrue(p.exists())
                self.assertGreater(p.stat().st_size, 100)
            parsed = json.loads(exported[1].read_text(encoding="utf-8"))
            self.assertEqual(len(parsed["transcripts"]), len(students))


if __name__ == "__main__":
    unittest.main()
