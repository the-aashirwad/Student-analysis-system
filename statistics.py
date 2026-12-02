"""
Statistical analysis module for Student Performance Analysis System.

Provides functions to compute individual student totals and averages,
subject-wise performance metrics, and overall class-level summary statistics
using Python's built-in statistics module.
"""

import statistics as py_stats
from typing import Any, Dict, List, Optional

from src import AVERAGE_COL, DEFAULT_SUBJECTS, TOTAL_COL

StudentRecord = Dict[str, Any]


def _get_subject_columns(
    records: List[StudentRecord], subject_cols: Optional[List[str]] = None
) -> List[str]:
    """
    Identify and validate available subject columns in the student records.

    Args:
        records: List of student dictionaries.
        subject_cols: Optional custom list of subject columns.

    Returns:
        List[str]: List of existing subject column names.
    """
    candidates = subject_cols or DEFAULT_SUBJECTS
    if not records:
        return list(candidates)

    available = [col for col in candidates if col in records[0]]
    if not available:
        raise ValueError(
            f"None of the required subject columns {candidates} were found in dataset."
        )
    return available


def calculate_student_totals(
    records: List[StudentRecord], subject_cols: Optional[List[str]] = None
) -> List[StudentRecord]:
    """
    Calculate and append a 'Total' field representing the sum of all subject marks for each student.

    Args:
        records: List of dictionaries containing student marks.
        subject_cols: Optional custom list of subject columns to sum.

    Returns:
        List[Dict[str, Any]]: A new list of copied dicts with 'Total' added.
    """
    if not records:
        return []

    subjects = _get_subject_columns(records, subject_cols)
    result: List[StudentRecord] = []
    for row in records:
        new_row = dict(row)
        total_val = sum(float(new_row[subj]) for subj in subjects)
        new_row[TOTAL_COL] = int(total_val) if total_val.is_integer() else round(total_val, 2)
        result.append(new_row)
    return result


def calculate_student_averages(
    records: List[StudentRecord], subject_cols: Optional[List[str]] = None
) -> List[StudentRecord]:
    """
    Calculate and append an 'Average' field representing the row-wise mean of subjects.

    Args:
        records: List of dictionaries containing student marks.
        subject_cols: Optional custom list of subject columns to average.

    Returns:
        List[Dict[str, Any]]: A new list of copied dicts with 'Average' added (rounded to 2 decimals).
    """
    if not records:
        return []

    subjects = _get_subject_columns(records, subject_cols)
    result: List[StudentRecord] = []
    for row in records:
        new_row = dict(row)
        avg_val = py_stats.mean(float(new_row[subj]) for subj in subjects)
        new_row[AVERAGE_COL] = round(avg_val, 2)
        result.append(new_row)
    return result


def calculate_subject_averages(
    records: List[StudentRecord], subject_cols: Optional[List[str]] = None
) -> Dict[str, float]:
    """
    Compute column-wise mean marks for each academic subject.

    Args:
        records: List of dictionaries containing student marks.
        subject_cols: Optional custom list of subject columns.

    Returns:
        Dict[str, float]: Mapping of subject name to average mark rounded to 2 decimal places.
    """
    if not records:
        return {}

    subjects = _get_subject_columns(records, subject_cols)
    return {
        subj: round(py_stats.mean(float(row[subj]) for row in records), 2)
        for subj in subjects
    }


def get_class_statistics(
    records: List[StudentRecord], subject_cols: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Compute overall class-level performance statistics.

    Calculates mean, median, standard deviation (sample, ddof=1), minimum, maximum,
    and total student count based on students' overall averages.

    Args:
        records: List of dictionaries containing student records.
        subject_cols: Optional custom list of subject columns.

    Returns:
        Dict[str, Any]: Dictionary containing class statistical metrics:
            - 'mean': float
            - 'median': float
            - 'std_dev': float
            - 'min': float
            - 'max': float
            - 'total_students': int
    """
    if not records:
        return {
            "mean": 0.0,
            "median": 0.0,
            "std_dev": 0.0,
            "min": 0.0,
            "max": 0.0,
            "total_students": 0,
        }

    if AVERAGE_COL not in records[0]:
        calc_records = calculate_student_averages(records, subject_cols)
    else:
        calc_records = records

    averages = [float(row[AVERAGE_COL]) for row in calc_records]
    std_val = py_stats.stdev(averages) if len(averages) >= 2 else 0.0

    return {
        "mean": round(py_stats.mean(averages), 2),
        "median": round(py_stats.median(averages), 2),
        "std_dev": round(std_val, 2),
        "min": round(min(averages), 2),
        "max": round(max(averages), 2),
        "total_students": len(calc_records),
    }
