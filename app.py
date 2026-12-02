"""
Pure-Python Web Application for Student Performance Analysis System.

Uses Python's built-in http.server (ThreadingHTTPServer) to serve the HTML dashboard
and RESTful JSON APIs without any third-party web framework dependencies.
"""

from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
from pathlib import Path
import threading
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import unquote, urlparse
import webbrowser

from src import (
    AVERAGE_COL,
    DEFAULT_SUBJECTS,
    GRADE_SCALE,
    NAME_COL,
    REQUIRED_COLUMNS,
    STUDENT_ID_COL,
)
from src.data_loader import get_student, load_data, save_data
from src.grading import (
    assign_grades,
    get_grade_distribution,
    get_low_performers,
    get_top_performers,
    identify_weak_subjects,
)
from src.reporting import export_report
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

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "students.csv"
OUTPUT_DIR = BASE_DIR / "output"
TEMPLATE_PATH = BASE_DIR / "templates" / "index.html"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

StudentRecord = Dict[str, Any]


def get_enriched_records(data_path: Path = DATA_PATH) -> List[StudentRecord]:
    """Load raw dataset and compute Total, Average, and Grade."""
    records = load_data(data_path)
    records = calculate_student_totals(records)
    records = calculate_student_averages(records)
    records = assign_grades(records)
    return records


