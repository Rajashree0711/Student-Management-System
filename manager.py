"""Business logic for managing student records."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from models import Student, normalize_roll_no, validate_student_fields
from storage import DEFAULT_DATA_FILE, load_students, save_students


@dataclass
class OperationResult:
    """Outcome returned by StudentManager CRUD and persistence operations."""

    success: bool
    message: str
    student: Student | None = None

    def __bool__(self) -> bool:
        return self.success


class StudentManager:
    """Manages an in-memory collection of students with JSON persistence."""

    def __init__(
        self,
        file_path: str | Path = DEFAULT_DATA_FILE,
        auto_save: bool = True,
    ) -> None:
        self.file_path = Path(file_path)
        self.auto_save = auto_save
        self.students: list[Student] = []
        self.has_unsaved_changes: bool = False
        self.load_warnings: list[str] = []

    def load(self) -> list[str]:
        """Load student records from disk and reset unsaved state."""
        warnings: list[str] = []
        self.students = load_students(self.file_path, warnings=warnings)
        self.load_warnings = warnings
        self.has_unsaved_changes = False
        return warnings

    def save(self) -> OperationResult:
        """Persist current student records to disk."""
        try:
            save_students(self.students, self.file_path)
        except OSError as exc:
            return OperationResult(False, f"Failed to save records: {exc}")

        self.has_unsaved_changes = False
        return OperationResult(True, f"Saved {len(self.students)} student record(s) to '{self.file_path}'.")

    def _after_mutation(self, base_message: str) -> OperationResult:
        """Mark records dirty and auto-save if enabled."""
        self.has_unsaved_changes = True
        if self.auto_save:
            save_result = self.save()
            if not save_result.success:
                return OperationResult(
                    True,
                    f"{base_message} (Warning: auto-save failed: {save_result.message})",
                )
            return OperationResult(True, f"{base_message} Auto-saved.")
        return OperationResult(True, base_message)

    def add_student(
        self,
        name: str,
        roll_no: str,
        cgpa: float,
        subjects: list[str],
    ) -> OperationResult:
        """Validate and add a new student if the roll number is unique."""
        try:
            clean_name, norm_roll, clean_cgpa, clean_subs = validate_student_fields(
                name, roll_no, cgpa, subjects
            )
        except ValueError as exc:
            return OperationResult(False, str(exc))

        if self.search_student(norm_roll) is not None:
            return OperationResult(False, f"Student with roll number '{norm_roll}' already exists.")

        student = Student(
            name=clean_name,
            roll_no=norm_roll,
            cgpa=clean_cgpa,
            subjects=clean_subs,
        )
        self.students.append(student)
        result = self._after_mutation(f"Student '{student.name}' ({student.roll_no}) added successfully.")
        result.student = student
        return result

    def search_student(self, roll_no: str) -> Student | None:
        """Find a student by normalized roll number."""
        if not isinstance(roll_no, str) or not roll_no.strip():
            return None
        target = normalize_roll_no(roll_no)
        for student in self.students:
            if student.roll_no == target:
                return student
        return None

    def update_student(
        self,
        roll_no: str,
        name: str,
        cgpa: float,
        subjects: list[str],
    ) -> OperationResult:
        """Update an existing student's name, CGPA, and subjects."""
        if not isinstance(roll_no, str) or not roll_no.strip():
            return OperationResult(False, "Roll number cannot be empty.")

        norm_roll = normalize_roll_no(roll_no)
        student = self.search_student(norm_roll)
        if student is None:
            return OperationResult(False, f"Student '{norm_roll}' not found.")

        try:
            clean_name, _, clean_cgpa, clean_subs = validate_student_fields(
                name, norm_roll, cgpa, subjects
            )
        except ValueError as exc:
            return OperationResult(False, str(exc))

        student.name = clean_name
        student.cgpa = clean_cgpa
        student.subjects = clean_subs

        result = self._after_mutation(f"Student '{student.roll_no}' updated successfully.")
        result.student = student
        return result

    def remove_student(self, roll_no: str) -> OperationResult:
        """Remove a student by normalized roll number."""
        if not isinstance(roll_no, str) or not roll_no.strip():
            return OperationResult(False, "Roll number cannot be empty.")

        norm_roll = normalize_roll_no(roll_no)
        student = self.search_student(norm_roll)
        if student is None:
            return OperationResult(False, f"Student '{norm_roll}' not found.")

        self.students.remove(student)
        result = self._after_mutation(f"Student '{student.name}' ({student.roll_no}) removed successfully.")
        result.student = student
        return result

    def list_students(self) -> list[Student]:
        """Return a shallow copy of all managed student records."""
        return list(self.students)
