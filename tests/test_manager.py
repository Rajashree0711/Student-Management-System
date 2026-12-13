"""Unit tests for Student Management System modules."""

from __future__ import annotations

import json
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import ai_assistant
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
from storage import load_students, save_students


def test_student_to_dict_and_from_dict_roundtrip() -> None:
    """Student serializes to dict and deserializes cleanly with normalization."""
    student = Student("  Arun  ", " stu001 ", 8.5, [" Python ", "DBMS", "python"])
    assert student.name == "Arun"
    assert student.roll_no == "STU001"
    assert student.subjects == ["Python", "DBMS"]

    data = student.to_dict()
    assert data == {
        "name": "Arun",
        "roll_no": "STU001",
        "cgpa": 8.5,
        "subjects": ["Python", "DBMS"],
    }

    restored = Student.from_dict(data)
    assert restored == student


@pytest.mark.parametrize(
    "payload",
    [
        {"name": "", "roll_no": "STU001", "cgpa": 8.0, "subjects": ["Python"]},
        {"name": "Arun", "roll_no": "   ", "cgpa": 8.0, "subjects": ["Python"]},
        {"name": "Arun", "roll_no": "STU001", "cgpa": 10.5, "subjects": ["Python"]},
        {"name": "Arun", "roll_no": "STU001", "cgpa": -0.1, "subjects": ["Python"]},
        {"name": "Arun", "roll_no": "STU001", "cgpa": True, "subjects": ["Python"]},
        {"name": "Arun", "roll_no": "STU001", "cgpa": 8.0, "subjects": []},
        {"name": "Arun", "roll_no": "STU001", "cgpa": 8.0},
    ],
)
def test_student_from_dict_rejects_invalid_data(payload: dict) -> None:
    """Invalid dictionaries raise ValueError in Student.from_dict."""
    with pytest.raises(ValueError):
        Student.from_dict(payload)


def test_manager_add_and_duplicate_prevention(tmp_path: Path) -> None:
    """Adding a student works and duplicate roll numbers are rejected."""
    data_file = tmp_path / "students.json"
    manager = StudentManager(file_path=data_file, auto_save=True)

    res1 = manager.add_student("Priya", "stu002", 9.1, ["Java", "DBMS"])
    assert res1.success is True
    assert len(manager.students) == 1
    assert manager.has_unsaved_changes is False
    assert data_file.exists()

    # Same roll number with different case and whitespace should be rejected
    res2 = manager.add_student("Another Priya", "  STU002 ", 8.0, ["Python"])
    assert res2.success is False
    assert "already exists" in res2.message.lower()
    assert len(manager.students) == 1


def test_manager_search_update_remove_normalize_roll_no(tmp_path: Path) -> None:
    """Search, update, and remove normalize roll numbers before lookup."""
    data_file = tmp_path / "students.json"
    manager = StudentManager(file_path=data_file, auto_save=False)
    manager.add_student("Kavin", "stu003", 7.8, ["Python", "Math"])

    assert manager.has_unsaved_changes is True

    found = manager.search_student("  stu003 ")
    assert found is not None
    assert found.name == "Kavin"
    assert found.roll_no == "STU003"

    upd = manager.update_student(" stu003", "Kavin Kumar", 8.4, ["Python", "DBMS"])
    assert upd.success is True
    assert manager.search_student("STU003").name == "Kavin Kumar"
    assert manager.search_student("STU003").cgpa == 8.4

    rem = manager.remove_student("stu003 ")
    assert rem.success is True
    assert manager.search_student("STU003") is None
    assert manager.students == []


def test_manager_auto_save_and_unsaved_flag(tmp_path: Path) -> None:
    """Auto-save persists changes immediately; manual mode tracks unsaved changes."""
    data_file = tmp_path / "students.json"

    manual_mgr = StudentManager(file_path=data_file, auto_save=False)
    manual_mgr.add_student("Divya", "STU004", 8.9, ["Java", "Python"])
    assert manual_mgr.has_unsaved_changes is True
    assert not data_file.exists()

    save_res = manual_mgr.save()
    assert save_res.success is True
    assert manual_mgr.has_unsaved_changes is False
    assert data_file.exists()

    reloaded = StudentManager(file_path=data_file, auto_save=True)
    reloaded.load()
    assert len(reloaded.students) == 1
    assert reloaded.students[0].name == "Divya"


