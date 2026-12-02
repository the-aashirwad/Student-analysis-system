"""
Unit test suite for the Student Performance Analysis System (Standard Library unittest).

Covers:
- Phase 1: CSV data ingestion, validation, and student retrieval
- Phase 2: Student averages, totals, subject averages, and class statistics
- Phase 3: Grade assignment logic, top/low performers, and weak subject identification
- Phase 4: Reporting, CSV export, and SVG chart generation
"""

import contextlib
import csv
import io
from pathlib import Path
import tempfile
import unittest

from src.data_loader import display_data, get_student, load_data
from src.grading import (
    assign_grades,
    get_grade_distribution,
    get_low_performers,
    get_top_performers,
    identify_weak_subjects,
    score_to_grade,
)
from src.reporting import class_summary, export_report, individual_report
from src.statistics import (
    calculate_student_averages,
    calculate_student_totals,
    calculate_subject_averages,
    get_class_statistics,
)
from src.visualization import (
    plot_grade_distribution,
    plot_student_comparison,
    plot_subject_averages,
    plot_top_performers,
)

SAMPLE_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "students.csv"


class TestDataLoader(unittest.TestCase):
    """Phase 1: Data Ingestion & Validation Tests."""

    def test_load_data_valid(self):
        records = load_data(SAMPLE_DATA_PATH)
        self.assertIsInstance(records, list)
        self.assertGreaterEqual(len(records), 15)
        expected_cols = ["Student_ID", "Name", "Math", "Science", "English", "History", "Computer_Science"]
        for col in expected_cols:
            self.assertIn(col, records[0])
        self.assertIsInstance(records[0]["Math"], (int, float))

    def test_load_data_nonexistent_file(self):
        with self.assertRaises(FileNotFoundError):
            load_data("non_existent_directory/missing_data.csv")

    def test_load_data_missing_columns(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            bad_csv = Path(tmp_dir) / "bad_students.csv"
            bad_csv.write_text("Student_ID,Name,Math\nS99,John,85\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "missing required columns"):
                load_data(bad_csv)

    def test_load_data_out_of_bounds_marks(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            bad_csv = Path(tmp_dir) / "invalid_marks.csv"
            bad_csv.write_text(
                "Student_ID,Name,Math,Science,English,History,Computer_Science\n"
                "S99,John,150,85,90,75,80\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "outside the 0-100 range"):
                load_data(bad_csv)

    def test_get_student_existing(self):
        records = load_data(SAMPLE_DATA_PATH)
        student = get_student(records, "S101")
        self.assertIsNotNone(student)
        self.assertEqual(student["Name"], "Alice Johnson")
        self.assertEqual(student["Math"], 95)

    def test_get_student_non_existent(self):
        records = load_data(SAMPLE_DATA_PATH)
        self.assertIsNone(get_student(records, "S999"))

    def test_display_data_runs_without_error(self):
        records = load_data(SAMPLE_DATA_PATH)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            display_data(records)
        output = buf.getvalue()
        self.assertIn("STUDENT PERFORMANCE DATASET", output)
        self.assertIn("Alice Johnson", output)


class TestStatistics(unittest.TestCase):
    """Phase 2: Statistical Calculation Tests."""

    def test_calculate_student_averages(self):
        records = load_data(SAMPLE_DATA_PATH)
        avgs = calculate_student_averages(records)
        self.assertIn("Average", avgs[0])
        alice = next(r for r in avgs if r["Student_ID"] == "S101")
        self.assertAlmostEqual(alice["Average"], 91.60, places=2)

    def test_calculate_student_totals(self):
        records = load_data(SAMPLE_DATA_PATH)
        totals = calculate_student_totals(records)
        self.assertIn("Total", totals[0])
        alice = next(r for r in totals if r["Student_ID"] == "S101")
        self.assertEqual(alice["Total"], 458)

    def test_calculate_subject_averages(self):
        records = load_data(SAMPLE_DATA_PATH)
        subject_avgs = calculate_subject_averages(records)
        self.assertIsInstance(subject_avgs, dict)
        self.assertEqual(len(subject_avgs), 5)
        for subj in ["Math", "Science", "English", "History", "Computer_Science"]:
            self.assertIn(subj, subject_avgs)
            self.assertGreaterEqual(subject_avgs[subj], 0)
            self.assertLessEqual(subject_avgs[subj], 100)

    def test_get_class_statistics(self):
        records = load_data(SAMPLE_DATA_PATH)
        stats = get_class_statistics(records)
        for key in ["mean", "median", "std_dev", "min", "max", "total_students"]:
            self.assertIn(key, stats)
        self.assertEqual(stats["total_students"], len(records))
        self.assertLessEqual(stats["min"], stats["mean"])
        self.assertLessEqual(stats["mean"], stats["max"])


class TestGrading(unittest.TestCase):
    """Phase 3: Grading & Filtering Tests."""

    def test_score_to_grade_boundaries(self):
        cases = [
            (95.0, "A+"), (90.0, "A+"), (89.9, "A"), (80.0, "A"),
            (79.9, "B+"), (70.0, "B+"), (69.9, "B"), (60.0, "B"),
            (59.9, "C"), (50.0, "C"), (49.9, "D"), (40.0, "D"),
            (39.9, "F"), (25.0, "F"), (0.0, "F"),
        ]
        for avg, expected in cases:
            with self.subTest(avg=avg, expected=expected):
                self.assertEqual(score_to_grade(avg), expected)

    def test_assign_grades_records(self):
        records = load_data(SAMPLE_DATA_PATH)
        graded = assign_grades(records)
        self.assertIn("Grade", graded[0])
        alice = next(r for r in graded if r["Student_ID"] == "S101")
        self.assertEqual(alice["Grade"], "A+")
        michael = next(r for r in graded if r["Student_ID"] == "S113")
        self.assertEqual(michael["Grade"], "F")

    def test_get_top_performers(self):
        records = load_data(SAMPLE_DATA_PATH)
        top_5 = get_top_performers(records, n=5)
        self.assertEqual(len(top_5), 5)
        averages = [r["Average"] for r in top_5]
        self.assertEqual(averages, sorted(averages, reverse=True))
        self.assertEqual(top_5[0]["Student_ID"], "S112")

    def test_get_low_performers(self):
        records = load_data(SAMPLE_DATA_PATH)
        low_5 = get_low_performers(records, n=5)
        self.assertEqual(len(low_5), 5)
        averages = [r["Average"] for r in low_5]
        self.assertEqual(averages, sorted(averages))
        self.assertEqual(low_5[0]["Student_ID"], "S113")

    def test_identify_weak_subjects(self):
        records = load_data(SAMPLE_DATA_PATH)
        weak = identify_weak_subjects(records, threshold=60.0)
        self.assertIn("History", weak)
        self.assertLess(weak["History"], 60.0)

        weak_low = identify_weak_subjects(records, threshold=40.0)
        self.assertEqual(len(weak_low), 0)

    def test_get_grade_distribution(self):
        records = load_data(SAMPLE_DATA_PATH)
        dist = get_grade_distribution(records)
        for grade in ["A+", "A", "B+", "B", "C", "D", "F"]:
            self.assertIn(grade, dist)
        self.assertEqual(sum(dist.values()), len(records))


class TestReportingAndVisualization(unittest.TestCase):
    """Phase 4: Reporting & SVG Visualization Tests."""

    def test_individual_report(self):
        records = load_data(SAMPLE_DATA_PATH)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            found = individual_report(records, "S101")
            not_found = individual_report(records, "S9999")
        self.assertTrue(found)
        self.assertFalse(not_found)
        output = buf.getvalue()
        self.assertIn("Alice Johnson", output)
        self.assertIn("REPORT CARD", output)
        self.assertIn("A+", output)

    def test_class_summary(self):
        records = load_data(SAMPLE_DATA_PATH)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            class_summary(records)
        output = buf.getvalue()
        self.assertIn("CLASS PERFORMANCE SUMMARY REPORT", output)
        self.assertIn("OVERALL CLASS METRICS", output)
        self.assertIn("SUBJECT-WISE AVERAGE SCORES", output)
        self.assertIn("GRADE DISTRIBUTION BREAKDOWN", output)

    def test_export_report(self):
        records = load_data(SAMPLE_DATA_PATH)
        with tempfile.TemporaryDirectory() as tmp_dir:
            export_file = Path(tmp_dir) / "exported_report.csv"
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                result_path = export_report(records, export_file)
            self.assertTrue(Path(result_path).exists())

            with Path(result_path).open("r", encoding="utf-8", newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), len(records))
            self.assertIn("Total", rows[0])
            self.assertIn("Average", rows[0])
            self.assertIn("Grade", rows[0])

    def test_visualizations_create_svg_files(self):
        records = load_data(SAMPLE_DATA_PATH)
        with tempfile.TemporaryDirectory() as tmp_dir:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                subj_plot = plot_subject_averages(records, output_dir=tmp_dir, show=False)
                dist_plot = plot_grade_distribution(records, output_dir=tmp_dir, show=False)
                top_plot = plot_top_performers(records, n=5, output_dir=tmp_dir, show=False)
                comp_plot = plot_student_comparison(
                    records, student_ids=["S101", "S104"], output_dir=tmp_dir, show=False
                )

            for path_str in [subj_plot, dist_plot, top_plot, comp_plot]:
                self.assertIsNotNone(path_str)
                p = Path(path_str)
                self.assertTrue(p.exists())
                self.assertGreater(p.stat().st_size, 0)
                content = p.read_text(encoding="utf-8")
                self.assertIn("<svg", content)
                self.assertIn("</svg>", content)


if __name__ == "__main__":
    unittest.main(verbosity=2)
