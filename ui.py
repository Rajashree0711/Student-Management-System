"""Rich terminal UI components and input helpers."""

from __future__ import annotations

from collections.abc import Sequence

from rich import box
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table
from rich.text import Text

from ai_assistant import AIInsightResult
from analytics import SimilarSubjectMatch, SummaryStats
from models import Student

console = Console()


def show_success(message: str) -> None:
    """Print a styled success notification."""
    console.print(f"[bold green]✔ {message}[/bold green]")


def show_error(message: str) -> None:
    """Print a styled error notification."""
    console.print(f"[bold red]✖ {message}[/bold red]")


def show_warning(message: str) -> None:
    """Print a styled warning notification."""
    console.print(f"[bold yellow]⚠ {message}[/bold yellow]")


def show_info(message: str) -> None:
    """Print a styled informational message."""
    console.print(f"[cyan]ℹ {message}[/cyan]")


def cgpa_style(cgpa: float) -> str:
    """Return a Rich color style string based on CGPA performance tier."""
    if cgpa >= 9.0:
        return "bold bright_green"
    if cgpa >= 8.0:
        return "green"
    if cgpa >= 7.0:
        return "yellow"
    return "bold red"


def cgpa_badge(cgpa: float) -> str:
    """Return a short performance label matching the CGPA tier."""
    if cgpa >= 9.0:
        return "Outstanding"
    if cgpa >= 8.0:
        return "Excellent"
    if cgpa >= 7.0:
        return "Good"
    if cgpa >= 6.0:
        return "Average"
    return "Needs Focus"


def show_main_menu(student_count: int, auto_save: bool, has_unsaved: bool) -> None:
    """Display the styled main menu panel with current system status."""
    auto_save_status = "[green]ON[/green]" if auto_save else "[yellow]OFF[/yellow]"
    save_state = "[yellow]Unsaved changes[/yellow]" if has_unsaved else "[green]All saved[/green]"

    menu_lines = [
        "[bold cyan]1.[/bold cyan] Add Student",
        "[bold cyan]2.[/bold cyan] Search Student (by Roll No)",
        "[bold cyan]3.[/bold cyan] Update Student",
        "[bold cyan]4.[/bold cyan] Remove Student",
        "[bold cyan]5.[/bold cyan] View All Students",
        "[bold cyan]6.[/bold cyan] Analytics & Smart Search",
        "[bold cyan]7.[/bold cyan] AI Insights (Claude / Gemini)",
        "[bold cyan]8.[/bold cyan] Save Students Now",
        "[bold cyan]9.[/bold cyan] Toggle Auto-Save",
        "[bold cyan]0.[/bold cyan] Exit",
        "",
        f"[dim]Students:[/dim] [bold]{student_count}[/bold]   "
        f"[dim]Auto-Save:[/dim] {auto_save_status}   "
        f"[dim]Status:[/dim] {save_state}",
    ]

    panel = Panel(
        "\n".join(menu_lines),
        title="[bold white on blue] Student Management System v2 [/bold white on blue]",
        subtitle="[dim]Select an option (0-9)[/dim]",
        border_style="bright_blue",
        padding=(1, 2),
        expand=False,
    )
    console.print()
    console.print(panel)


def show_analytics_menu() -> None:
    """Display the Analytics & Smart Search submenu panel."""
    lines = [
        "[bold magenta]1.[/bold magenta] Summary Statistics",
        "[bold magenta]2.[/bold magenta] Top Performers Leaderboard",
        "[bold magenta]3.[/bold magenta] CGPA Distribution Chart",
        "[bold magenta]4.[/bold magenta] Subject Popularity Ranking",
        "[bold magenta]5.[/bold magenta] Fuzzy Name Search",
        "[bold magenta]6.[/bold magenta] Students with Similar Subjects",
        "[bold magenta]0.[/bold magenta] Back to Main Menu",
    ]
    panel = Panel(
        "\n".join(lines),
        title="[bold magenta] Analytics & Smart Search [/bold magenta]",
        border_style="magenta",
        padding=(1, 2),
        expand=False,
    )
    console.print()
    console.print(panel)


def show_ai_menu() -> None:
    """Display the AI Insights submenu panel."""
    lines = [
        "[bold green]1.[/bold green] Individual Student Insights & Study Plan",
        "[bold green]2.[/bold green] Cohort Overview & Peer Group Suggestions",
        "[bold green]0.[/bold green] Back to Main Menu",
    ]
    panel = Panel(
        "\n".join(lines),
        title="[bold green] AI Academic Insights [/bold green]",
        border_style="green",
        padding=(1, 2),
        expand=False,
    )
    console.print()
    console.print(panel)


