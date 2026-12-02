"""
Reporting module for Student Performance Analysis System.

Provides formatting and display utilities for individual student report cards,
comprehensive class summaries, and CSV data export functionality.
"""

from pathlib import Path
from typing import Any, Dict, List, Union

from src import (
    AVERAGE_COL,
    DEFAULT_SUBJECTS,
    GRADE_COL,
    NAME_COL,
    REQUIRED_COLUMNS,
    STUDENT_ID_COL,
    TOTAL_COL,
)
from src.data_loader import get_student, save_data
from src.grading import (
    assign_grades,
    get_grade_distribution,
    get_low_performers,
    get_top_performers,
    identify_weak_subjects,
)
from src.statistics import (
    calculate_student_averages,
    calculate_student_totals,
    calculate_subject_averages,
    get_class_statistics,
)

StudentRecord = Dict[str, Any]


def _ensure_enriched(records: List[StudentRecord]) -> List[StudentRecord]:
    """Ensure every student record has Total, Average, and Grade fields."""
    if not records:
        return []

    result = [dict(row) for row in records]
    if TOTAL_COL not in result[0]:
        result = calculate_student_totals(result)
    if AVERAGE_COL not in result[0]:
        result = calculate_student_averages(result)
    if GRADE_COL not in result[0]:
        result = assign_grades(result)
    return result


def individual_report(records: List[StudentRecord], student_id: Union[str, int]) -> bool:
    """
    Print a formatted, comprehensive academic report card for a single student.

    Args:
        records: List of dictionaries containing student records.
        student_id: The identifier of the student to report on.

    Returns:
        bool: True if student was found and report printed, False otherwise.
    """
    enriched = _ensure_enriched(records)
    record = get_student(enriched, student_id)

    if record is None:
        print(f"\n[!] Student with ID '{student_id}' was not found in the records.")
        available = ", ".join(str(r[STUDENT_ID_COL]) for r in enriched[:10])
        print(f"    Available student IDs include: {available}...")
        return False

    sid = record[STUDENT_ID_COL]
    name = record[NAME_COL]
    total = float(record[TOTAL_COL])
    avg = float(record[AVERAGE_COL])
    grade = record[GRADE_COL]
    max_total = len(DEFAULT_SUBJECTS) * 100
    overall_status = "PASSED" if avg >= 40.0 else "NEEDS IMPROVEMENT / FAILED"

    print("\n" + "=" * 62)
    print("               ACADEMIC PERFORMANCE REPORT CARD")
    print("=" * 62)
    print(f" Student ID : {sid:<15} Name : {name}")
    print("-" * 62)
    print(f" {'SUBJECT':<24} {'MARKS':<12} {'MAX MARKS':<12} {'STATUS':<10}")
    print("-" * 62)

    for subj in DEFAULT_SUBJECTS:
        if subj in record:
            mark = float(record[subj])
            status = "Pass" if mark >= 40.0 else "Fail"
            print(f" {subj:<24} {mark:<12.1f} {100:<12} {status:<10}")

    print("-" * 62)
    print(f" Cumulative Total : {total:.1f} / {max_total}")
    print(f" Overall Average  : {avg:.2f}%")
    print(f" Assigned Grade   : {grade}")
    print(f" Academic Status  : {overall_status}")
    print("=" * 62 + "\n")
    return True


def class_summary(records: List[StudentRecord]) -> None:
    """
    Print a comprehensive class-wide performance summary.

    Displays:
        - Class enrollment & overall average/median/std dev
        - Subject-wise average scores
        - Grade distribution breakdown
        - Top 3 and Bottom 3 student performers
        - Identified weak subjects (below 60% average)

    Args:
        records: List of dictionaries containing student records.
    """
    if not records:
        print("\n[!] Cannot generate class summary: dataset is empty.")
        return

    enriched = _ensure_enriched(records)
    stats = get_class_statistics(enriched)
    subj_avgs = calculate_subject_averages(enriched)
    dist = get_grade_distribution(enriched)
    top_3 = get_top_performers(enriched, n=3)
    low_3 = get_low_performers(enriched, n=3)
    weak_subjs = identify_weak_subjects(enriched, threshold=60.0)

    print("\n" + "=" * 70)
    print("                    CLASS PERFORMANCE SUMMARY REPORT")
    print("=" * 70)

    print("\n[1] OVERALL CLASS METRICS")
    print("-" * 70)
    print(f"  Total Students Enrolled : {stats['total_students']}")
    print(f"  Class Mean Average      : {stats['mean']:.2f}%")
    print(f"  Class Median Average    : {stats['median']:.2f}%")
    print(f"  Standard Deviation      : {stats['std_dev']:.2f}%")
    print(f"  Highest Student Average : {stats['max']:.2f}%")
    print(f"  Lowest Student Average  : {stats['min']:.2f}%")

    print("\n[2] SUBJECT-WISE AVERAGE SCORES")
    print("-" * 70)
    for subj, avg in subj_avgs.items():
        bench_indicator = "(! Weak)" if avg < 60.0 else "(Good)"
        print(f"  • {subj:<20} : {avg:>6.2f}%   {bench_indicator}")

    print("\n[3] GRADE DISTRIBUTION BREAKDOWN")
    print("-" * 70)
    total_st = stats["total_students"]
    for grade, count in dist.items():
        pct = (count / total_st * 100.0) if total_st > 0 else 0.0
        bar = "#" * int(count)
        print(f"  • Grade {grade:<3} : {count:>2} students ({pct:>5.1f}%)  {bar}")

    print("\n[4] TOP 3 PERFORMING STUDENTS")
    print("-" * 70)
    for idx, row in enumerate(top_3):
        print(
            f"  {idx + 1}. {row[NAME_COL]} ({row[STUDENT_ID_COL]}) - "
            f"Average: {float(row[AVERAGE_COL]):.2f}%, Grade: {row[GRADE_COL]}"
        )

    print("\n[5] BOTTOM 3 PERFORMING STUDENTS (Need Attention)")
    print("-" * 70)
    for idx, row in enumerate(low_3):
        print(
            f"  {idx + 1}. {row[NAME_COL]} ({row[STUDENT_ID_COL]}) - "
            f"Average: {float(row[AVERAGE_COL]):.2f}%, Grade: {row[GRADE_COL]}"
        )

    print("\n[6] WEAK SUBJECTS IDENTIFICATION (Threshold: < 60.0%)")
    print("-" * 70)
    if weak_subjs:
        for subj, avg in weak_subjs.items():
            deficit = 60.0 - avg
            print(f"  ! {subj:<20} : {avg:.2f}% (Deficit from benchmark: -{deficit:.2f}%)")
    else:
        print("  ✓ All subjects have satisfied the benchmark threshold (>= 60.0%).")

    print("=" * 70 + "\n")


def export_report(records: List[StudentRecord], output_path: Union[str, Path]) -> str:
    """
    Export enriched student data (including Total, Average, and Grade) to a CSV file.

    Args:
        records: List of dictionaries containing student records.
        output_path: Target path for the exported CSV file.

    Returns:
        str: Absolute path of the exported CSV file.
    """
    enriched = _ensure_enriched(records)
    columns = REQUIRED_COLUMNS + [TOTAL_COL, AVERAGE_COL, GRADE_COL]
    saved_path = save_data(enriched, output_path, columns=columns)
    print(f"\n[✓] Successfully exported report with {len(enriched)} records to:")
    print(f"    {saved_path}\n")
    return str(saved_path)
