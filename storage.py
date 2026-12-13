"""JSON persistence utilities for loading and saving student records."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Sequence

from models import Student

logger = logging.getLogger(__name__)

DEFAULT_DATA_FILE = Path("students.json")


def load_students(
    file_path: str | Path = DEFAULT_DATA_FILE,
    warnings: list[str] | None = None,
) -> list[Student]:
    """Load student records from a JSON file, skipping malformed entries.

    Args:
        file_path: Path to the JSON file storing student records.
        warnings: Optional list populated with human-readable warnings when the
            file is missing, malformed, or contains invalid records.

    Returns:
        A list of valid ``Student`` objects loaded from disk.
    """
    path = Path(file_path)
    warn_list = warnings if warnings is not None else []

    try:
        raw_text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        msg = f"No existing student file found at '{path}'. Starting fresh."
        logger.info(msg)
        warn_list.append(msg)
        return []
    except OSError as exc:
        msg = f"Could not read '{path}': {exc}"
        logger.error(msg)
        warn_list.append(msg)
        return []

    if not raw_text.strip():
        msg = f"Student file '{path}' is empty. Starting fresh."
        logger.warning(msg)
        warn_list.append(msg)
        return []

    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        msg = f"Error: '{path}' contains invalid JSON ({exc}). Starting with empty records."
        logger.error(msg)
        warn_list.append(msg)
        return []

    if not isinstance(data, list):
        msg = f"Error: '{path}' must contain a JSON array of student records."
        logger.error(msg)
        warn_list.append(msg)
        return []

    students: list[Student] = []
    seen_roll_numbers: set[str] = set()

    for index, item in enumerate(data, start=1):
        try:
            student = Student.from_dict(item)
        except (ValueError, TypeError, KeyError) as exc:
            msg = f"Skipped malformed record #{index}: {exc}"
            logger.warning(msg)
            warn_list.append(msg)
            continue

        if student.roll_no in seen_roll_numbers:
            msg = f"Skipped duplicate roll number '{student.roll_no}' at record #{index}."
            logger.warning(msg)
            warn_list.append(msg)
            continue

        seen_roll_numbers.add(student.roll_no)
        students.append(student)

    return students


def save_students(
    students: Sequence[Student],
    file_path: str | Path = DEFAULT_DATA_FILE,
) -> None:
    """Persist a sequence of Student records to a JSON file.

    Args:
        students: Sequence of ``Student`` objects to serialize.
        file_path: Destination JSON file path.

    Raises:
        OSError: If writing the file fails.
    """
    path = Path(file_path)
    if path.parent and str(path.parent) != ".":
        path.parent.mkdir(parents=True, exist_ok=True)

    payload = [student.to_dict() for student in students]
    path.write_text(json.dumps(payload, indent=4) + "\n", encoding="utf-8")
