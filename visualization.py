"""
Visualization module for Student Performance Analysis System.

Generates crisp, publication-ready SVG charts using pure Python (zero external dependencies)
for subject averages, grade distributions, comparative student performance, and top performers.
"""

from html import escape
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import webbrowser

from src import (
    AVERAGE_COL,
    DEFAULT_SUBJECTS,
    GRADE_COL,
    NAME_COL,
    STUDENT_ID_COL,
)
from src.grading import assign_grades, get_grade_distribution, get_top_performers
from src.statistics import calculate_student_averages, calculate_subject_averages

DEFAULT_OUTPUT_DIR = Path("output")
StudentRecord = Dict[str, Any]


def _resolve_output_dir(output_dir: Optional[Union[str, Path]]) -> Path:
    """Resolve and create the target output directory if it does not exist."""
    target = Path(output_dir) if output_dir else DEFAULT_OUTPUT_DIR
    target.mkdir(parents=True, exist_ok=True)
    return target


def _safe_show(file_path: Path, show: bool) -> None:
    """Open the generated SVG chart in the user's browser if show=True."""
    if show:
        try:
            webbrowser.open_new_tab(file_path.resolve().as_uri())
        except Exception:
            pass


def _svg_header(width: int, height: int, title: str) -> List[str]:
    """Create common SVG header with clean styling."""
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }',
        '  .title { font-size: 18px; font-weight: 700; fill: #0f172a; }',
        '  .axis-label { font-size: 12px; font-weight: 600; fill: #334155; }',
        '  .tick { font-size: 11px; fill: #64748b; }',
        '  .value-label { font-size: 11px; font-weight: 700; fill: #0f172a; }',
        '  .legend-text { font-size: 11px; fill: #334155; }',
        '</style></defs>',
        f'<rect width="{width}" height="{height}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1"/>',
        f'<text x="{width // 2}" y="34" text-anchor="middle" class="title">{escape(title)}</text>',
    ]


def plot_subject_averages(
    records: List[StudentRecord],
    output_dir: Optional[Union[str, Path]] = None,
    show: bool = True,
    benchmark: float = 60.0,
) -> str:
    """
    Generate and save an SVG bar chart displaying the average score for each subject.

    Includes a benchmark reference line and numeric value annotations on bars.

    Args:
        records: List of dictionaries containing student marks.
        output_dir: Directory where the plot SVG will be saved.
        show: Whether to open the SVG in the browser.
        benchmark: Passing or target benchmark line value.

    Returns:
        str: Absolute path to the saved SVG image.
    """
    out_dir = _resolve_output_dir(output_dir)
    subj_avgs = calculate_subject_averages(records)

    subjects = list(subj_avgs.keys())
    averages = list(subj_avgs.values())

    width, height = 760, 440
    margin_left, margin_right, margin_top, margin_bottom = 70, 35, 65, 65
    chart_w = width - margin_left - margin_right
    chart_h = height - margin_top - margin_bottom

    lines = _svg_header(width, height, "Class Subject-Wise Average Performance")

    # Horizontal gridlines (0 to 100)
    for tick in range(0, 101, 20):
        y = margin_top + chart_h - (tick / 100.0) * chart_h
        lines.append(
            f'<line x1="{margin_left}" y1="{y:.1f}" x2="{width - margin_right}" y2="{y:.1f}" '
            f'stroke="#e2e8f0" stroke-width="1"/>'
        )
        lines.append(
            f'<text x="{margin_left - 10}" y="{y + 4:.1f}" text-anchor="end" class="tick">{tick}%</text>'
        )

    # Axes
    lines.append(
        f'<line x1="{margin_left}" y1="{margin_top}" x2="{margin_left}" y2="{margin_top + chart_h}" '
        f'stroke="#94a3b8" stroke-width="1.5"/>'
    )
    lines.append(
        f'<line x1="{margin_left}" y1="{margin_top + chart_h}" x2="{width - margin_right}" '
        f'y2="{margin_top + chart_h}" stroke="#94a3b8" stroke-width="1.5"/>'
    )

    # Bars
    count = max(len(subjects), 1)
    slot_w = chart_w / count
    bar_w = min(68.0, slot_w * 0.55)
    bar_colors = ["#2563eb", "#3b82f6", "#0ea5e9", "#06b6d4", "#14b8a6"]

    for i, (subj, avg) in enumerate(zip(subjects, averages)):
        x = margin_left + i * slot_w + (slot_w - bar_w) / 2
        bar_h = (max(0.0, min(100.0, avg)) / 100.0) * chart_h
        y = margin_top + chart_h - bar_h
        color = "#ef4444" if avg < benchmark else bar_colors[i % len(bar_colors)]

        lines.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" '
            f'rx="5" fill="{color}" opacity="0.92"/>'
        )
        lines.append(
            f'<text x="{x + bar_w / 2:.1f}" y="{y - 7:.1f}" text-anchor="middle" class="value-label">{avg:.1f}%</text>'
        )
        lines.append(
            f'<text x="{x + bar_w / 2:.1f}" y="{margin_top + chart_h + 22}" text-anchor="middle" class="axis-label">{escape(subj)}</text>'
        )

    # Benchmark dashed line
    bench_y = margin_top + chart_h - (max(0.0, min(100.0, benchmark)) / 100.0) * chart_h
    lines.append(
        f'<line x1="{margin_left}" y1="{bench_y:.1f}" x2="{width - margin_right}" y2="{bench_y:.1f}" '
        f'stroke="#dc2626" stroke-width="2" stroke-dasharray="6,4"/>'
    )
    lines.append(
        f'<text x="{width - margin_right - 6}" y="{bench_y - 6:.1f}" text-anchor="end" '
        f'fill="#dc2626" font-size="11" font-weight="700">Benchmark ({benchmark:.0f}%)</text>'
    )

    lines.append("</svg>")
    save_path = out_dir / "subject_averages.svg"
    save_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"[✓] Saved subject averages plot to: {save_path.resolve()}")
    _safe_show(save_path, show)
    return str(save_path.resolve())