def show_students_table(
    students: Sequence[Student],
    title: str = "All Student Records",
) -> None:
    """Render student records in a color-coded Rich table."""
    if not students:
        show_warning("No student records found.")
        return

    table = Table(title=title, box=box.ROUNDED, header_style="bold cyan", show_lines=False)
    table.add_column("#", style="dim", justify="right", width=4)
    table.add_column("Roll No", style="bold white", no_wrap=True)
    table.add_column("Name", style="white")
    table.add_column("CGPA", justify="right", no_wrap=True)
    table.add_column("Performance", no_wrap=True)
    table.add_column("Subjects", style="dim white")

    for index, student in enumerate(students, start=1):
        style = cgpa_style(student.cgpa)
        cgpa_text = Text(f"{student.cgpa:.2f}", style=style)
        tier_text = Text(cgpa_badge(student.cgpa), style=style)
        table.add_row(
            str(index),
            student.roll_no,
            student.name,
            cgpa_text,
            tier_text,
            ", ".join(student.subjects),
        )

    console.print(table)


def show_student_detail(student: Student, title: str = "Student Profile") -> None:
    """Render a single student's full details in a styled panel."""
    style = cgpa_style(student.cgpa)
    content = (
        f"[bold]Name:[/bold] {student.name}\n"
        f"[bold]Roll Number:[/bold] {student.roll_no}\n"
        f"[bold]CGPA:[/bold] [{style}]{student.cgpa:.2f} / 10 ({cgpa_badge(student.cgpa)})[/{style}]\n"
        f"[bold]Subjects:[/bold] {', '.join(student.subjects)}"
    )
    console.print(Panel(content, title=title, border_style="cyan", expand=False))


def show_summary_stats(stats: SummaryStats) -> None:
    """Display aggregate summary statistics in a styled table."""
    if stats.total_students == 0:
        show_warning("No student records available for summary statistics.")
        return

    table = Table(title="Cohort Summary Statistics", box=box.ROUNDED, show_header=False)
    table.add_column("Metric", style="bold cyan")
    table.add_column("Value", style="white")

    top_names = ", ".join(f"{s.name} ({s.roll_no})" for s in stats.top_students)
    low_names = ", ".join(f"{s.name} ({s.roll_no})" for s in stats.lowest_students)

    table.add_row("Total Students", str(stats.total_students))
    table.add_row(
        "Average CGPA",
        Text(f"{stats.average_cgpa:.2f}", style=cgpa_style(stats.average_cgpa)),
    )
    table.add_row(
        "Highest CGPA",
        Text(f"{stats.highest_cgpa:.2f} — {top_names}", style=cgpa_style(stats.highest_cgpa)),
    )
    table.add_row(
        "Lowest CGPA",
        Text(f"{stats.lowest_cgpa:.2f} — {low_names}", style=cgpa_style(stats.lowest_cgpa)),
    )
    console.print(table)


def show_leaderboard(students: Sequence[Student]) -> None:
    """Display the top performers leaderboard."""
    if not students:
        show_warning("No student records available for the leaderboard.")
        return

    table = Table(title="Top Performers Leaderboard", box=box.HEAVY_EDGE, header_style="bold yellow")
    table.add_column("Rank", justify="center", width=6)
    table.add_column("Roll No", style="bold")
    table.add_column("Name")
    table.add_column("CGPA", justify="right")
    table.add_column("Subjects", style="dim")

    medals = {1: "🥇 1", 2: "🥈 2", 3: "🥉 3"}
    for rank, student in enumerate(students, start=1):
        style = cgpa_style(student.cgpa)
        table.add_row(
            medals.get(rank, str(rank)),
            student.roll_no,
            student.name,
            Text(f"{student.cgpa:.2f}", style=style),
            ", ".join(student.subjects),
        )

    console.print(table)


def show_cgpa_distribution(distribution: list[tuple[str, int]], total: int) -> None:
    """Render an ASCII/Rich horizontal bar chart of CGPA distribution."""
    if total == 0:
        show_warning("No student records available for CGPA distribution.")
        return

    tier_colors = ["bright_green", "green", "yellow", "dark_orange", "red"]
    max_count = max((count for _, count in distribution), default=1) or 1
    bar_width = 28

    table = Table(title="CGPA Distribution Chart", box=box.ROUNDED, header_style="bold cyan")
    table.add_column("CGPA Tier", style="bold")
    table.add_column("Distribution", no_wrap=True)
    table.add_column("Count", justify="right")
    table.add_column("Share", justify="right")

    for index, (label, count) in enumerate(distribution):
        color = tier_colors[index % len(tier_colors)]
        filled = round((count / max_count) * bar_width) if count > 0 else 0
        bar = "█" * filled + "░" * (bar_width - filled)
        pct = (count / total) * 100
        table.add_row(
            label,
            Text(bar, style=color),
            str(count),
            f"{pct:.1f}%",
        )

    console.print(table)


