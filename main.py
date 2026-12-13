"""Entry point and interactive menu loop for the Student Management System."""

from __future__ import annotations

from rich.prompt import Prompt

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
import ui


def handle_analytics_menu(manager: StudentManager) -> None:
    """Run the Analytics & Smart Search interactive submenu."""
    while True:
        ui.show_analytics_menu()
        choice = Prompt.ask("Enter analytics choice", default="0").strip()
        students = manager.list_students()

        if choice == "1":
            stats = compute_summary_stats(students)
            ui.show_summary_stats(stats)
        elif choice == "2":
            raw_limit = Prompt.ask("How many top performers to show?", default="5").strip()
            try:
                limit = max(1, int(raw_limit))
            except ValueError:
                ui.show_error("Please enter a valid positive integer.")
                continue
            ui.show_leaderboard(get_top_performers(students, limit=limit))
        elif choice == "3":
            distribution = get_cgpa_distribution(students)
            ui.show_cgpa_distribution(distribution, total=len(students))
        elif choice == "4":
            ranking = get_subject_popularity(students)
            ui.show_subject_popularity(ranking, total_students=len(students))
        elif choice == "5":
            query = ui.prompt_non_empty("Enter student name (or partial name)")
            matches = fuzzy_search_by_name(students, query)
            ui.show_fuzzy_search_results(query, matches)
        elif choice == "6":
            roll_no = ui.prompt_non_empty("Enter target student roll number")
            target, matches = find_students_with_similar_subjects(students, roll_no)
            if target is None:
                ui.show_error(f"Student with roll number '{roll_no.strip().upper()}' not found.")
            else:
                ui.show_similar_subjects(target, matches)
        elif choice == "0":
            break
        else:
            ui.show_error("Invalid choice. Please select an option from 0 to 6.")


def handle_ai_menu(manager: StudentManager) -> None:
    """Run the Claude AI Insights interactive submenu."""
    while True:
        ui.show_ai_menu()
        choice = Prompt.ask("Enter AI choice", default="0").strip()
        students = manager.list_students()

        if choice == "1":
            roll_no = ui.prompt_non_empty("Enter student roll number")
            student = manager.search_student(roll_no)
            if student is None:
                ui.show_error(f"Student '{roll_no.strip().upper()}' not found.")
                continue

            stats = compute_summary_stats(students)
            class_avg = stats.average_cgpa if stats.total_students > 0 else None
            with ui.console.status("[bold green]Generating personalized AI insights...[/bold green]"):
                result = generate_student_insights(student, class_average=class_avg)
            ui.show_ai_insights(f"AI Insights — {student.name} ({student.roll_no})", result)
        elif choice == "2":
            with ui.console.status("[bold green]Analyzing cohort with AI...[/bold green]"):
                result = generate_cohort_insights(students)
            ui.show_ai_insights("AI Cohort Overview", result)
        elif choice == "0":
            break
        else:
            ui.show_error("Invalid choice. Please select 0, 1, or 2.")


def handle_exit(manager: StudentManager) -> bool:
    """Check for unsaved changes on exit and confirm before quitting."""
    if not manager.has_unsaved_changes:
        ui.show_info("Exiting Student Management System. Goodbye!")
        return True

    ui.show_warning("You have unsaved changes that have not been written to disk.")
    action = Prompt.ask(
        "What would you like to do?",
        choices=["save", "discard", "cancel"],
        default="save",
    )
    if action == "save":
        result = manager.save()
        if result.success:
            ui.show_success(result.message)
            ui.show_info("Exiting Student Management System. Goodbye!")
            return True
        ui.show_error(result.message)
        return not ui.prompt_yes_no("Save failed. Return to menu instead of exiting?", default=True)
    if action == "discard":
        ui.show_warning("Exiting without saving changes.")
        return True
    ui.show_info("Exit cancelled.")
    return False


def main() -> None:
    """Run the main interactive menu loop."""
    manager = StudentManager()
    warnings = manager.load()
    for warning in warnings:
        ui.show_warning(warning)
    if manager.students:
        ui.show_success(f"Loaded {len(manager.students)} student record(s) from '{manager.file_path}'.")

    while True:
        ui.show_main_menu(
            student_count=len(manager.students),
            auto_save=manager.auto_save,
            has_unsaved=manager.has_unsaved_changes,
        )
        choice = Prompt.ask("Enter your choice", default="0").strip()

        if choice == "1":
            name = ui.prompt_non_empty("Enter student name")
            roll_no = ui.prompt_non_empty("Enter roll number")
            cgpa = ui.prompt_cgpa("Enter CGPA (0-10)")
            subjects = ui.prompt_subjects("Enter subjects (comma-separated)")
            result = manager.add_student(name, roll_no, cgpa, subjects)
            if result.success:
                ui.show_success(result.message)
            else:
                ui.show_error(result.message)

        elif choice == "2":
            roll_no = ui.prompt_non_empty("Enter roll number to search")
            student = manager.search_student(roll_no)
            if student is None:
                ui.show_error(f"Student '{roll_no.strip().upper()}' not found.")
            else:
                ui.show_student_detail(student, title="Student Found")

        elif choice == "3":
            roll_no = ui.prompt_non_empty("Enter roll number to update")
            existing = manager.search_student(roll_no)
            if existing is None:
                ui.show_error(f"Student '{roll_no.strip().upper()}' not found.")
                continue

            ui.show_student_detail(existing, title="Current Record")
            name = ui.prompt_non_empty("Enter new name", default=existing.name)
            cgpa = ui.prompt_cgpa("Enter new CGPA (0-10)", default=existing.cgpa)
            subjects = ui.prompt_subjects("Enter new subjects (comma-separated)", default=existing.subjects)
            result = manager.update_student(roll_no, name, cgpa, subjects)
            if result.success:
                ui.show_success(result.message)
            else:
                ui.show_error(result.message)

        elif choice == "4":
            roll_no = ui.prompt_non_empty("Enter roll number to remove")
            existing = manager.search_student(roll_no)
            if existing is None:
                ui.show_error(f"Student '{roll_no.strip().upper()}' not found.")
                continue
            if ui.prompt_yes_no(f"Remove {existing.name} ({existing.roll_no})?", default=False):
                result = manager.remove_student(roll_no)
                if result.success:
                    ui.show_success(result.message)
                else:
                    ui.show_error(result.message)
            else:
                ui.show_info("Removal cancelled.")

        elif choice == "5":
            ui.show_students_table(manager.list_students())

        elif choice == "6":
            handle_analytics_menu(manager)

        elif choice == "7":
            handle_ai_menu(manager)

        elif choice == "8":
            result = manager.save()
            if result.success:
                ui.show_success(result.message)
            else:
                ui.show_error(result.message)

        elif choice == "9":
            manager.auto_save = not manager.auto_save
            state = "enabled" if manager.auto_save else "disabled"
            ui.show_info(f"Auto-Save is now {state}.")

        elif choice == "0":
            if handle_exit(manager):
                break

        else:
            ui.show_error("Invalid choice. Please enter a number between 0 and 9.")


if __name__ == "__main__":
    main()