def plot_grade_distribution(
    records: List[StudentRecord],
    output_dir: Optional[Union[str, Path]] = None,
    show: bool = True,
) -> str:
    """
    Generate and save an SVG chart of the grade distribution across the class.

    Args:
        records: List of dictionaries containing student records.
        output_dir: Directory where the plot SVG will be saved.
        show: Whether to open the SVG in the browser.

    Returns:
        str: Absolute path to the saved SVG image.
    """
    out_dir = _resolve_output_dir(output_dir)
    distribution = get_grade_distribution(records)

    grades = list(distribution.keys())
    counts = list(distribution.values())
    total = sum(counts)
    max_count = max(counts, default=1)
    y_max = max(max_count + 2, 5)

    width, height = 720, 420
    margin_left, margin_right, margin_top, margin_bottom = 65, 35, 65, 60
    chart_w = width - margin_left - margin_right
    chart_h = height - margin_top - margin_bottom

    lines = _svg_header(width, height, "Overall Student Grade Distribution")

    # Gridlines
    step = max(1, (y_max + 4) // 5)
    for val in range(0, y_max + 1, step):
        y = margin_top + chart_h - (val / y_max) * chart_h
        lines.append(
            f'<line x1="{margin_left}" y1="{y:.1f}" x2="{width - margin_right}" y2="{y:.1f}" '
            f'stroke="#e2e8f0" stroke-width="1"/>'
        )
        lines.append(
            f'<text x="{margin_left - 10}" y="{y + 4:.1f}" text-anchor="end" class="tick">{val}</text>'
        )

    # Axes
    lines.append(
        f'<line x1="{margin_left}" y1="{margin_top}" x2="{margin_left}" y2="{margin_top + chart_h}" '
        f'stroke="#94a3b8" stroke-width="1.5"/>'
    )
    lines.append(
        f'<line x1="{margin_left}" y1="{margin_top + chart_h}" x2="{width - margin_right}" '
        f'y2="{margin_top + chart_h}" stroke="#94a3b8" stroke-width="1.5"/>'
    )

    palette = ["#16a34a", "#10b981", "#06b6d4", "#3b82f6", "#eab308", "#f97316", "#ef4444"]
    slot_w = chart_w / max(len(grades), 1)
    bar_w = min(56.0, slot_w * 0.62)

    for i, (grade, count) in enumerate(zip(grades, counts)):
        x = margin_left + i * slot_w + (slot_w - bar_w) / 2
        bar_h = (count / y_max) * chart_h
        y = margin_top + chart_h - bar_h
        color = palette[i % len(palette)]
        pct = (count / total * 100.0) if total > 0 else 0.0

        lines.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" '
            f'rx="5" fill="{color}" opacity="0.92"/>'
        )
        label_txt = f"{count} ({pct:.0f}%)" if count > 0 else "0"
        lines.append(
            f'<text x="{x + bar_w / 2:.1f}" y="{y - 7:.1f}" text-anchor="middle" class="value-label">{label_txt}</text>'
        )
        lines.append(
            f'<text x="{x + bar_w / 2:.1f}" y="{margin_top + chart_h + 22}" text-anchor="middle" class="axis-label">{escape(grade)}</text>'
        )

    lines.append("</svg>")
    save_path = out_dir / "grade_distribution.svg"
    save_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"[✓] Saved grade distribution plot to: {save_path.resolve()}")
    _safe_show(save_path, show)
    return str(save_path.resolve())