class StudentAppHandler(BaseHTTPRequestHandler):
    """HTTP request handler for the Student Performance Analysis dashboard and API."""

    data_path: Path = DATA_PATH
    output_dir: Path = OUTPUT_DIR
    template_path: Path = TEMPLATE_PATH

    def log_message(self, format: str, *args: Any) -> None:
        """Emit concise server logs."""
        print(f"[HTTP] {self.address_string()} - {format % args}")

    def _send_bytes(
        self,
        body: bytes,
        status: int = HTTPStatus.OK,
        content_type: str = "text/plain; charset=utf-8",
        extra_headers: Optional[Dict[str, str]] = None,
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if extra_headers:
            for key, value in extra_headers.items():
                self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, payload: Dict[str, Any], status: int = HTTPStatus.OK) -> None:
        body = json.dumps(payload).encode("utf-8")
        self._send_bytes(body, status=status, content_type="application/json; charset=utf-8")

    def _read_json_body(self) -> Dict[str, Any]:
        content_length = int(self.headers.get("Content-Length", "0"))
        if content_length <= 0:
            return {}
        raw = self.rfile.read(content_length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self) -> None:
        """Handle GET requests for HTML pages, API endpoints, and generated files."""
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/" or path == "/index.html":
            self._handle_index()
        elif path == "/api/overview":
            self._handle_overview()
        elif path.startswith("/api/student/"):
            student_id = unquote(path[len("/api/student/") :]).strip()
            self._handle_get_student(student_id)
        elif path == "/api/export":
            self._handle_export_csv()
        elif path.startswith("/output/"):
            filename = unquote(path[len("/output/") :]).strip()
            self._handle_serve_output(filename)
        else:
            self._send_json({"success": False, "error": "Not found"}, status=HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        """Handle POST requests for adding students and generating charts."""
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/student":
            self._handle_add_student()
        elif path == "/api/generate-charts":
            self._handle_generate_charts()
        else:
            self._send_json({"success": False, "error": "Not found"}, status=HTTPStatus.NOT_FOUND)

    def do_DELETE(self) -> None:
        """Handle DELETE requests for removing student records."""
        parsed = urlparse(self.path)
        path = parsed.path

        if path.startswith("/api/student/"):
            student_id = unquote(path[len("/api/student/") :]).strip()
            self._handle_delete_student(student_id)
        else:
            self._send_json({"success": False, "error": "Not found"}, status=HTTPStatus.NOT_FOUND)

    def _handle_index(self) -> None:
        if not self.template_path.exists():
            self._send_bytes(
                b"<h1>Dashboard template not found</h1>",
                status=HTTPStatus.NOT_FOUND,
                content_type="text/html; charset=utf-8",
            )
            return
        html_bytes = self.template_path.read_bytes()
        self._send_bytes(html_bytes, status=HTTPStatus.OK, content_type="text/html; charset=utf-8")

    def _handle_overview(self) -> None:
        try:
            records = get_enriched_records(self.data_path)
            stats = get_class_statistics(records)
            subj_avgs = calculate_subject_averages(records)
            grade_dist = get_grade_distribution(records)
            top_students = get_top_performers(records, n=5)
            low_students = get_low_performers(records, n=5)
            weak_map = identify_weak_subjects(records, threshold=60.0)

            weak_subjects = [
                {
                    "subject": subj,
                    "average": round(float(avg), 2),
                    "deficit": round(60.0 - float(avg), 2),
                }
                for subj, avg in weak_map.items()
            ]

            self._send_json(
                {
                    "success": True,
                    "statistics": stats,
                    "subject_averages": subj_avgs,
                    "grade_distribution": grade_dist,
                    "top_performers": top_students,
                    "low_performers": low_students,
                    "weak_subjects": weak_subjects,
                    "students": records,
                    "subjects": DEFAULT_SUBJECTS,
                    "grade_scale": GRADE_SCALE,
                }
            )
        except Exception as exc:
            self._send_json({"success": False, "error": str(exc)}, status=HTTPStatus.INTERNAL_SERVER_ERROR)

    def _handle_get_student(self, student_id: str) -> None:
        try:
            records = get_enriched_records(self.data_path)
            record = get_student(records, student_id)
            if record is None:
                self._send_json(
                    {"success": False, "error": f"Student '{student_id}' not found."},
                    status=HTTPStatus.NOT_FOUND,
                )
                return

            breakdown = []
            for subj in DEFAULT_SUBJECTS:
                mark = float(record[subj])
                breakdown.append(
                    {
                        "subject": subj,
                        "marks": mark,
                        "max_marks": 100,
                        "status": "Pass" if mark >= 40.0 else "Fail",
                    }
                )

            self._send_json(
                {
                    "success": True,
                    "student": record,
                    "breakdown": breakdown,
                    "academic_status": (
                        "PASSED" if float(record[AVERAGE_COL]) >= 40.0 else "REMEDIATION REQUIRED"
                    ),
                }
            )
        except Exception as exc:
            self._send_json({"success": False, "error": str(exc)}, status=HTTPStatus.INTERNAL_SERVER_ERROR)

    def _handle_add_student(self) -> None:
        try:
            payload = self._read_json_body()
            student_id = str(payload.get("Student_ID", "")).strip()
            name = str(payload.get("Name", "")).strip()

            if not student_id or not name:
                self._send_json(
                    {"success": False, "error": "Student ID and Name are required."},
                    status=HTTPStatus.BAD_REQUEST,
                )
                return

            records = load_data(self.data_path)
            if any(str(r[STUDENT_ID_COL]).strip().lower() == student_id.lower() for r in records):
                self._send_json(
                    {"success": False, "error": f"Student ID '{student_id}' already exists."},
                    status=HTTPStatus.BAD_REQUEST,
                )
                return

            new_row: StudentRecord = {
                STUDENT_ID_COL: student_id,
                NAME_COL: name,
            }

            for subj in DEFAULT_SUBJECTS:
                val = payload.get(subj)
                if val is None or str(val).strip() == "":
                    self._send_json(
                        {"success": False, "error": f"Marks for '{subj}' are required."},
                        status=HTTPStatus.BAD_REQUEST,
                    )
                    return
                try:
                    numeric_val = float(val)
                except (ValueError, TypeError):
                    self._send_json(
                        {"success": False, "error": f"Invalid marks for '{subj}'."},
                        status=HTTPStatus.BAD_REQUEST,
                    )
                    return

                if numeric_val < 0 or numeric_val > 100:
                    self._send_json(
                        {"success": False, "error": f"Marks for '{subj}' must be between 0 and 100."},
                        status=HTTPStatus.BAD_REQUEST,
                    )
                    return

                new_row[subj] = int(numeric_val) if numeric_val.is_integer() else round(numeric_val, 2)

            records.append(new_row)
            save_data(records, self.data_path, columns=REQUIRED_COLUMNS)
            self._send_json(
                {"success": True, "message": f"Student '{name}' ({student_id}) added successfully!"}
            )
        except Exception as exc:
            self._send_json({"success": False, "error": str(exc)}, status=HTTPStatus.INTERNAL_SERVER_ERROR)

    def _handle_delete_student(self, student_id: str) -> None:
        try:
            records = load_data(self.data_path)
            normalized_id = str(student_id).strip()
            filtered = [r for r in records if str(r[STUDENT_ID_COL]).strip() != normalized_id]

            if len(filtered) == len(records):
                self._send_json(
                    {"success": False, "error": f"Student ID '{student_id}' not found."},
                    status=HTTPStatus.NOT_FOUND,
                )
                return

            save_data(filtered, self.data_path, columns=REQUIRED_COLUMNS)
            self._send_json(
                {"success": True, "message": f"Student '{student_id}' deleted successfully."}
            )
        except Exception as exc:
            self._send_json({"success": False, "error": str(exc)}, status=HTTPStatus.INTERNAL_SERVER_ERROR)

    def _handle_export_csv(self) -> None:
        try:
            records = get_enriched_records(self.data_path)
            export_path = self.output_dir / "student_performance_report.csv"
            export_report(records, export_path)
            csv_bytes = export_path.read_bytes()
            self._send_bytes(
                csv_bytes,
                status=HTTPStatus.OK,
                content_type="text/csv; charset=utf-8",
                extra_headers={
                    "Content-Disposition": 'attachment; filename="student_performance_report.csv"'
                },
            )
        except Exception as exc:
            self._send_json({"success": False, "error": str(exc)}, status=HTTPStatus.INTERNAL_SERVER_ERROR)

    def _handle_generate_charts(self) -> None:
        try:
            records = get_enriched_records(self.data_path)
            plot_subject_averages(records, output_dir=self.output_dir, show=False)
            plot_grade_distribution(records, output_dir=self.output_dir, show=False)
            plot_top_performers(records, n=5, output_dir=self.output_dir, show=False)
            top_ids = [r[STUDENT_ID_COL] for r in get_top_performers(records, n=3)]
            plot_student_comparison(records, student_ids=top_ids, output_dir=self.output_dir, show=False)

            charts = {
                "subject_averages": "/output/subject_averages.svg",
                "grade_distribution": "/output/grade_distribution.svg",
                "top_performers": "/output/top_performers.svg",
                "student_comparison": "/output/student_comparison.svg",
            }
            self._send_json({"success": True, "charts": charts})
        except Exception as exc:
            self._send_json({"success": False, "error": str(exc)}, status=HTTPStatus.INTERNAL_SERVER_ERROR)

    def _handle_serve_output(self, filename: str) -> None:
        out_root = self.output_dir.resolve()
        target = (out_root / filename).resolve()

        # Prevent directory traversal
        if not str(target).startswith(str(out_root)) or not target.is_file():
            self._send_json({"success": False, "error": "File not found"}, status=HTTPStatus.NOT_FOUND)
            return

        mime_type, _ = mimetypes.guess_type(str(target))
        if target.suffix.lower() == ".svg":
            mime_type = "image/svg+xml"
        elif target.suffix.lower() == ".csv":
            mime_type = "text/csv; charset=utf-8"
        elif not mime_type:
            mime_type = "application/octet-stream"

        self._send_bytes(target.read_bytes(), status=HTTPStatus.OK, content_type=mime_type)


def create_server(
    host: str = "127.0.0.1",
    port: int = 5000,
    data_path: Optional[Path] = None,
    output_dir: Optional[Path] = None,
    template_path: Optional[Path] = None,
) -> ThreadingHTTPServer:
    """Create a configured ThreadingHTTPServer instance."""
    resolved_data = data_path or DATA_PATH
    resolved_output = output_dir or OUTPUT_DIR
    resolved_template = template_path or TEMPLATE_PATH
    resolved_output.mkdir(parents=True, exist_ok=True)

    class ConfiguredHandler(StudentAppHandler):
        pass

    ConfiguredHandler.data_path = resolved_data
    ConfiguredHandler.output_dir = resolved_output
    ConfiguredHandler.template_path = resolved_template

    return ThreadingHTTPServer((host, port), ConfiguredHandler)


def open_browser(url: str = "http://127.0.0.1:5000") -> None:
    """Open Chrome or default browser after server initializes."""
    webbrowser.open_new(url)


if __name__ == "__main__":
    server = create_server(host="127.0.0.1", port=5000)
    threading.Timer(1.2, open_browser).start()
    print("Serving Student Performance Analysis System at http://127.0.0.1:5000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()