def test_storage_load_skips_bad_records_and_handles_errors(tmp_path: Path) -> None:
    """load_students skips malformed/duplicate entries and handles missing/invalid JSON."""
    missing_warnings: list[str] = []
    assert load_students(tmp_path / "missing.json", warnings=missing_warnings) == []
    assert missing_warnings

    corrupt_file = tmp_path / "corrupt.json"
    corrupt_file.write_text("{not valid json", encoding="utf-8")
    corrupt_warnings: list[str] = []
    assert load_students(corrupt_file, warnings=corrupt_warnings) == []
    assert any("invalid json" in w.lower() for w in corrupt_warnings)

    mixed_file = tmp_path / "mixed.json"
    mixed_payload = [
        {"name": "Arun", "roll_no": "stu001", "cgpa": 8.5, "subjects": ["Python"]},
        {"name": "", "roll_no": "STU002", "cgpa": 9.0, "subjects": ["Java"]},
        {"name": "BadCGPA", "roll_no": "STU003", "cgpa": 14.0, "subjects": ["Java"]},
        {"name": "Arun Dup", "roll_no": "STU001", "cgpa": 7.5, "subjects": ["DBMS"]},
        "not-a-dict",
        {"name": "Anu", "roll_no": "STU006", "cgpa": 8.7, "subjects": ["Python", "DBMS"]},
    ]
    mixed_file.write_text(json.dumps(mixed_payload), encoding="utf-8")

    warnings: list[str] = []
    loaded = load_students(mixed_file, warnings=warnings)
    assert [s.roll_no for s in loaded] == ["STU001", "STU006"]
    assert len(warnings) == 4


def test_storage_save_and_load_roundtrip(tmp_path: Path) -> None:
    """save_students writes JSON that load_students reads back identically."""
    target = tmp_path / "nested" / "students.json"
    sample = [
        Student("Arun", "STU001", 8.5, ["Python", "DBMS"]),
        Student("Priya", "STU002", 9.1, ["Java", "Operating Systems"]),
    ]
    save_students(sample, target)
    warnings: list[str] = []
    loaded = load_students(target, warnings=warnings)
    assert loaded == sample
    assert warnings == []


def test_analytics_functions() -> None:
    """Analytics compute stats, rankings, distribution, fuzzy search, and subject overlap."""
    sample = [
        Student("Arun", "STU001", 8.5, ["Python", "DBMS"]),
        Student("Priya", "STU002", 9.3, ["Java", "DBMS"]),
        Student("Kavin", "STU003", 6.8, ["Python", "Mathematics"]),
        Student("Aruna", "STU004", 7.4, ["Python", "Computer Networks"]),
    ]

    stats = compute_summary_stats(sample)
    assert stats.total_students == 4
    assert stats.highest_cgpa == 9.3
    assert stats.lowest_cgpa == 6.8
    assert stats.average_cgpa == 8.0

    top = get_top_performers(sample, limit=2)
    assert [s.roll_no for s in top] == ["STU002", "STU001"]

    dist = get_cgpa_distribution(sample)
    assert sum(count for _, count in dist) == len(sample)

    popularity = dict(get_subject_popularity(sample))
    assert popularity["Python"] == 3
    assert popularity["DBMS"] == 2

    fuzzy = fuzzy_search_by_name(sample, "Arun")
    assert fuzzy[0][0].name == "Arun"
    assert any(student.name == "Aruna" for student, _ in fuzzy)

    target, similar = find_students_with_similar_subjects(sample, "stu001")
    assert target is not None
    assert target.roll_no == "STU001"
    assert len(similar) == 3
    assert {m.student.roll_no for m in similar} == {"STU002", "STU003", "STU004"}


