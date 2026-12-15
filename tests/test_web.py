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
from web.app import SAMPLE_DATA_FILE, create_app


def _make_client(
    tmp_path: Path,
    *,
    seed_if_empty: bool = False,
    demo_mode: bool = False,
    ai_rate_limit: int = 5,
) -> TestClient:
    """Create an isolated TestClient backed by a temporary JSON file."""
    data_file = tmp_path / "students.json"
    app = create_app(
        data_file=data_file,
        sample_file=SAMPLE_DATA_FILE,
        seed_if_empty=seed_if_empty,
        demo_mode=demo_mode,
        ai_rate_limit=ai_rate_limit,
    )
    return TestClient(app)


def test_web_dashboard_and_health(tmp_path: Path) -> None:
    """Root serves the web dashboard HTML and /api/health returns status ok."""
    client = _make_client(tmp_path)

    home = client.get("/")
    assert home.status_code == 200
    assert "Academic Intelligence" in home.text

    assert client.get("/static/styles.css").status_code == 200
    assert client.get("/static/app.js").status_code == 200
    assert client.get("/favicon.ico").status_code == 204

    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    assert health.json()["students"] == 0
    assert health.json()["demo_mode"] is False


def test_web_seeds_sample_data_on_startup(tmp_path: Path) -> None:
    """Empty or missing data file automatically seeds from students.sample.json."""
    client = _make_client(tmp_path, seed_if_empty=True)
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["students"] == 12


def test_web_student_crud_and_duplicate_rejection(tmp_path: Path) -> None:
    """Create, list, search, update, and delete students via FastAPI endpoints."""
    client = _make_client(tmp_path)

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

    upd = client.put(
        "/api/students/stu001",
        json={"name": "Arun Kumar", "cgpa": 8.9, "subjects": ["Python", "DBMS", "OS"]},
    )
    assert upd.status_code == 200
    assert upd.json()["name"] == "Arun Kumar"
    assert upd.json()["cgpa"] == 8.9

    sim = client.get("/api/students/stu001/similar")
    assert sim.status_code == 200
    assert len(sim.json()["matches"]) == 1
    assert sim.json()["matches"][0]["student"]["roll_no"] == "STU002"

    analytics = client.get("/api/analytics")
    assert analytics.status_code == 200
    assert analytics.json()["summary"]["total_students"] == 2
    assert len(analytics.json()["distribution"]) == 5

    deleted = client.delete("/api/students/STU001")
    assert deleted.status_code == 200
    assert client.get("/api/students/STU001").status_code == 404

    reset = client.post("/api/demo/reset")
    assert reset.status_code == 200
    assert reset.json()["students"] == 12


def test_web_demo_mode_protects_writes_and_ai_credits(tmp_path: Path) -> None:
    """Public DEMO_MODE locks writes with 403 and serves preview AI responses."""
    client = _make_client(tmp_path, seed_if_empty=True, demo_mode=True)

    health = client.get("/api/health").json()
    assert health["demo_mode"] is True
    assert health["students"] == 12

    create_res = client.post(
        "/api/students",
        json={"name": "Test", "roll_no": "STU999", "cgpa": 8.0, "subjects": ["Python"]},
    )
    assert create_res.status_code == 403
    assert client.put(
        "/api/students/STU001",
        json={"name": "Edit", "cgpa": 9.0, "subjects": ["Python"]},
    ).status_code == 403
    assert client.delete("/api/students/STU001").status_code == 403

    ai_student = client.post("/api/ai/student/STU001")
    assert ai_student.status_code == 200
    assert ai_student.json()["demo_preview"] is True
    assert ai_student.json()["model"] == "demo-preview"

    ai_cohort = client.post("/api/ai/cohort")
    assert ai_cohort.status_code == 200
    assert ai_cohort.json()["demo_preview"] is True


def test_web_ai_endpoints_and_rate_limit(tmp_path: Path) -> None:
    """AI endpoints return structured results and enforce per-minute rate limits."""
    client = _make_client(tmp_path, ai_rate_limit=2)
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

    with patch("web.app.generate_cohort_insights", return_value=mocked):
        res_cohort = client.post("/api/ai/cohort")
    assert res_cohort.status_code == 200
    assert res_cohort.json()["success"] is True

    # 3rd call within the 60s window triggers 429 rate limit
    with patch("web.app.generate_cohort_insights", return_value=mocked):
        res_limited = client.post("/api/ai/cohort")
    assert res_limited.status_code == 429


def test_web_auto_enables_demo_mode_on_render(
    tmp_path: Path, monkeypatch: object
) -> None:
    """Cloud hosting env vars (e.g. RENDER=true) default DEMO_MODE to enabled."""
    monkeypatch.setenv("RENDER", "true")
    monkeypatch.delenv("DEMO_MODE", raising=False)
    app = create_app(data_file=tmp_path / "students.json", sample_file=SAMPLE_DATA_FILE)
    client = TestClient(app)
    assert client.get("/api/health").json()["demo_mode"] is True
    assert client.delete("/api/students/STU001").status_code == 403