def plot_student_comparison(
    records: List[StudentRecord],
    student_ids: List[Union[str, int]],
    output_dir: Optional[Union[str, Path]] = None,
    show: bool = True,
) -> Optional[str]:
    """
    Generate and save a grouped SVG bar chart comparing subject marks across selected students.

    Args:
        records: List of dictionaries containing student records.
        student_ids: List of student IDs to compare (e.g. ['S101', 'S104']).
        output_dir: Directory where the plot SVG will be saved.
        show: Whether to open the SVG in the browser.

    Returns:
        Optional[str]: Absolute path to the saved SVG image, or None if no students found.
    """
    out_dir = _resolve_output_dir(output_dir)
    clean_ids = {str(sid).strip() for sid in student_ids}
    matching = [r for r in records if str(r.get(STUDENT_ID_COL, "")).strip() in clean_ids]

    if not matching:
        print(f"[!] No matching students found for IDs: {student_ids}")
        return None

    subjects = [s for s in DEFAULT_SUBJECTS if s in matching[0]]
    num_students = len(matching)
    num_subjects = len(subjects)

    width, height = 820, 460
    margin_left, margin_right, margin_top, margin_bottom = 65, 35, 80, 65
    chart_w = width - margin_left - margin_right
    chart_h = height - margin_top - margin_bottom

    lines = _svg_header(width, height, "Comparative Student Marks by Subject")

    # Legend at top
    palette = ["#2563eb", "#f97316", "#16a34a", "#dc2626", "#7c3aed", "#0d9488"]
    legend_x = margin_left
    for idx, row in enumerate(matching):
        color = palette[idx % len(palette)]
        label = f"{row[NAME_COL]} ({row[STUDENT_ID_COL]})"
        lines.append(f'<rect x="{legend_x}" y="48" width="12" height="12" rx="2" fill="{color}"/>')
        lines.append(f'<text x="{legend_x + 17}" y="58" class="legend-text">{escape(label)}</text>')
        legend_x += max(130, len(label) * 7 + 30)

    # Gridlines
    for tick in range(0, 101, 20):
        y = margin_top + chart_h - (tick / 100.0) * chart_h
        lines.append(
            f'<line x1="{margin_left}" y1="{y:.1f}" x2="{width - margin_right}" y2="{y:.1f}" '
            f'stroke="#e2e8f0" stroke-width="1"/>'
        )
        lines.append(
            f'<text x="{margin_left - 10}" y="{y + 4:.1f}" text-anchor="end" class="tick">{tick}</text>'
        )

    # Axes
    lines.append(
        f'<line x1="{margin_left}" y1="{margin_top}" x2="{margin_left}" y2="{margin_top + chart_h}" '
        f'stroke="#94a3b8" stroke-width="1.5"/>'
    )
    lines.append(
        f'<line x1="{margin_left}" y1="{margin_top + chart_h}" x2="{width - margin_right}" '
        f'y2="{margin_top + chart_h}" stroke="#94a3b8" stroke-width="1.5"/>'
    )

    group_w = chart_w / max(num_subjects, 1)
    inner_w = group_w * 0.72
    bar_w = inner_w / max(num_students, 1)

    for s_idx, subj in enumerate(subjects):
        group_x = margin_left + s_idx * group_w + (group_w - inner_w) / 2
        for st_idx, row in enumerate(matching):
            mark = float(row[subj])
            bar_h = (max(0.0, min(100.0, mark)) / 100.0) * chart_h
            x = group_x + st_idx * bar_w
            y = margin_top + chart_h - bar_h
            color = palette[st_idx % len(palette)]

            lines.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(bar_w - 2, 4):.1f}" height="{bar_h:.1f}" '
                f'rx="3" fill="{color}" opacity="0.9"/>'
            )
            lines.append(
                f'<text x="{x + (bar_w - 2) / 2:.1f}" y="{y - 4:.1f}" text-anchor="middle" '
                f'font-size="9" font-weight="700" fill="#1e293b">{int(round(mark))}</text>'
            )

        lines.append(
            f'<text x="{margin_left + s_idx * group_w + group_w / 2:.1f}" '
            f'y="{margin_top + chart_h + 22}" text-anchor="middle" class="axis-label">{escape(subj)}</text>'
        )

    lines.append("</svg>")
    save_path = out_dir / "student_comparison.svg"
    save_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"[✓] Saved student comparison plot to: {save_path.resolve()}")
    _safe_show(save_path, show)
    return str(save_path.resolve())