def test_ai_assistant_missing_key(monkeypatch: pytest.MonkeyPatch) -> None:
    """Missing AI API keys return a clean error result without crashing."""
    monkeypatch.setattr(ai_assistant, "load_dotenv", lambda: False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    student = Student("Arun", "STU001", 8.5, ["Python", "DBMS"])
    result = ai_assistant.generate_student_insights(student)
    assert result.success is False
    assert result.error is not None
    assert "ANTHROPIC_API_KEY" in result.error


def test_ai_assistant_success_with_mock_client(monkeypatch: pytest.MonkeyPatch) -> None:
    """Mocked Claude response returns structured AI insights."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    mock_response = SimpleNamespace(
        content=[SimpleNamespace(type="text", text="## Summary\nStrong performance!")]
    )
    mock_client = MagicMock()
    mock_client.messages.create.return_value = mock_response

    with patch("anthropic.Anthropic", return_value=mock_client):
        student = Student("Priya", "STU002", 9.1, ["Java", "DBMS"])
        result = ai_assistant.generate_student_insights(student, class_average=8.4)

    assert result.success is True
    assert "Strong performance!" in result.content


def test_ai_assistant_handles_api_and_network_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    """Network, auth, and rate-limit errors from Anthropic SDK return friendly errors."""
    import anthropic
    import httpx

    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    student = Student("Priya", "STU002", 9.1, ["Java", "DBMS"])
    dummy_request = httpx.Request("POST", "https://api.anthropic.com/v1/messages")

    mock_client = MagicMock()
    mock_client.messages.create.side_effect = anthropic.APIConnectionError(request=dummy_request)
    with patch("anthropic.Anthropic", return_value=mock_client):
        res_conn = ai_assistant.generate_student_insights(student)
    assert res_conn.success is False
    assert "internet connection" in (res_conn.error or "").lower()

    mock_resp = httpx.Response(status_code=401, request=dummy_request)
    mock_client.messages.create.side_effect = anthropic.AuthenticationError(
        "invalid key", response=mock_resp, body=None
    )
    with patch("anthropic.Anthropic", return_value=mock_client):
        res_auth = ai_assistant.generate_student_insights(student)
    assert res_auth.success is False
    assert "authentication failed" in (res_auth.error or "").lower()

    mock_rate_resp = httpx.Response(status_code=429, request=dummy_request)
    mock_client.messages.create.side_effect = anthropic.RateLimitError(
        "rate limited", response=mock_rate_resp, body=None
    )
    with patch("anthropic.Anthropic", return_value=mock_client):
        res_rate = ai_assistant.generate_student_insights(student)
    assert res_rate.success is False
    assert "rate limit" in (res_rate.error or "").lower()


def test_ai_assistant_gemini_fallback_success_and_errors(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Gemini fallback works with GEMINI_API_KEY and handles errors safely."""
    import requests as req_lib

    monkeypatch.setattr(ai_assistant, "load_dotenv", lambda: False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setenv("GEMINI_API_KEY", "gemini-test-key")
    student = Student("Arun", "STU001", 8.5, ["Python", "DBMS"])

    ok_response = MagicMock(
        status_code=200,
        ok=True,
    )
    ok_response.json.return_value = {
        "candidates": [{"content": {"parts": [{"text": "## Gemini Summary\nGreat work!"}]}}]
    }
    with patch("ai_assistant.requests.post", return_value=ok_response):
        res_ok = ai_assistant.generate_student_insights(student, class_average=8.2)
    assert res_ok.success is True
    assert "Gemini Summary" in res_ok.content

    auth_response = MagicMock(status_code=403, ok=False)
    with patch("ai_assistant.requests.post", return_value=auth_response):
        res_auth = ai_assistant.generate_student_insights(student)
    assert res_auth.success is False
    assert "authentication failed" in (res_auth.error or "").lower()

    with patch("ai_assistant.requests.post", side_effect=req_lib.ConnectionError("offline")):
        res_net = ai_assistant.generate_student_insights(student)
    assert res_net.success is False
    assert "internet connection" in (res_net.error or "").lower()


