"""AI assistant integration (Claude & Gemini) for student performance insights."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
import os

from dotenv import load_dotenv
import requests

from models import Student

DEFAULT_CLAUDE_MODEL = "claude-sonnet-4-20250514"
DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"

API_KEY_ENV_VAR = "ANTHROPIC_API_KEY"
GEMINI_KEY_ENV_VAR = "GEMINI_API_KEY"
MODEL_ENV_VAR = "CLAUDE_MODEL"
GEMINI_MODEL_ENV_VAR = "GEMINI_MODEL"
PROVIDER_ENV_VAR = "AI_PROVIDER"

SYSTEM_PROMPT = (
    "You are an encouraging, practical academic advisor for university computer "
    "science and engineering students. Keep advice specific, concise, and grounded "
    "in the student data provided."
)


@dataclass
class AIInsightResult:
    """Structured result returned by AI assistant calls."""

    success: bool
    content: str = ""
    error: str | None = None
    model: str | None = None


def get_api_key(env_var: str = API_KEY_ENV_VAR) -> str:
    """Load environment variables from .env if present and return the requested key."""
    load_dotenv()
    return os.environ.get(env_var, "").strip()


def _resolve_provider() -> tuple[str, str] | None:
    """Determine active AI provider ('claude' or 'gemini') and its API key."""
    load_dotenv()
    preferred = os.environ.get(PROVIDER_ENV_VAR, "").strip().lower()
    claude_key = os.environ.get(API_KEY_ENV_VAR, "").strip()
    gemini_key = os.environ.get(GEMINI_KEY_ENV_VAR, "").strip()

    if preferred in {"claude", "anthropic"}:
        return ("claude", claude_key) if claude_key else None
    if preferred in {"gemini", "google"}:
        return ("gemini", gemini_key) if gemini_key else None

    if claude_key:
        return ("claude", claude_key)
    if gemini_key:
        return ("gemini", gemini_key)
    return None


def _build_student_prompt(student: Student, class_average: float | None = None) -> str:
    """Construct a focused prompt for a student's performance and study plan."""
    subjects_text = ", ".join(student.subjects)
    avg_line = (
        f"Class Average CGPA: {class_average:.2f}/10\n"
        if class_average is not None
        else ""
    )
    return (
        "Analyze this student's academic profile and provide concise, actionable feedback.\n\n"
        f"Name: {student.name}\n"
        f"Roll Number: {student.roll_no}\n"
        f"CGPA: {student.cgpa:.2f}/10\n"
        f"{avg_line}"
        f"Enrolled Subjects: {subjects_text}\n\n"
        "Respond in clean Markdown with three short sections:\n"
        "1. **Performance Summary** (2-3 sentences interpreting their CGPA and standing)\n"
        "2. **Subject-Specific Study Suggestions** (1 practical tip per enrolled subject)\n"
        "3. **Next 2-Week Action Plan** (3 concrete habits or milestones)"
    )


def _build_cohort_prompt(students: Sequence[Student]) -> str:
    """Construct a prompt summarizing the entire cohort for class-level insights."""
    lines = [
        f"- {s.name} ({s.roll_no}): CGPA {s.cgpa:.2f}, Subjects: {', '.join(s.subjects)}"
        for s in students
    ]
    roster_text = "\n".join(lines)
    return (
        "Review this cohort of students and provide concise academic advising insights.\n\n"
        f"Student Records ({len(students)} total):\n{roster_text}\n\n"
        "Respond in clean Markdown with:\n"
        "1. **Cohort Overview** (overall strengths and CGPA trends)\n"
        "2. **Support Priorities** (students or subject areas needing extra attention)\n"
        "3. **Peer Study Group Ideas** (pair/group suggestions based on shared subjects and CGPA)"
    )


