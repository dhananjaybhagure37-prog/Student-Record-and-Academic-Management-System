"""Formatted academic report generation and file export."""

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from src.calculations import compute_class_statistics, enrich_student_metrics
from src.storage import export_text_report


def format_student_table(students: list[dict[str, Any]]) -> str:
    """Format a list of student records as an aligned ASCII table."""
    if not students:
        return "No student records found."

    enriched = [enrich_student_metrics(s) if "average" not in s else s for s in students]
    header = (
        f"{'ID':<8} | {'Name':<20} | {'Department':<22} | {'Sem':>3} | "
        f"{'Att%':>5} | {'Avg%':>6} | {'GPA':>4} | {'Grade':>5} | {'Status'}"
    )
    divider = "-" * len(header)
    lines = [divider, header, divider]

    for s in enriched:
        lines.append(
            f"{s['student_id']:<8} | {s['name'][:20]:<20} | {s['department'][:22]:<22} | "
            f"{s['semester']:>3} | {float(s['attendance']):>5.1f} | {s['average']:>6.2f} | "
            f"{s['gpa']:>4.2f} | {s['grade']:>5} | {s['status']}"
        )
    lines.append(divider)
    return "\n".join(lines)


def generate_student_transcript(student: dict[str, Any]) -> str:
    """Generate a detailed individual student academic transcript."""
    s = enrich_student_metrics(student)
    lines = [
        "=" * 68,
        "                 OFFICIAL STUDENT ACADEMIC TRANSCRIPT",
        "=" * 68,
        f"Student ID   : {s['student_id']:<18} Department  : {s['department']}",
        f"Full Name    : {s['name']:<18} Semester    : {s['semester']}",
        f"Age          : {s['age']:<18} Email       : {s['email']}",
        f"Enrolled On  : {s.get('enrolled_date', 'N/A'):<18} Attendance  : {float(s['attendance']):.1f}%",
        "-" * 68,
        f"{'Subject':<28} | {'Marks Obtained':>14} | {'Max':>5} | {'Result'}",
        "-" * 68,
    ]

    for idx, (subject, score) in enumerate(s["marks"].items(), start=1):
        sub_result = "PASS" if score >= 40.0 else "FAIL"
        lines.append(f"{idx}. {subject:<25} | {score:>14.2f} | {100:>5} | {sub_result}")

    lines.extend(
        [
            "-" * 68,
            f"Total Marks  : {s['total_marks']:.2f} / {s['max_marks']}",
            f"Percentage   : {s['average']:.2f}%",
            f"Letter Grade : {s['grade']}   (GPA: {s['gpa']:.2f} / 4.00)",
            f"Best Subject : {s['highest_subject']} ({s['highest_score']:.1f})",
            f"Weakest Subj : {s['lowest_subject']} ({s['lowest_score']:.1f})",
            f"Final Status : {s['status']}",
            "=" * 68,
        ]
    )
    return "\n".join(lines)