def plot_top_performers(
    records: List[StudentRecord],
    n: int = 5,
    output_dir: Optional[Union[str, Path]] = None,
    show: bool = True,
) -> str:
    """
    Generate and save a horizontal SVG bar chart displaying top performers by average score.

    Args:
        records: List of dictionaries containing student records.
        n: Number of top performers to display (default 5).
        output_dir: Directory where the plot SVG will be saved.
        show: Whether to open the SVG in the browser.

    Returns:
        str: Absolute path to the saved SVG image.
    """
    out_dir = _resolve_output_dir(output_dir)

    working = [dict(r) for r in records]
    if working and AVERAGE_COL not in working[0]:
        working = calculate_student_averages(working)
    if working and GRADE_COL not in working[0]:
        working = assign_grades(working)

    top_list = get_top_performers(working, n=n)

    width, height = 760, max(320, 110 + len(top_list) * 52)
    margin_left, margin_right, margin_top, margin_bottom = 190, 115, 65, 50
    chart_w = width - margin_left - margin_right
    chart_h = height - margin_top - margin_bottom

    lines = _svg_header(width, height, f"Top {len(top_list)} Academic Performers")

    # Vertical gridlines (0 to 100%)
    for tick in range(0, 101, 20):
        x = margin_left + (tick / 100.0) * chart_w
        lines.append(
            f'<line x1="{x:.1f}" y1="{margin_top}" x2="{x:.1f}" y2="{margin_top + chart_h}" '
            f'stroke="#e2e8f0" stroke-width="1"/>'
        )
        lines.append(
            f'<text x="{x:.1f}" y="{margin_top + chart_h + 18}" text-anchor="middle" class="tick">{tick}%</text>'
        )

    bar_colors = ["#15803d", "#16a34a", "#22c55e", "#4ade80", "#86efac"]
    slot_h = chart_h / max(len(top_list), 1)
    bar_h = min(32.0, slot_h * 0.62)

    for i, row in enumerate(top_list):
        avg = float(row[AVERAGE_COL])
        grade = row[GRADE_COL]
        label = f"{row[NAME_COL]} ({row[STUDENT_ID_COL]})"
        y = margin_top + i * slot_h + (slot_h - bar_h) / 2
        bw = (max(0.0, min(100.0, avg)) / 100.0) * chart_w
        color = bar_colors[i % len(bar_colors)]

        lines.append(
            f'<text x="{margin_left - 10}" y="{y + bar_h / 2 + 4:.1f}" text-anchor="end" class="axis-label">{escape(label)}</text>'
        )
        lines.append(
            f'<rect x="{margin_left}" y="{y:.1f}" width="{bw:.1f}" height="{bar_h:.1f}" '
            f'rx="5" fill="{color}" opacity="0.92"/>'
        )
        lines.append(
            f'<text x="{margin_left + bw + 8:.1f}" y="{y + bar_h / 2 + 4:.1f}" class="value-label">'
            f'{avg:.2f}% ({escape(str(grade))})</text>'
        )

    lines.append("</svg>")
    save_path = out_dir / "top_performers.svg"
    save_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"[✓] Saved top performers plot to: {save_path.resolve()}")
    _safe_show(save_path, show)
    return str(save_path.resolve())
