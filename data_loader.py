"""
Data loader module for Student Performance Analysis System.

Handles CSV ingestion, schema validation, saving records, pretty-printing datasets,
and individual student record retrieval using only Python's standard library.
"""

import csv
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from src import (
    AVERAGE_COL,
    DEFAULT_SUBJECTS,
    GRADE_COL,
    NAME_COL,
    REQUIRED_COLUMNS,
    STUDENT_ID_COL,
    TOTAL_COL,
)

StudentRecord = Dict[str, Any]


def _parse_mark(raw_value: Any, subject: str) -> Union[int, float]:
    """Parse and validate a single subject mark within [0, 100]."""
    if raw_value is None or str(raw_value).strip() == "":
        raise ValueError(f"Column '{subject}' contains missing or empty values.")
    try:
        numeric = float(str(raw_value).strip())
    except (ValueError, TypeError) as exc:
        raise ValueError(f"Column '{subject}' contains non-numeric values: {exc}") from exc

    if math.isnan(numeric) or math.isinf(numeric):
        raise ValueError(f"Column '{subject}' contains invalid numeric value '{raw_value}'.")

    if numeric < 0 or numeric > 100:
        raise ValueError(f"Column '{subject}' contains values outside the 0-100 range.")

    return int(numeric) if numeric.is_integer() else round(numeric, 2)


def load_data(filepath: Union[str, Path]) -> List[StudentRecord]:
    """
    Load student performance data from a CSV file into a list of dictionaries.

    Validates that the file exists and contains all required columns.
    Ensures that marks are numeric and within the valid range (0 - 100).

    Args:
        filepath: Path to the CSV dataset.

    Returns:
        List[Dict[str, Any]]: Validated list of student record dictionaries.

    Raises:
        FileNotFoundError: If the specified file does not exist.
        ValueError: If required columns are missing or data format is invalid.
    """
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Dataset file not found at: {path.resolve()}")

    records: List[StudentRecord] = []
    try:
        with path.open("r", encoding="utf-8", newline="") as csv_file:
            reader = csv.DictReader(csv_file)
            if reader.fieldnames is None:
                raise ValueError("CSV file is empty or missing a header row.")

            fieldnames = [col.strip() for col in reader.fieldnames]
            missing_columns = [col for col in REQUIRED_COLUMNS if col not in fieldnames]
            if missing_columns:
                raise ValueError(
                    f"Dataset is missing required columns: {missing_columns}. "
                    f"Expected columns: {REQUIRED_COLUMNS}"
                )

            for raw_row in reader:
                if not any(v is not None and str(v).strip() != "" for v in raw_row.values()):
                    continue

                record: StudentRecord = {
                    STUDENT_ID_COL: str(raw_row.get(STUDENT_ID_COL, "")).strip(),
                    NAME_COL: str(raw_row.get(NAME_COL, "")).strip(),
                }

                for subject in DEFAULT_SUBJECTS:
                    record[subject] = _parse_mark(raw_row.get(subject), subject)

                # Preserve any extra columns if present
                for extra_col in fieldnames:
                    if extra_col not in record and extra_col in raw_row:
                        record[extra_col] = raw_row[extra_col]

                records.append(record)
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(f"Failed to parse CSV file at {path}: {exc}") from exc

    return records


def save_data(
    records: List[StudentRecord],
    filepath: Union[str, Path],
    columns: Optional[List[str]] = None,
) -> Path:
    """
    Save student records to a CSV file using Python's built-in csv module.

    Args:
        records: List of student dictionaries.
        filepath: Destination CSV file path.
        columns: Optional ordered list of column headers.

    Returns:
        Path: Resolved path of the saved CSV file.
    """
    target = Path(filepath).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)

    if columns is None:
        if records:
            columns = list(records[0].keys())
        else:
            columns = list(REQUIRED_COLUMNS)

    with target.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for row in records:
            writer.writerow(row)

    return target


def display_data(records: List[StudentRecord]) -> None:
    """
    Pretty-print the full dataset in a structured terminal format.

    Args:
        records: List of dictionaries containing student records.
    """
    if not records:
        print("\n[!] The dataset is currently empty.")
        return

    print("\n" + "=" * 96)
    print(f"                      STUDENT PERFORMANCE DATASET (Total: {len(records)} Students)")
    print("=" * 96)

    candidate_cols = REQUIRED_COLUMNS + [TOTAL_COL, AVERAGE_COL, GRADE_COL]
    display_cols = [col for col in candidate_cols if col in records[0]]

    # Calculate dynamic column widths
    widths: Dict[str, int] = {}
    for col in display_cols:
        max_val_len = max((len(str(row.get(col, ""))) for row in records), default=0)
        widths[col] = max(len(col), max_val_len) + 2

    header_line = "".join(f"{col:<{widths[col]}}" for col in display_cols)
    print(header_line)
    print("-" * len(header_line))

    for row in records:
        line = "".join(f"{str(row.get(col, '')):<{widths[col]}}" for col in display_cols)
        print(line)

    print("=" * 96 + "\n")


def get_student(
    records: List[StudentRecord], student_id: Union[str, int]
) -> Optional[StudentRecord]:
    """
    Retrieve a single student's record by Student ID.

    Args:
        records: List of dictionaries containing student records.
        student_id: The ID of the student to look up (e.g., 'S101').

    Returns:
        Optional[Dict[str, Any]]: Matching student dictionary if found, None otherwise.
    """
    normalized_id = str(student_id).strip()
    for row in records:
        if str(row.get(STUDENT_ID_COL, "")).strip() == normalized_id:
            return dict(row)
    return None