def _call_claude(prompt: str, api_key: str, max_tokens: int = 700) -> AIInsightResult:
    """Send a prompt to the Claude Messages API with comprehensive error handling."""
    try:
        import anthropic
    except ImportError:
        return AIInsightResult(
            success=False,
            error="The 'anthropic' package is not installed. Run: pip install -r requirements.txt",
        )

    model_name = os.environ.get(MODEL_ENV_VAR, DEFAULT_CLAUDE_MODEL).strip() or DEFAULT_CLAUDE_MODEL

    try:
        client = anthropic.Anthropic(api_key=api_key, timeout=30.0)
        response = client.messages.create(
            model=model_name,
            max_tokens=max_tokens,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
    except anthropic.AuthenticationError:
        return AIInsightResult(
            success=False,
            error=f"Authentication failed. Please verify your {API_KEY_ENV_VAR} is valid.",
        )
    except anthropic.RateLimitError:
        return AIInsightResult(
            success=False,
            error="Claude API rate limit reached. Please wait a moment and try again.",
        )
    except (anthropic.APIConnectionError, anthropic.APITimeoutError):
        return AIInsightResult(
            success=False,
            error="Could not reach the Claude API. Check your internet connection and try again.",
        )
    except anthropic.APIStatusError as exc:
        return AIInsightResult(
            success=False,
            error=f"Claude API returned status {exc.status_code}: {exc.message}",
        )
    except anthropic.APIError as exc:
        return AIInsightResult(
            success=False,
            error=f"Claude API error: {exc}",
        )
    except Exception as exc:  # pragma: no cover - defensive fallback
        return AIInsightResult(
            success=False,
            error=f"Unexpected error while generating AI insights: {exc}",
        )

    text_blocks = [
        block.text
        for block in getattr(response, "content", [])
        if getattr(block, "type", None) == "text" and getattr(block, "text", "")
    ]
    content = "\n\n".join(text_blocks).strip()
    if not content:
        return AIInsightResult(
            success=False,
            error="Claude returned an empty response. Please try again.",
            model=model_name,
        )

    return AIInsightResult(success=True, content=content, model=model_name)


def _call_gemini(prompt: str, api_key: str, max_tokens: int = 700) -> AIInsightResult:
    """Send a prompt to the Google Gemini REST API with comprehensive error handling."""
    model_name = (
        os.environ.get(GEMINI_MODEL_ENV_VAR, DEFAULT_GEMINI_MODEL).strip()
        or DEFAULT_GEMINI_MODEL
    )
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
    payload = {
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"maxOutputTokens": max_tokens},
    }
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key,
    }

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30.0)
    except (requests.ConnectionError, requests.Timeout):
        return AIInsightResult(
            success=False,
            error="Could not reach the Gemini API. Check your internet connection and try again.",
        )
    except requests.RequestException as exc:
        return AIInsightResult(
            success=False,
            error=f"Gemini API request failed: {exc}",
        )

    if response.status_code in (401, 403):
        return AIInsightResult(
            success=False,
            error=f"Authentication failed. Please verify your {GEMINI_KEY_ENV_VAR} is valid.",
        )
    if response.status_code == 429:
        return AIInsightResult(
            success=False,
            error="Gemini API rate limit reached. Please wait a moment and try again.",
        )
    if not response.ok:
        detail = ""
        try:
            err_body = response.json().get("error", {})
            detail = err_body.get("message", "")
        except ValueError:
            detail = response.text[:200].strip()
        suffix = f": {detail}" if detail else ""
        return AIInsightResult(
            success=False,
            error=f"Gemini API returned status {response.status_code}{suffix}",
        )

    try:
        data = response.json()
    except ValueError:
        return AIInsightResult(
            success=False,
            error="Gemini API returned an invalid JSON response.",
            model=model_name,
        )

    candidates = data.get("candidates", [])
    parts = candidates[0].get("content", {}).get("parts", []) if candidates else []
    content = "\n\n".join(p.get("text", "") for p in parts if p.get("text")).strip()
    if not content:
        return AIInsightResult(
            success=False,
            error="Gemini returned an empty response. Please try again.",
            model=model_name,
        )

    return AIInsightResult(success=True, content=content, model=model_name)


def _generate_insights(prompt: str, max_tokens: int = 700) -> AIInsightResult:
    """Route an insight prompt to the configured AI provider."""
    resolved = _resolve_provider()
    if resolved is None:
        return AIInsightResult(
            success=False,
            error=(
                f"Missing AI API key. Set {API_KEY_ENV_VAR} or {GEMINI_KEY_ENV_VAR} "
                "in your environment or a local .env file before using AI Insights."
            ),
        )

    provider, api_key = resolved
    if provider == "gemini":
        return _call_gemini(prompt, api_key=api_key, max_tokens=max_tokens)
    return _call_claude(prompt, api_key=api_key, max_tokens=max_tokens)


def generate_student_insights(
    student: Student,
    class_average: float | None = None,
) -> AIInsightResult:
    """Generate a personalized performance summary and study plan for one student."""
    prompt = _build_student_prompt(student, class_average=class_average)
    return _generate_insights(prompt, max_tokens=700)


def generate_cohort_insights(students: Sequence[Student]) -> AIInsightResult:
    """Generate class-wide performance trends and peer study group suggestions."""
    if not students:
        return AIInsightResult(
            success=False,
            error="Cannot generate cohort insights because there are no student records.",
        )
    prompt = _build_cohort_prompt(students)
    return _generate_insights(prompt, max_tokens=850)
