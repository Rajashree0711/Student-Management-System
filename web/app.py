"""FastAPI web server and REST API for the Student Management System."""

from __future__ import annotations

from collections import defaultdict, deque
import os
from pathlib import Path
import sys
import time
from typing import Any

from fastapi import FastAPI, HTTPException, Query, Request, Response, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from ai_assistant import AIInsightResult, generate_cohort_insights, generate_student_insights
from analytics import (
    compute_summary_stats,
    find_students_with_similar_subjects,
    fuzzy_search_by_name,
    get_cgpa_distribution,
    get_subject_popularity,
    get_top_performers,
)
from manager import StudentManager
from models import Student
from storage import load_students

STATIC_DIR = Path(__file__).resolve().parent / "static"
DEFAULT_WEB_DATA_FILE = ROOT_DIR / "students.json"
SAMPLE_DATA_FILE = ROOT_DIR / "students.sample.json"
AI_RATE_LIMIT_MAX_REQUESTS = 5
AI_RATE_LIMIT_WINDOW_SECONDS = 60.0


class StudentCreate(BaseModel):
    """Payload for creating a new student record."""

    name: str = Field(..., min_length=1, examples=["Arun"])
    roll_no: str = Field(..., min_length=1, examples=["STU013"])
    cgpa: float = Field(..., ge=0.0, le=10.0, examples=[8.8])
    subjects: list[str] = Field(..., min_length=1, examples=[["Python", "DBMS"]])


class StudentUpdate(BaseModel):
    """Payload for updating an existing student record."""

    name: str = Field(..., min_length=1, examples=["Arun Kumar"])
    cgpa: float = Field(..., ge=0.0, le=10.0, examples=[9.0])
    subjects: list[str] = Field(..., min_length=1, examples=[["Python", "DBMS", "ML"]])


class StudentOut(BaseModel):
    """Serialized student record returned by API endpoints."""

    name: str
    roll_no: str
    cgpa: float
    subjects: list[str]

    @classmethod
    def from_model(cls, student: Student) -> StudentOut:
        """Convert a domain Student instance into a Pydantic response model."""
        return cls(**student.to_dict())


