"""API and dashboard tests for the FastAPI web application."""

from __future__ import annotations

from pathlib import Path
import sys
from unittest.mock import patch

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ai_assistant import AIInsightResult
from web.app import create_app


def _make_client(tmp_path: Path) -> TestClient:
    """Create an isolated TestClient backed by a temporary JSON file."""
    data_file = tmp_path / "students.json"
    app = create_app(data_file=data_file)
    return TestClient(app)


def test_web_dashboard_and_health(tmp_path: Path) -> None:
    """Root serves the web dashboard HTML and /api/health returns status ok."""
    client = _make_client(tmp_path)

    home = client.get("/")
    assert home.status_code == 200
    assert "Student Management System" in home.text

    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json() == {"status": "ok", "students": 0}


def test_web_student_crud_and_duplicate_rejection(tmp_path: Path) -> None:
    """Create, list, search, update, and delete students via FastAPI endpoints."""
    client = _make_client(tmp_path)

    # Create
    res = client.post(
        "/api/students",
        json={
            "name": "Arun",
            "roll_no": "stu001",
            "cgpa": 8.5,
            "subjects": ["Python", "DBMS"],
        },
    )
    assert res.status_code == 201
    assert res.json()["roll_no"] == "STU001"

    # Duplicate rejected with 409
    dup = client.post(
        "/api/students",
        json={
            "name": "Arun 2",
            "roll_no": "STU001",
            "cgpa": 9.0,
            "subjects": ["Java"],
        },
    )
    assert dup.status_code == 409

    # Fuzzy search via ?q=
    client.post(
        "/api/students",
        json={
            "name": "Aruna",
            "roll_no": "stu002",
            "cgpa": 9.1,
            "subjects": ["Python", "ML"],
        },
    )
    search = client.get("/api/students?q=arun")
    assert search.status_code == 200
    names = [item["name"] for item in search.json()["students"]]
    assert "Arun" in names
    assert "Aruna" in names

    # Update
    upd = client.put(
        "/api/students/stu001",
        json={"name": "Arun Kumar", "cgpa": 8.9, "subjects": ["Python", "DBMS", "OS"]},
    )
    assert upd.status_code == 200
    assert upd.json()["name"] == "Arun Kumar"
    assert upd.json()["cgpa"] == 8.9

    # Similar subjects
    sim = client.get("/api/students/stu001/similar")
    assert sim.status_code == 200
    assert len(sim.json()["matches"]) == 1
    assert sim.json()["matches"][0]["student"]["roll_no"] == "STU002"

    # Analytics
    analytics = client.get("/api/analytics")
    assert analytics.status_code == 200
    assert analytics.json()["summary"]["total_students"] == 2
    assert len(analytics.json()["distribution"]) == 5

    # Delete
    deleted = client.delete("/api/students/STU001")
    assert deleted.status_code == 200
    assert client.get("/api/students/STU001").status_code == 404


def test_web_ai_endpoints(tmp_path: Path) -> None:
    """AI endpoints return structured results and 404 for unknown students."""
    client = _make_client(tmp_path)
    client.post(
        "/api/students",
        json={
            "name": "Priya",
            "roll_no": "STU002",
            "cgpa": 9.2,
            "subjects": ["Java", "DBMS"],
        },
    )

    assert client.post("/api/ai/student/MISSING").status_code == 404

    mocked = AIInsightResult(success=True, content="Great progress!", model="gemini-3.5-flash-lite")
    with patch("web.app.generate_student_insights", return_value=mocked):
        res_student = client.post("/api/ai/student/stu002")
    assert res_student.status_code == 200
    assert res_student.json()["success"] is True
    assert res_student.json()["content"] == "Great progress!"

    with patch("web.app.generate_cohort_insights", return_value=mocked):
        res_cohort = client.post("/api/ai/cohort")
    assert res_cohort.status_code == 200
    assert res_cohort.json()["success"] is True
