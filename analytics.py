"""Analytics, rankings, distributions, and smart search for student records."""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from difflib import SequenceMatcher

from models import Student, normalize_roll_no


@dataclass
class SummaryStats:
    """Aggregate CGPA summary across a collection of students."""

    total_students: int
    average_cgpa: float
    highest_cgpa: float
    lowest_cgpa: float
    top_students: list[Student]
    lowest_students: list[Student]


@dataclass
class SimilarSubjectMatch:
    """Represents a student sharing enrolled subjects with a target student."""

    student: Student
    shared_subjects: list[str]
    similarity: float


def compute_summary_stats(students: Sequence[Student]) -> SummaryStats:
    """Calculate total count, average, highest, and lowest CGPA statistics."""
    if not students:
        return SummaryStats(
            total_students=0,
            average_cgpa=0.0,
            highest_cgpa=0.0,
            lowest_cgpa=0.0,
            top_students=[],
            lowest_students=[],
        )

    cgpas = [student.cgpa for student in students]
    highest = max(cgpas)
    lowest = min(cgpas)
    average = sum(cgpas) / len(cgpas)

    return SummaryStats(
        total_students=len(students),
        average_cgpa=round(average, 2),
        highest_cgpa=highest,
        lowest_cgpa=lowest,
        top_students=[s for s in students if s.cgpa == highest],
        lowest_students=[s for s in students if s.cgpa == lowest],
    )


def get_top_performers(students: Sequence[Student], limit: int = 5) -> list[Student]:
    """Return students ranked by highest CGPA, breaking ties by name and roll number."""
    if limit <= 0:
        return []
    ranked = sorted(
        students,
        key=lambda student: (-student.cgpa, student.name.casefold(), student.roll_no),
    )
    return ranked[:limit]


def get_cgpa_distribution(students: Sequence[Student]) -> list[tuple[str, int]]:
    """Group students into CGPA performance tiers for distribution charts."""
    tiers: list[tuple[str, float, float]] = [
        ("9.0 - 10.0 (Outstanding)", 9.0, 10.01),
        ("8.0 - 8.99 (Excellent)", 8.0, 9.0),
        ("7.0 - 7.99 (Good)", 7.0, 8.0),
        ("6.0 - 6.99 (Average)", 6.0, 7.0),
        ("0.0 - 5.99 (Needs Focus)", 0.0, 6.0),
    ]

    counts: list[tuple[str, int]] = []
    for label, lower, upper in tiers:
        count = sum(1 for student in students if lower <= student.cgpa < upper)
        counts.append((label, count))
    return counts


def get_subject_popularity(students: Sequence[Student]) -> list[tuple[str, int]]:
    """Rank subjects by enrollment count (case-insensitive aggregation)."""
    canonical_names: dict[str, str] = {}
    counts: Counter[str] = Counter()

    for student in students:
        seen_for_student: set[str] = set()
        for subject in student.subjects:
            key = subject.strip().casefold()
            if not key or key in seen_for_student:
                continue
            seen_for_student.add(key)
            canonical_names.setdefault(key, subject.strip())
            counts[key] += 1

    ranked = sorted(
        counts.items(),
        key=lambda item: (-item[1], canonical_names[item[0]].casefold()),
    )
    return [(canonical_names[key], count) for key, count in ranked]


def fuzzy_search_by_name(
    students: Sequence[Student],
    query: str,
    threshold: float = 0.45,
) -> list[tuple[Student, float]]:
    """Search students by fuzzy name similarity, returning (student, score) pairs."""
    cleaned_query = query.strip().casefold()
    if not cleaned_query:
        return []

    matches: list[tuple[Student, float]] = []
    for student in students:
        target = student.name.casefold()
        full_ratio = SequenceMatcher(None, cleaned_query, target).ratio()
        token_ratios = [
            SequenceMatcher(None, cleaned_query, token).ratio()
            for token in target.split()
        ]
        best_ratio = max([full_ratio, *token_ratios])

        if target == cleaned_query:
            score = 1.0
        elif target.startswith(cleaned_query):
            score = max(best_ratio, 0.92)
        elif cleaned_query in target:
            score = max(best_ratio, 0.85)
        else:
            score = best_ratio

        if score >= threshold:
            matches.append((student, round(score, 3)))

    matches.sort(key=lambda item: (-item[1], item[0].name.casefold(), item[0].roll_no))
    return matches


def find_students_with_similar_subjects(
    students: Sequence[Student],
    roll_no: str,
    min_shared: int = 1,
) -> tuple[Student | None, list[SimilarSubjectMatch]]:
    """Find students sharing subjects with the given roll number, ranked by overlap."""
    target_roll = normalize_roll_no(roll_no)
    target_student = next((s for s in students if s.roll_no == target_roll), None)
    if target_student is None:
        return None, []

    target_map = {sub.casefold(): sub for sub in target_student.subjects}
    target_keys = set(target_map)
    matches: list[SimilarSubjectMatch] = []

    for candidate in students:
        if candidate.roll_no == target_student.roll_no:
            continue
        candidate_map = {sub.casefold(): sub for sub in candidate.subjects}
        shared_keys = target_keys & set(candidate_map)
        if len(shared_keys) < min_shared:
            continue

        union_size = len(target_keys | set(candidate_map))
        jaccard = len(shared_keys) / union_size if union_size else 0.0
        shared_names = [
            target_map[key]
            for key in sorted(shared_keys, key=lambda k: target_map[k].casefold())
        ]
        matches.append(
            SimilarSubjectMatch(
                student=candidate,
                shared_subjects=shared_names,
                similarity=round(jaccard, 3),
            )
        )

    matches.sort(
        key=lambda item: (
            -len(item.shared_subjects),
            -item.similarity,
            -item.student.cgpa,
            item.student.name.casefold(),
        )
    )
    return target_student, matches
