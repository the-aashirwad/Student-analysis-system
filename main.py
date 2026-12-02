#!/usr/bin/env python3
"""
Student Performance Analysis System - Main Application Entry Point.

Provides an interactive command-line interface with a menu system for
loading student data, generating reports, statistical metrics, visualizations,
and exporting analyzed data using only Python's standard library.
"""

import sys
from pathlib import Path
from typing import Any, Dict, List

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data_loader import display_data, load_data
from src.grading import (
    assign_grades,
    get_grade_distribution,
    get_low_performers,
    get_top_performers,
    identify_weak_subjects,
)
from src.reporting import class_summary, export_report, individual_report
from src.statistics import (
    calculate_student_averages,
    calculate_student_totals,
)
from src.visualization import (
    plot_grade_distribution,
    plot_student_comparison,
    plot_subject_averages,
    plot_top_performers,
)

DATA_PATH = PROJECT_ROOT / "data" / "students.csv"
OUTPUT_DIR = PROJECT_ROOT / "output"
StudentRecord = Dict[str, Any]


def print_banner() -> None:
    """Print the main system header banner."""
    print("\n" + "=" * 40)
    print("  Student Performance Analysis System")
    print("=" * 40)


def print_menu() -> None:
    """Display the main menu options."""
    print("1. View All Students")
    print("2. View Individual Student Report")
    print("3. View Class Summary")
    print("4. View Top Performers")
    print("5. View Low Performers")
    print("6. Identify Weak Subjects")
    print("7. View Grade Distribution")
    print("8. Generate Visualizations")
    print("9. Export Report to CSV")
    print("0. Exit")
    print("=" * 40)


def _print_compact_table(records: List[StudentRecord], cols: List[str]) -> None:
    """Print a compact aligned terminal table for selected columns."""
    if not records:
        print("  (No records to display)")
        return

    available_cols = [c for c in cols if c in records[0]]
    widths = {
        col: max(len(col), max(len(str(row.get(col, ""))) for row in records)) + 2
        for col in available_cols
    }
    header = "".join(f"{col:<{widths[col]}}" for col in available_cols)
    print(header)
    print("-" * len(header))
    for row in records:
        print("".join(f"{str(row.get(col, '')):<{widths[col]}}" for col in available_cols))


def handle_view_top(records: List[StudentRecord]) -> None:
    """Handle menu option for viewing top performers."""
    prompt = input("Enter number of top performers to display [default: 5]: ").strip()
    n = 5
    if prompt:
        try:
            n = int(prompt)
            if n <= 0:
                print("[!] Please enter a positive number. Using default 5.")
                n = 5
        except ValueError:
            print("[!] Invalid integer. Using default 5.")
            n = 5

    top_list = get_top_performers(records, n=n)
    print(f"\n--- TOP {len(top_list)} ACADEMIC PERFORMERS ---")
    _print_compact_table(top_list, ["Student_ID", "Name", "Average", "Grade", "Total"])
    print()


def handle_view_low(records: List[StudentRecord]) -> None:
    """Handle menu option for viewing low performers."""
    prompt = input("Enter number of low performers to display [default: 5]: ").strip()
    n = 5
    if prompt:
        try:
            n = int(prompt)
            if n <= 0:
                print("[!] Please enter a positive number. Using default 5.")
                n = 5
        except ValueError:
            print("[!] Invalid integer. Using default 5.")
            n = 5

    low_list = get_low_performers(records, n=n)
    print(f"\n--- LOWEST {len(low_list)} PERFORMERS (NEED ATTENTION) ---")
    _print_compact_table(low_list, ["Student_ID", "Name", "Average", "Grade", "Total"])
    print()


def handle_weak_subjects(records: List[StudentRecord]) -> None:
    """Handle menu option for identifying weak subjects."""
    prompt = input("Enter benchmark score threshold [default: 60.0]: ").strip()
    threshold = 60.0
    if prompt:
        try:
            threshold = float(prompt)
        except ValueError:
            print("[!] Invalid number. Using default threshold 60.0.")
            threshold = 60.0

    weak = identify_weak_subjects(records, threshold=threshold)
    print(f"\n--- WEAK SUBJECTS (Class Average Below {threshold}%) ---")
    if not weak:
        print(f"✓ Excellent! No subjects have class averages below {threshold}%.")
    else:
        for subj, avg in weak.items():
            print(f"  • {subj:<20} : {avg:.2f}% (Deficit: {threshold - avg:.2f}%)")
    print()