def generate_class_summary_report(students: list[dict[str, Any]]) -> str:
    """Generate a comprehensive class performance and subject summary report."""
    stats = compute_class_statistics(students)
    if stats["total_students"] == 0:
        return "No student records available to generate a class summary report."

    top_student = stats["highest_student"]
    low_student = stats["lowest_student"]

    lines = [
        "=" * 78,
        "         CLASS PERFORMANCE & ACADEMIC ANALYTICS REPORT (ASSIGNMENT 6615)",
        "=" * 78,
        f"Generated At       : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"Total Students     : {stats['total_students']}",
        f"Class Average      : {stats['class_average']:.2f}%   (Median: {stats['median_average']:.2f}%)",
        f"Average Attendance : {stats['average_attendance']:.2f}%",
        f"Pass / Non-Pass    : {stats['pass_count']} Passed ({stats['pass_rate']:.1f}%) | "
        f"{stats['fail_or_detained_count']} Fail/Detained",
        f"Top Performer      : {top_student['name']} ({top_student['student_id']}) - "
        f"{top_student['average']:.2f}% [{top_student['grade']}]",
        f"Lowest Performer   : {low_student['name']} ({low_student['student_id']}) - "
        f"{low_student['average']:.2f}% [{low_student['grade']}]",
        "",
        "--- SUBJECT-WISE PERFORMANCE SUMMARY ---",
        f"{'Subject':<22} | {'Avg%':>6} | {'High':>6} | {'Low':>6} | {'Pass':>5} | {'Subject Topper'}",
        "-" * 78,
    ]

    for subject, info in stats["subject_statistics"].items():
        lines.append(
            f"{subject:<22} | {info['average']:>6.2f} | {info['highest']:>6.1f} | "
            f"{info['lowest']:>6.1f} | {info['pass_count']:>2}/{stats['total_students']:<2} | "
            f"{info['topper_name']} ({info['topper_id']})"
        )

    lines.extend(["", "--- GRADE DISTRIBUTION ---"])
    for grade, count in stats["grade_distribution"].items():
        bar = "#" * (count * 2)
        lines.append(f"  {grade:<3} : {count:>2}  {bar}")

    lines.extend(["", "--- DEPARTMENT SUMMARY ---"])
    lines.append(f"{'Department':<26} | {'Students':>8} | {'Avg Score%':>10} | {'Avg Att%':>9}")
    lines.append("-" * 62)
    for dept, d_info in stats["department_averages"].items():
        lines.append(
            f"{dept:<26} | {d_info['count']:>8} | {d_info['average']:>10.2f} | {d_info['attendance']:>9.2f}"
        )

    lines.extend(["", "--- AT-RISK / ATTENTION REQUIRED STUDENTS ---"])
    if not stats["at_risk_students"]:
        lines.append("  All students meet passing marks and attendance requirements.")
    else:
        for student in stats["at_risk_students"]:
            lines.append(
                f"  * {student['student_id']} | {student['name']:<18} | Avg: {student['average']:>5.2f}% | "
                f"Att: {float(student['attendance']):>5.1f}% | Status: {student['status']}"
            )

    lines.append("=" * 78)
    return "\n".join(lines)


def generate_subject_report(students: list[dict[str, Any]], subject_name: str) -> str:
    """Generate a ranked score sheet for a specific subject."""
    if not students:
        return "No students in dataset."

    available = list(students[0]["marks"].keys())
    matched = next((sub for sub in available if sub.lower() == subject_name.strip().lower()), None)
    if matched is None:
        raise KeyError(f"Subject '{subject_name}' not found. Available: {', '.join(available)}")

    ranked = sorted(students, key=lambda s: s["marks"].get(matched, 0), reverse=True)
    scores = [s["marks"][matched] for s in ranked]
    avg_score = round(sum(scores) / len(scores), 2)

    lines = [
        "=" * 64,
        f"  SUBJECT REPORT: {matched.upper()}",
        "=" * 64,
        f"Class Average: {avg_score:.2f}% | Highest: {max(scores):.1f} | Lowest: {min(scores):.1f}",
        "-" * 64,
        f"{'Rank':>4} | {'ID':<8} | {'Name':<22} | {'Marks':>6} | {'Result'}",
        "-" * 64,
    ]
    for rank, s in enumerate(ranked, start=1):
        mark = s["marks"][matched]
        res = "PASS" if mark >= 40.0 else "FAIL"
        lines.append(f"{rank:>4} | {s['student_id']:<8} | {s['name'][:22]:<22} | {mark:>6.1f} | {res}")
    lines.append("=" * 64)
    return "\n".join(lines)


def export_all_reports(students: list[dict[str, Any]], reports_dir: str | Path) -> list[Path]:
    """Export class summary report (.txt) and enriched transcripts (.json) to disk."""
    target_dir = Path(reports_dir)
    target_dir.mkdir(parents=True, exist_ok=True)

    summary_text = generate_class_summary_report(students)
    txt_path = export_text_report(target_dir / "class_summary_report.txt", summary_text)

    enriched_records = [enrich_student_metrics(s) for s in students]
    stats = compute_class_statistics(students)
    json_payload = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "summary": {
            "total_students": stats["total_students"],
            "class_average": stats["class_average"],
            "median_average": stats["median_average"],
            "pass_rate": stats["pass_rate"],
            "average_attendance": stats["average_attendance"],
        },
        "transcripts": enriched_records,
    }
    json_path = target_dir / "transcripts_summary.json"
    with json_path.open("w", encoding="utf-8") as handle:
        json.dump(json_payload, handle, indent=2, ensure_ascii=False)

    return [txt_path, json_path]
