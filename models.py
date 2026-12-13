"""Data models for the Student Management System."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
import math
from typing import Any


MIN_CGPA = 0.0
MAX_CGPA = 10.0


def normalize_roll_no(roll_no: str) -> str:
    """Return a trimmed, uppercase roll number."""
    return roll_no.strip().upper()


def clean_subjects(subjects: list[str]) -> list[str]:
    """Strip whitespace from subject names and drop empty entries."""
    cleaned: list[str] = []
    seen: set[str] = set()
    for subject in subjects:
        normalized = subject.strip()
        if normalized and normalized.casefold() not in seen:
            seen.add(normalized.casefold())
            cleaned.append(normalized)
    return cleaned


def validate_student_fields(
    name: str,
    roll_no: str,
    cgpa: float,
    subjects: list[str],
) -> tuple[str, str, float, list[str]]:
    """Validate and normalize raw student attributes.

    Raises:
        ValueError: If any field is missing, malformed, or out of range.
    """
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Student name cannot be empty.")
    if not isinstance(roll_no, str) or not roll_no.strip():
        raise ValueError("Roll number cannot be empty.")
    if isinstance(cgpa, bool) or not isinstance(cgpa, (int, float)):
        raise ValueError("CGPA must be a number.")

    cgpa_val = float(cgpa)
    if not math.isfinite(cgpa_val) or not (MIN_CGPA <= cgpa_val <= MAX_CGPA):
        raise ValueError(f"CGPA must be between {MIN_CGPA:g} and {MAX_CGPA:g}.")

    if not isinstance(subjects, list) or not all(isinstance(s, str) for s in subjects):
        raise ValueError("Subjects must be a list of strings.")

    cleaned_subjects = clean_subjects(subjects)
    if not cleaned_subjects:
        raise ValueError("At least one valid subject is required.")

    return name.strip(), normalize_roll_no(roll_no), cgpa_val, cleaned_subjects


@dataclass
class Student:
    """Represents a student record in the management system."""

    name: str
    roll_no: str
    cgpa: float
    subjects: list[str]

    def __post_init__(self) -> None:
        self.name, self.roll_no, self.cgpa, self.subjects = validate_student_fields(
            self.name,
            self.roll_no,
            self.cgpa,
            self.subjects,
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialize this student instance to a JSON-compatible dictionary."""
        return {
            "name": self.name,
            "roll_no": self.roll_no,
            "cgpa": self.cgpa,
            "subjects": list(self.subjects),
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Student:
        """Deserialize and validate a Student instance from a dictionary.

        Raises:
            ValueError: If required fields are missing or invalid.
        """
        if not isinstance(data, Mapping):
            raise ValueError("Student record must be a JSON object.")

        required_keys = ("name", "roll_no", "cgpa", "subjects")
        missing = [key for key in required_keys if key not in data]
        if missing:
            raise ValueError(f"Missing required field(s): {', '.join(missing)}.")

        return cls(
            name=data["name"],
            roll_no=data["roll_no"],
            cgpa=data["cgpa"],
            subjects=data["subjects"],
        )