def handle_grade_distribution(records: List[StudentRecord]) -> None:
    """Handle menu option for viewing grade distribution."""
    dist = get_grade_distribution(records)
    total = len(records)
    print("\n--- GRADE DISTRIBUTION BREAKDOWN ---")
    print(f"{'Grade':<8} {'Count':<8} {'Percentage':<12} {'Visual'}")
    print("-" * 42)
    for grade, count in dist.items():
        pct = (count / total * 100.0) if total > 0 else 0.0
        bar = "■" * int(count)
        print(f"{grade:<8} {count:<8} {pct:>5.1f}%       {bar}")
    print("-" * 42)
    print(f"Total Enrolled: {total} students\n")


def handle_visualizations(records: List[StudentRecord]) -> None:
    """Handle submenu for generating graphical SVG charts."""
    while True:
        print("\n--- VISUALIZATION OPTIONS ---")
        print("1. Subject Averages Bar Chart")
        print("2. Grade Distribution Chart")
        print("3. Student Comparison Chart")
        print("4. Top Performers Horizontal Bar Chart")
        print("5. Generate ALL Visualizations")
        print("0. Back to Main Menu")
        print("-" * 30)

        sub_choice = input("Select a visualization option [0-5]: ").strip()
        if sub_choice == "1":
            plot_subject_averages(records, output_dir=OUTPUT_DIR, show=True)
        elif sub_choice == "2":
            plot_grade_distribution(records, output_dir=OUTPUT_DIR, show=True)
        elif sub_choice == "3":
            prompt_ids = input("Enter student IDs separated by comma (e.g. S101, S104, S112): ").strip()
            ids = [i.strip() for i in prompt_ids.split(",") if i.strip()]
            if not ids:
                print("[!] No student IDs provided. Comparison cancelled.")
            else:
                plot_student_comparison(records, student_ids=ids, output_dir=OUTPUT_DIR, show=True)
        elif sub_choice == "4":
            prompt_n = input("Enter number of top performers to plot [default: 5]: ").strip()
            n = 5
            if prompt_n:
                try:
                    n = int(prompt_n)
                except ValueError:
                    n = 5
            plot_top_performers(records, n=n, output_dir=OUTPUT_DIR, show=True)
        elif sub_choice == "5":
            print("\nGenerating all standard visual reports...")
            plot_subject_averages(records, output_dir=OUTPUT_DIR, show=False)
            plot_grade_distribution(records, output_dir=OUTPUT_DIR, show=False)
            plot_top_performers(records, n=5, output_dir=OUTPUT_DIR, show=False)
            top_ids = [row["Student_ID"] for row in get_top_performers(records, n=3)]
            plot_student_comparison(records, student_ids=top_ids, output_dir=OUTPUT_DIR, show=False)
            print(f"[✓] All visual charts have been saved to: {OUTPUT_DIR.resolve()}\n")
            break
        elif sub_choice == "0":
            break
        else:
            print("[!] Invalid visualization option. Please try again.")


def handle_export(records: List[StudentRecord]) -> None:
    """Handle CSV export of analyzed data."""
    default_out = OUTPUT_DIR / "student_performance_report.csv"
    prompt = input(f"Enter target CSV filepath [default: {default_out}]: ").strip()
    target_path = Path(prompt) if prompt else default_out
    try:
        export_report(records, target_path)
    except Exception as exc:
        print(f"[!] Export failed: {exc}")


def main() -> None:
    """Application CLI main loop."""
    print_banner()

    # Ingest dataset
    try:
        print(f"Loading student dataset from: {DATA_PATH}...")
        records = load_data(DATA_PATH)
        records = calculate_student_totals(records)
        records = calculate_student_averages(records)
        records = assign_grades(records)
        print(f"[✓] Dataset successfully loaded ({len(records)} student records found).\n")
    except Exception as exc:
        print(f"[X] Critical Error: Unable to load dataset: {exc}")
        print("    Please check the dataset path and try again.")
        sys.exit(1)

    while True:
        print_menu()
        choice = input("Enter your choice [0-9]: ").strip()

        if choice == "1":
            display_data(records)

        elif choice == "2":
            sid = input("Enter Student ID (e.g. S101): ").strip()
            if sid:
                individual_report(records, sid)
            else:
                print("[!] Student ID cannot be empty.")

        elif choice == "3":
            class_summary(records)

        elif choice == "4":
            handle_view_top(records)

        elif choice == "5":
            handle_view_low(records)

        elif choice == "6":
            handle_weak_subjects(records)

        elif choice == "7":
            handle_grade_distribution(records)

        elif choice == "8":
            handle_visualizations(records)

        elif choice == "9":
            handle_export(records)

        elif choice == "0":
            print("\nThank you for using the Student Performance Analysis System. Goodbye!\n")
            break

        else:
            print(f"\n[!] Invalid selection '{choice}'. Please enter a digit from 0 to 9.\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user. Exiting gracefully. Goodbye!")
        sys.exit(0)
