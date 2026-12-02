"""
Unit tests for Pure-Python Web Dashboard HTTP endpoints (Standard Library unittest).
"""

import json
from pathlib import Path
import shutil
import tempfile
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from app import create_server

SAMPLE_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "students.csv"


class TestWebServer(unittest.TestCase):
    """Integration tests for the built-in http.server web backend."""

    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        tmp_path = Path(self.tmp_dir.name)
        self.data_path = tmp_path / "students.csv"
        self.output_dir = tmp_path / "output"
        shutil.copy2(SAMPLE_DATA_PATH, self.data_path)

        self.server = create_server(
            host="127.0.0.1",
            port=0,
            data_path=self.data_path,
            output_dir=self.output_dir,
        )
        self.port = self.server.server_port
        self.base_url = f"http://127.0.0.1:{self.port}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.tmp_dir.cleanup()

    def _request(self, path: str, method: str = "GET", payload: dict = None):
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        headers = {"Content-Type": "application/json"} if payload is not None else {}
        req = Request(f"{self.base_url}{path}", data=data, headers=headers, method=method)
        try:
            with urlopen(req, timeout=5) as resp:
                return resp.status, dict(resp.headers), resp.read()
        except HTTPError as err:
            try:
                return err.code, dict(err.headers), err.read()
            finally:
                err.close()

    def test_index_route(self):
        status, headers, body = self._request("/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", headers.get("Content-Type", ""))
        self.assertIn(b"Student Performance Analysis System", body)

    def test_api_overview(self):
        status, headers, body = self._request("/api/overview")
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertTrue(data["success"])
        self.assertIn("statistics", data)
        self.assertIn("subject_averages", data)
        self.assertIn("students", data)
        self.assertGreaterEqual(len(data["students"]), 15)

    def test_api_student_valid(self):
        status, _, body = self._request("/api/student/S101")
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertTrue(data["success"])
        self.assertEqual(data["student"]["Name"], "Alice Johnson")
        self.assertEqual(len(data["breakdown"]), 5)

    def test_api_student_not_found(self):
        status, _, body = self._request("/api/student/S9999")
        self.assertEqual(status, 404)
        data = json.loads(body.decode("utf-8"))
        self.assertFalse(data["success"])

    def test_api_add_and_delete_student(self):
        new_student = {
            "Student_ID": "S901",
            "Name": "Test Student",
            "Math": 88,
            "Science": 92,
            "English": 84,
            "History": 79,
            "Computer_Science": 95,
        }
        status, _, body = self._request("/api/student", method="POST", payload=new_student)
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(body.decode("utf-8"))["success"])

        status, _, body = self._request("/api/student/S901")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body.decode("utf-8"))["student"]["Name"], "Test Student")

        status, _, body = self._request("/api/student/S901", method="DELETE")
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(body.decode("utf-8"))["success"])

        status, _, _ = self._request("/api/student/S901")
        self.assertEqual(status, 404)

    def test_api_export_csv(self):
        status, headers, body = self._request("/api/export")
        self.assertEqual(status, 200)
        self.assertIn("text/csv", headers.get("Content-Type", "").lower())
        self.assertIn(b"Student_ID", body)
        self.assertIn(b"Average", body)
        self.assertIn(b"Grade", body)

    def test_api_generate_and_serve_charts(self):
        status, _, body = self._request("/api/generate-charts", method="POST", payload={})
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertTrue(data["success"])

        for chart_url in data["charts"].values():
            c_status, c_headers, c_body = self._request(chart_url)
            self.assertEqual(c_status, 200)
            self.assertIn("image/svg+xml", c_headers.get("Content-Type", ""))
            self.assertIn(b"<svg", c_body)


if __name__ == "__main__":
    unittest.main(verbosity=2)