def _is_env_truthy(var_name: str, default: bool = False) -> bool:
    raw = os.environ.get(var_name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _build_demo_student_insight(student: Student, class_avg: float | None) -> AIInsightResult:
    """Return a zero-cost sample AI study plan when running in public demo mode."""
    standing = "above" if (class_avg is not None and student.cgpa >= class_avg) else "near"
    avg_note = f" (class average: {class_avg:.2f})" if class_avg is not None else ""
    tips = "\n".join(
        f"- **{subject}:** Schedule two focused 45-minute problem-solving blocks this week."
        for subject in student.subjects
    )
    content = (
        "### 1. Performance Summary\n"
        f"{student.name} holds a CGPA of **{student.cgpa:.2f}/10**, standing {standing} the cohort benchmark{avg_note}. "
        "Consistent weekly practice across core subjects can push this trajectory higher.\n\n"
        "### 2. Subject-Specific Study Suggestions\n"
        f"{tips}\n\n"
        "### 3. Next 2-Week Action Plan\n"
        "- Complete 1 timed practice set per core subject each week.\n"
        "- Pair up with a classmate sharing overlapping subjects for peer review.\n"
        "- Summarize tricky concepts into a 1-page cheat sheet before the weekend.\n\n"
        "*Demo preview mode — run locally with `GEMINI_API_KEY` or `ANTHROPIC_API_KEY` for live AI generation.*"
    )
    return AIInsightResult(success=True, content=content, model="demo-preview")


def _build_demo_cohort_insight(students: list[Student]) -> AIInsightResult:
    """Return a zero-cost sample cohort audit when running in public demo mode."""
    stats = compute_summary_stats(students)
    top_names = ", ".join(f"{s.name} ({s.cgpa:.2f})" for s in get_top_performers(students, limit=3))
    low_names = ", ".join(f"{s.name} ({s.cgpa:.2f})" for s in stats.lowest_students) or "None"
    popularity = get_subject_popularity(students)
    top_subjects = ", ".join(f"{sub} ({cnt})" for sub, cnt in popularity[:3]) or "N/A"
    content = (
        "### 1. Cohort Overview\n"
        f"Across **{stats.total_students} scholars**, the cohort averages **{stats.average_cgpa:.2f}/10**. "
        f"Top performers include {top_names}. Most enrolled subjects: {top_subjects}.\n\n"
        "### 2. Support Priorities\n"
        f"- Offer targeted mentoring and weekly check-ins for **{low_names}** to raise foundational scores.\n"
        "- Reinforce core problem-solving workshops in the highest-enrollment subjects.\n\n"
        "### 3. Peer Study Group Ideas\n"
        "- Pair top scholars with peers in the **Needs Focus** and **Average** tiers who share 2+ subjects.\n"
        "- Use the directory's **Inspect → Peer Study Matches** view to form balanced 3-student pods.\n\n"
        "*Demo preview mode — run locally with `GEMINI_API_KEY` or `ANTHROPIC_API_KEY` for live AI generation.*"
    )
    return AIInsightResult(success=True, content=content, model="demo-preview")


def create_app(
    data_file: str | Path = DEFAULT_WEB_DATA_FILE,
    *,
    sample_file: str | Path = SAMPLE_DATA_FILE,
    seed_if_empty: bool = True,
    demo_mode: bool | None = None,
    ai_rate_limit: int = AI_RATE_LIMIT_MAX_REQUESTS,
) -> FastAPI:
    """Create and configure the FastAPI application with an isolated StudentManager."""
    app = FastAPI(
        title="Student Management System API",
        description="REST API and Web Dashboard for managing students, analytics, and AI insights.",
        version="2.0.0",
    )

    default_demo = bool(os.environ.get("RENDER") or os.environ.get("RAILWAY_ENVIRONMENT"))
    is_demo = _is_env_truthy("DEMO_MODE", default_demo) if demo_mode is None else demo_mode
    live_ai_in_demo = _is_env_truthy("DEMO_LIVE_AI", False)
    sample_path = Path(sample_file)

    manager = StudentManager(file_path=data_file, auto_save=True)
    manager.load()

    if seed_if_empty and not manager.students and sample_path.exists():
        seeded = load_students(sample_path)
        if seeded:
            manager.students = seeded
            manager.save()

    ai_buckets: dict[str, deque[float]] = defaultdict(deque)

    app.state.manager = manager
    app.state.demo_mode = is_demo

    def _require_writable() -> None:
        if is_demo:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Public demo is read-only. Clone the repo or set DEMO_MODE=false to edit records.",
            )

    def _enforce_ai_rate_limit(request: Request) -> None:
        client_host = request.client.host if request.client else "unknown"
        now = time.monotonic()
        bucket = ai_buckets[client_host]
        while bucket and now - bucket[0] > AI_RATE_LIMIT_WINDOW_SECONDS:
            bucket.popleft()
        if len(bucket) >= ai_rate_limit:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="AI request rate limit reached. Please wait a minute before trying again.",
            )
        bucket.append(now)

    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

    @app.middleware("http")
    async def disable_static_stale_cache(request: Request, call_next: Any) -> Response:
        """Prevent browsers from holding stale HTML/CSS/JS across upgrades."""
        response = await call_next(request)
        if request.url.path == "/" or request.url.path.startswith("/static/"):
            response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        return response

    @app.get("/", include_in_schema=False)
    def serve_dashboard() -> FileResponse:
        """Serve the single-page web dashboard."""
        return FileResponse(STATIC_DIR / "index.html")

    @app.get("/favicon.ico", include_in_schema=False)
    def favicon() -> Response:
        """Return empty 204 to avoid browser favicon 404 log noise."""
        return Response(status_code=204)

    @app.get("/api/health", tags=["System"])
    def health_check() -> dict[str, Any]:
        """Return service health, demo mode status, and total managed student count."""
        return {
            "status": "ok",
            "students": len(manager.students),
            "demo_mode": is_demo,
            "sample_available": sample_path.exists(),
        }

    @app.post("/api/demo/reset", tags=["System"])
    def reset_demo_data() -> dict[str, Any]:
        """Restore student records from students.sample.json."""
        _require_writable()
        if not sample_path.exists():
            raise HTTPException(status_code=404, detail="Sample data file not found.")
        sample_students = load_students(sample_path)
        manager.students = sample_students
        save_res = manager.save()
        if not save_res.success:
            raise HTTPException(status_code=500, detail=save_res.message)
        return {
            "message": f"Loaded {len(manager.students)} sample student record(s).",
            "students": len(manager.students),
        }

    @app.get("/api/students", tags=["Students"])
    def list_students(
        q: str | None = Query(default=None, description="Optional fuzzy name search query"),
    ) -> dict[str, Any]:
        """List all students or fuzzy-search by name."""
        students = manager.list_students()
        if q and q.strip():
            matches = fuzzy_search_by_name(students, q)
            return {
                "query": q.strip(),
                "students": [
                    {**student.to_dict(), "match_score": score}
                    for student, score in matches
                ],
            }
        return {
            "query": None,
            "students": [student.to_dict() for student in students],
        }

    @app.get("/api/students/{roll_no}", response_model=StudentOut, tags=["Students"])
    def get_student(roll_no: str) -> StudentOut:
        """Fetch a single student by normalized roll number."""
        student = manager.search_student(roll_no)
        if student is None:
            raise HTTPException(status_code=404, detail=f"Student '{roll_no.strip().upper()}' not found.")
        return StudentOut.from_model(student)

    @app.post(
        "/api/students",
        response_model=StudentOut,
        status_code=status.HTTP_201_CREATED,
        tags=["Students"],
    )
    def add_student(payload: StudentCreate) -> StudentOut:
        """Create a new student record."""
        _require_writable()
        result = manager.add_student(
            name=payload.name,
            roll_no=payload.roll_no,
            cgpa=payload.cgpa,
            subjects=payload.subjects,
        )
        if not result.success or result.student is None:
            code = 409 if "already exists" in result.message.lower() else 400
            raise HTTPException(status_code=code, detail=result.message)
        return StudentOut.from_model(result.student)

    @app.put("/api/students/{roll_no}", response_model=StudentOut, tags=["Students"])
    def update_student(roll_no: str, payload: StudentUpdate) -> StudentOut:
        """Update an existing student's details."""
        _require_writable()
        result = manager.update_student(
            roll_no=roll_no,
            name=payload.name,
            cgpa=payload.cgpa,
            subjects=payload.subjects,
        )
        if not result.success or result.student is None:
            code = 404 if "not found" in result.message.lower() else 400
            raise HTTPException(status_code=code, detail=result.message)
        return StudentOut.from_model(result.student)

    @app.delete("/api/students/{roll_no}", tags=["Students"])
    def delete_student(roll_no: str) -> dict[str, str]:
        """Delete a student record by roll number."""
        _require_writable()
        result = manager.remove_student(roll_no)
        if not result.success:
            raise HTTPException(status_code=404, detail=result.message)
        return {"message": result.message}

    @app.get("/api/analytics", tags=["Analytics"])
    def get_analytics(
        limit: int = Query(default=5, ge=1, le=50, description="Leaderboard size"),
    ) -> dict[str, Any]:
        """Return summary statistics, leaderboard, CGPA tiers, and subject popularity."""
        students = manager.list_students()
        stats = compute_summary_stats(students)
        leaderboard = get_top_performers(students, limit=limit)
        distribution = get_cgpa_distribution(students)
        popularity = get_subject_popularity(students)

        return {
            "summary": {
                "total_students": stats.total_students,
                "average_cgpa": stats.average_cgpa,
                "highest_cgpa": stats.highest_cgpa,
                "lowest_cgpa": stats.lowest_cgpa,
                "top_students": [s.to_dict() for s in stats.top_students],
                "lowest_students": [s.to_dict() for s in stats.lowest_students],
            },
            "leaderboard": [s.to_dict() for s in leaderboard],
            "distribution": [
                {"label": label, "count": count} for label, count in distribution
            ],
            "subject_popularity": [
                {"subject": subject, "count": count} for subject, count in popularity
            ],
        }

    @app.get("/api/students/{roll_no}/similar", tags=["Analytics"])
    def get_similar_students(roll_no: str) -> dict[str, Any]:
        """Find peers sharing enrolled subjects with the specified student."""
        students = manager.list_students()
        target, matches = find_students_with_similar_subjects(students, roll_no)
        if target is None:
            raise HTTPException(status_code=404, detail=f"Student '{roll_no.strip().upper()}' not found.")
        return {
            "target": target.to_dict(),
            "matches": [
                {
                    "student": match.student.to_dict(),
                    "shared_subjects": match.shared_subjects,
                    "similarity": match.similarity,
                }
                for match in matches
            ],
        }

    @app.post("/api/ai/student/{roll_no}", tags=["AI Insights"])
    def ai_student_insights(roll_no: str, request: Request) -> dict[str, Any]:
        """Generate AI study suggestions and performance summary for a student."""
        student = manager.search_student(roll_no)
        if student is None:
            raise HTTPException(status_code=404, detail=f"Student '{roll_no.strip().upper()}' not found.")
        _enforce_ai_rate_limit(request)

        stats = compute_summary_stats(manager.list_students())
        class_avg = stats.average_cgpa if stats.total_students > 0 else None
        if is_demo and not live_ai_in_demo:
            result = _build_demo_student_insight(student, class_avg)
        else:
            result = generate_student_insights(student, class_average=class_avg)

        return {
            "success": result.success,
            "content": result.content,
            "error": result.error,
            "model": result.model,
            "student": student.to_dict(),
            "demo_preview": is_demo and not live_ai_in_demo,
        }

    @app.post("/api/ai/cohort", tags=["AI Insights"])
    def ai_cohort_insights(request: Request) -> dict[str, Any]:
        """Generate AI cohort overview and peer study group recommendations."""
        students = manager.list_students()
        if not students:
            return {
                "success": False,
                "content": "",
                "error": "Add or load student records before generating cohort insights.",
                "model": None,
                "demo_preview": False,
            }
        _enforce_ai_rate_limit(request)

        if is_demo and not live_ai_in_demo:
            result = _build_demo_cohort_insight(students)
        else:
            result = generate_cohort_insights(students)

        return {
            "success": result.success,
            "content": result.content,
            "error": result.error,
            "model": result.model,
            "demo_preview": is_demo and not live_ai_in_demo,
        }

    return app


app = create_app()
