"""Academic calculations demonstrating Python built-in functions."""

from typing import Any

PASS_MARK_THRESHOLD = 40.0
MIN_ATTENDANCE_THRESHOLD = 75.0


def calculate_total_and_average(marks: dict[str, float]) -> tuple[float, float]:
    """Compute total marks and percentage average using sum(), len(), and round()."""
    if not marks:
        raise ValueError("Cannot calculate totals from an empty marks dictionary.")
    scores = list(marks.values())
    total = round(float(sum(scores)), 2)
    average = round(total / len(scores), 2)
    return total, average


def determine_grade_and_gpa(average: float) -> tuple[str, float]:
    """Map numeric average percentage to a letter grade and 4.0-scale GPA."""
    if average >= 90.0:
        return "A+", 4.0
    if average >= 80.0:
        return "A", 3.7
    if average >= 75.0:
        return "B+", 3.3
    if average >= 70.0:
        return "B", 3.0
    if average >= 60.0:
        return "C+", 2.5
    if average >= 50.0:
        return "C", 2.0
    if average >= 40.0:
        return "D", 1.5
    return "F", 0.0


def check_academic_status(marks: dict[str, float], attendance: float) -> str:
    """Evaluate Pass/Fail/Detained status using all() and min()."""
    all_subjects_passed = all(score >= PASS_MARK_THRESHOLD for score in marks.values())
    attendance_eligible = attendance >= MIN_ATTENDANCE_THRESHOLD

    if all_subjects_passed and attendance_eligible:
        return "Pass"
    if not all_subjects_passed and not attendance_eligible:
        return "Fail & Detained"
    if not attendance_eligible:
        return "Detained (Low Attendance)"
    return "Fail"


def find_subject_extremes(marks: dict[str, float]) -> dict[str, Any]:
    """Identify highest and lowest scoring subjects using max(), min(), and zip()."""
    if not marks:
        return {"highest_subject": None, "highest_score": 0.0, "lowest_subject": None, "lowest_score": 0.0}

    pairs = list(zip(marks.keys(), marks.values()))
    highest_subject, highest_score = max(pairs, key=lambda item: item[1])
    lowest_subject, lowest_score = min(pairs, key=lambda item: item[1])
    return {
        "highest_subject": highest_subject,
        "highest_score": highest_score,
        "lowest_subject": lowest_subject,
        "lowest_score": lowest_score,
    }


def enrich_student_metrics(student: dict[str, Any]) -> dict[str, Any]:
    """Return a copy of a student record augmented with computed academic metrics."""
    marks = student["marks"]
    total, average = calculate_total_and_average(marks)
    grade, gpa = determine_grade_and_gpa(average)
    status = check_academic_status(marks, float(student["attendance"]))
    extremes = find_subject_extremes(marks)

    enriched = dict(student)
    enriched.update(
        {
            "total_marks": total,
            "max_marks": len(marks) * 100,
            "average": average,
            "grade": grade,
            "gpa": gpa,
            "status": status,
            **extremes,
        }
    )
    return enriched


def compute_class_statistics(students: list[dict[str, Any]]) -> dict[str, Any]:
    """Calculate comprehensive class-wide statistics using Python built-in functions."""
    if not students:
        return {
            "total_students": 0,
            "class_average": 0.0,
            "median_average": 0.0,
            "highest_student": None,
            "lowest_student": None,
            "pass_count": 0,
            "fail_or_detained_count": 0,
            "pass_rate": 0.0,
            "average_attendance": 0.0,
            "grade_distribution": {},
            "subject_statistics": {},
            "department_averages": {},
            "at_risk_students": [],
            "has_perfect_attendance": False,
        }

    enriched = list(map(enrich_student_metrics, students))
    averages = [record["average"] for record in enriched]
    attendances = [float(record["attendance"]) for record in enriched]

    sorted_by_avg = sorted(enriched, key=lambda item: item["average"], reverse=True)
    sorted_scores = sorted(averages)
    mid = len(sorted_scores) // 2
    if len(sorted_scores) % 2 == 1:
        median_avg = sorted_scores[mid]
    else:
        median_avg = round((sorted_scores[mid - 1] + sorted_scores[mid]) / 2.0, 2)

    passed = list(filter(lambda item: item["status"] == "Pass", enriched))
    at_risk = list(
        filter(
            lambda item: item["status"] != "Pass" or item["average"] < 60.0 or float(item["attendance"]) < 75.0,
            enriched,
        )
    )

    grade_order = ["A+", "A", "B+", "B", "C+", "C", "D", "F"]
    grade_distribution = {
        grade: sum(1 for item in enriched if item["grade"] == grade)
        for grade in grade_order
    }

    all_subjects = list(enriched[0]["marks"].keys())
    subject_stats: dict[str, dict[str, Any]] = {}
    for subject in all_subjects:
        sub_scores = [item["marks"][subject] for item in enriched if subject in item["marks"]]
        topper = max(enriched, key=lambda item: item["marks"].get(subject, -1))
        subject_stats[subject] = {
            "average": round(sum(sub_scores) / len(sub_scores), 2),
            "highest": max(sub_scores),
            "lowest": min(sub_scores),
            "spread": round(abs(max(sub_scores) - min(sub_scores)), 2),
            "topper_name": topper["name"],
            "topper_id": topper["student_id"],
            "pass_count": sum(1 for s in sub_scores if s >= PASS_MARK_THRESHOLD),
        }

    departments = sorted({item["department"] for item in enriched})
    department_averages = {}
    for dept in departments:
        dept_records = [item for item in enriched if item["department"] == dept]
        department_averages[dept] = {
            "count": len(dept_records),
            "average": round(sum(r["average"] for r in dept_records) / len(dept_records), 2),
            "attendance": round(sum(float(r["attendance"]) for r in dept_records) / len(dept_records), 2),
        }

    return {
        "total_students": len(enriched),
        "class_average": round(sum(averages) / len(averages), 2),
        "median_average": round(median_avg, 2),
        "highest_student": sorted_by_avg[0],
        "lowest_student": sorted_by_avg[-1],
        "pass_count": len(passed),
        "fail_or_detained_count": len(enriched) - len(passed),
        "pass_rate": round((len(passed) / len(enriched)) * 100.0, 2),
        "average_attendance": round(sum(attendances) / len(attendances), 2),
        "grade_distribution": grade_distribution,
        "subject_statistics": subject_stats,
        "department_averages": department_averages,
        "at_risk_students": sorted(at_risk, key=lambda item: item["average"]),
        "has_perfect_attendance": any(att >= 100.0 for att in attendances),
        "ranked_students": [
            {"rank": idx, **record}
            for idx, record in enumerate(sorted_by_avg, start=1)
        ],
    }
