"""FastAPI web server and REST API for the Student Management System."""

from __future__ import annotations

from pathlib import Path
import sys
from typing import Any

from fastapi import FastAPI, HTTPException, Query, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from ai_assistant import generate_cohort_insights, generate_student_insights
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
from storage import DEFAULT_DATA_FILE

STATIC_DIR = Path(__file__).resolve().parent / "static"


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


def create_app(data_file: str | Path = DEFAULT_DATA_FILE) -> FastAPI:
    """Create and configure the FastAPI application with an isolated StudentManager."""
    app = FastAPI(
        title="Student Management System API",
        description="REST API and Web Dashboard for managing students, analytics, and AI insights.",
        version="2.0.0",
    )

    manager = StudentManager(file_path=data_file, auto_save=True)
    manager.load()
    app.state.manager = manager

    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

    @app.get("/", include_in_schema=False)
    def serve_dashboard() -> FileResponse:
        """Serve the single-page web dashboard."""
        return FileResponse(STATIC_DIR / "index.html")

    @app.get("/api/health", tags=["System"])
    def health_check() -> dict[str, Any]:
        """Return service health and total managed student count."""
        return {"status": "ok", "students": len(manager.students)}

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
    def ai_student_insights(roll_no: str) -> dict[str, Any]:
        """Generate AI study suggestions and performance summary for a student."""
        student = manager.search_student(roll_no)
        if student is None:
            raise HTTPException(status_code=404, detail=f"Student '{roll_no.strip().upper()}' not found.")
        stats = compute_summary_stats(manager.list_students())
        class_avg = stats.average_cgpa if stats.total_students > 0 else None
        result = generate_student_insights(student, class_average=class_avg)
        return {
            "success": result.success,
            "content": result.content,
            "error": result.error,
            "model": result.model,
            "student": student.to_dict(),
        }

    @app.post("/api/ai/cohort", tags=["AI Insights"])
    def ai_cohort_insights() -> dict[str, Any]:
        """Generate AI cohort overview and peer study group recommendations."""
        result = generate_cohort_insights(manager.list_students())
        return {
            "success": result.success,
            "content": result.content,
            "error": result.error,
            "model": result.model,
        }

    return app


app = create_app()
