"""
Grading and performance categorization module for Student Performance Analysis System.

Provides grade assignments based on percentage thresholds, identifies top and low
performers, detects subjects with sub-threshold averages, and computes grade distributions.
"""

from typing import Any, Dict, List, Optional

from src import AVERAGE_COL, GRADE_COL, GRADE_SCALE
from src.statistics import calculate_student_averages, calculate_subject_averages

StudentRecord = Dict[str, Any]


def score_to_grade(average_score: float) -> str:
    """
    Convert a numeric average score into a letter grade based on standard grading scale.

    Scale:
        - A+ : >= 90
        - A  : >= 80 and < 90
        - B+ : >= 70 and < 80
        - B  : >= 60 and < 70
        - C  : >= 50 and < 60
        - D  : >= 40 and < 50
        - F  : < 40

    Args:
        average_score: Numeric average mark (0 - 100).

    Returns:
        str: Letter grade corresponding to the score.
    """
    for threshold, grade in GRADE_SCALE:
        if average_score >= threshold:
            return grade
    return "F"


def assign_grades(
    records: List[StudentRecord], subject_cols: Optional[List[str]] = None
) -> List[StudentRecord]:
    """
    Assign letter grades to each student based on their average score.

    If the 'Average' field is not already present, it will be automatically computed.

    Args:
        records: List of dictionaries containing student marks.
        subject_cols: Optional custom list of subject columns.

    Returns:
        List[Dict[str, Any]]: A new list of dicts with the 'Grade' field added.
    """
    if not records:
        return []

    if AVERAGE_COL not in records[0]:
        working = calculate_student_averages(records, subject_cols)
    else:
        working = [dict(row) for row in records]

    for row in working:
        row[GRADE_COL] = score_to_grade(float(row[AVERAGE_COL]))

    return working


def get_top_performers(
    records: List[StudentRecord], n: int = 5, subject_cols: Optional[List[str]] = None
) -> List[StudentRecord]:
    """
    Retrieve the top N students ranked by overall average score in descending order.

    Args:
        records: List of dictionaries containing student marks.
        n: Number of top students to return (default 5).
        subject_cols: Optional custom list of subject columns.

    Returns:
        List[Dict[str, Any]]: Top N performing students sorted by Average descending.
    """
    if not records or n <= 0:
        return []

    if AVERAGE_COL not in records[0]:
        working = calculate_student_averages(records, subject_cols)
    else:
        working = [dict(row) for row in records]

    return sorted(working, key=lambda r: float(r[AVERAGE_COL]), reverse=True)[:n]


def get_low_performers(
    records: List[StudentRecord], n: int = 5, subject_cols: Optional[List[str]] = None
) -> List[StudentRecord]:
    """
    Retrieve the lowest N students ranked by overall average score in ascending order.

    Args:
        records: List of dictionaries containing student marks.
        n: Number of low-performing students to return (default 5).
        subject_cols: Optional custom list of subject columns.

    Returns:
        List[Dict[str, Any]]: Lowest N performing students sorted by Average ascending.
    """
    if not records or n <= 0:
        return []

    if AVERAGE_COL not in records[0]:
        working = calculate_student_averages(records, subject_cols)
    else:
        working = [dict(row) for row in records]

    return sorted(working, key=lambda r: float(r[AVERAGE_COL]))[:n]


def identify_weak_subjects(
    records: List[StudentRecord],
    threshold: float = 60.0,
    subject_cols: Optional[List[str]] = None,
) -> Dict[str, float]:
    """
    Identify academic subjects where the class average falls below a given benchmark threshold.

    Args:
        records: List of dictionaries containing student marks.
        threshold: Minimum acceptable average score (default 60.0).
        subject_cols: Optional custom list of subject columns.

    Returns:
        Dict[str, float]: Mapping of subjects with average strictly below threshold to average mark.
    """
    if not records:
        return {}

    subject_avgs = calculate_subject_averages(records, subject_cols)
    return {subj: avg for subj, avg in subject_avgs.items() if avg < threshold}


def get_grade_distribution(
    records: List[StudentRecord], subject_cols: Optional[List[str]] = None
) -> Dict[str, int]:
    """
    Calculate the frequency count of students in each grade category.

    Ensures all standard grades ('A+', 'A', 'B+', 'B', 'C', 'D', 'F') are represented,
    even if their count is zero.

    Args:
        records: List of dictionaries containing student records.
        subject_cols: Optional custom list of subject columns.

    Returns:
        Dict[str, int]: Ordered mapping of letter grade to student counts.
    """
    distribution: Dict[str, int] = {grade: 0 for _, grade in GRADE_SCALE}
    if not records:
        return distribution

    if GRADE_COL not in records[0]:
        working = assign_grades(records, subject_cols)
    else:
        working = records

    for row in working:
        grade = str(row.get(GRADE_COL, "F"))
        if grade in distribution:
            distribution[grade] += 1

    return distribution
