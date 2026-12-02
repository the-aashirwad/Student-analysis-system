"""
Student Performance Analysis System
A modular Python package for analyzing academic performance, calculating statistics,
assigning grades, and generating visual reports.
"""

from __future__ import annotations
from typing import List, Tuple

__version__ = "1.0.0"

# Core schema constants
STUDENT_ID_COL: str = "Student_ID"
NAME_COL: str = "Name"
DEFAULT_SUBJECTS: List[str] = ["Math", "Science", "English", "History", "Computer_Science"]
REQUIRED_COLUMNS: List[str] = [STUDENT_ID_COL, NAME_COL] + DEFAULT_SUBJECTS
AVERAGE_COL: str = "Average"
TOTAL_COL: str = "Total"
GRADE_COL: str = "Grade"

# Standard grading scale
GRADE_SCALE: List[Tuple[float, str]] = [
    (90.0, "A+"),
    (80.0, "A"),
    (70.0, "B+"),
    (60.0, "B"),
    (50.0, "C"),
    (40.0, "D"),
    (0.0, "F"),
]