def show_subject_popularity(ranking: list[tuple[str, int]], total_students: int) -> None:
    """Display subject enrollment counts ranked from most to least popular."""
    if not ranking:
        show_warning("No subjects found across student records.")
        return

    max_count = ranking[0][1] or 1
    bar_width = 20
    table = Table(title="Subject Popularity Ranking", box=box.ROUNDED, header_style="bold magenta")
    table.add_column("Rank", justify="right", width=5)
    table.add_column("Subject", style="bold")
    table.add_column("Enrollment", no_wrap=True)
    table.add_column("Students", justify="right")
    table.add_column("% of Cohort", justify="right")

    for rank, (subject, count) in enumerate(ranking, start=1):
        filled = round((count / max_count) * bar_width)
        bar = "█" * filled
        pct = (count / total_students) * 100 if total_students else 0.0
        table.add_row(
            str(rank),
            subject,
            Text(bar, style="magenta"),
            str(count),
            f"{pct:.1f}%",
        )

    console.print(table)


def show_fuzzy_search_results(query: str, matches: list[tuple[Student, float]]) -> None:
    """Display fuzzy name search matches with similarity scores."""
    if not matches:
        show_warning(f"No students matched '{query}'.")
        return

    table = Table(
        title=f"Fuzzy Name Search Results for '{query}'",
        box=box.ROUNDED,
        header_style="bold cyan",
    )
    table.add_column("Match", justify="right", style="cyan")
    table.add_column("Roll No", style="bold")
    table.add_column("Name")
    table.add_column("CGPA", justify="right")
    table.add_column("Subjects", style="dim")

    for student, score in matches:
        table.add_row(
            f"{score * 100:.0f}%",
            student.roll_no,
            student.name,
            Text(f"{student.cgpa:.2f}", style=cgpa_style(student.cgpa)),
            ", ".join(student.subjects),
        )

    console.print(table)


def show_similar_subjects(target: Student, matches: list[SimilarSubjectMatch]) -> None:
    """Display students who share enrolled subjects with the target student."""
    show_student_detail(target, title="Target Student")
    if not matches:
        show_warning(f"No other students share subjects with {target.name} ({target.roll_no}).")
        return

    table = Table(
        title=f"Students with Similar Subjects to {target.name}",
        box=box.ROUNDED,
        header_style="bold green",
    )
    table.add_column("Roll No", style="bold")
    table.add_column("Name")
    table.add_column("CGPA", justify="right")
    table.add_column("Similarity", justify="right", style="green")
    table.add_column("Shared Subjects", style="white")

    for match in matches:
        table.add_row(
            match.student.roll_no,
            match.student.name,
            Text(f"{match.student.cgpa:.2f}", style=cgpa_style(match.student.cgpa)),
            f"{match.similarity * 100:.0f}%",
            ", ".join(match.shared_subjects),
        )

    console.print(table)


def show_ai_insights(title: str, result: AIInsightResult) -> None:
    """Display AI-generated insights or a clear error message."""
    if not result.success:
        show_error(result.error or "Failed to generate AI insights.")
        return

    subtitle = f"[dim]Model: {result.model}[/dim]" if result.model else None
    panel_width = max(50, min(console.width, 88))
    console.print(
        Panel(
            Markdown(result.content),
            title=f"[bold green]{title}[/bold green]",
            subtitle=subtitle,
            border_style="green",
            padding=(1, 2),
            width=panel_width,
        )
    )


def prompt_non_empty(label: str, default: str | None = None) -> str:
    """Prompt until a non-empty string is entered."""
    while True:
        value = Prompt.ask(label, default=default) if default is not None else Prompt.ask(label)
        cleaned = value.strip()
        if cleaned:
            return cleaned
        show_error("Input cannot be empty.")


def prompt_cgpa(label: str = "Enter CGPA (0-10)", default: float | None = None) -> float:
    """Prompt until a valid numeric CGPA between 0 and 10 is entered."""
    while True:
        default_str = f"{default:g}" if default is not None else None
        raw = Prompt.ask(label, default=default_str) if default_str is not None else Prompt.ask(label)
        try:
            value = float(raw.strip())
        except ValueError:
            show_error("Invalid input! Please enter a numeric CGPA.")
            continue
        if 0.0 <= value <= 10.0:
            return value
        show_error("CGPA must be between 0 and 10.")


def prompt_subjects(
    label: str = "Enter subjects (comma-separated)",
    default: list[str] | None = None,
) -> list[str]:
    """Prompt until at least one valid comma-separated subject is entered."""
    while True:
        default_str = ", ".join(default) if default else None
        raw = Prompt.ask(label, default=default_str) if default_str is not None else Prompt.ask(label)
        subjects = [item.strip() for item in raw.split(",") if item.strip()]
        if subjects:
            return subjects
        show_error("At least one subject is required.")


def prompt_yes_no(question: str, default: bool = True) -> bool:
    """Ask a yes/no confirmation question."""
    return Confirm.ask(question, default=default)
