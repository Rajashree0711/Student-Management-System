# Student Management System v2

A modular, terminal-based **Student Management System** built in Python with a Rich CLI, built-in academic analytics, smart search, Claude & Gemini AI insights, JSON persistence, and automated pytest coverage.

---

## Screenshots

### Styled Main Menu
![Main Menu](assets/main-menu.png)

### Top Performers Leaderboard & Analytics
![Top Performers Leaderboard](assets/leaderboard.png)

### Smart Search — Students with Similar Subjects
![Similar Subjects Search](assets/similar-subjects.png)

### AI Academic Insights
![AI Insights](assets/ai-insights.png)

---

## Architecture Overview

The application follows a clean separation of concerns across dedicated modules:

```text
main.py (Menu Loop)
  ├── ui.py            ──► Rich panels, color-coded tables, charts, prompts
  ├── manager.py       ──► StudentManager CRUD, roll-number normalization, auto-save
  │     ├── models.py  ──► Student dataclass, validation, to_dict / from_dict
  │     └── storage.py ──► JSON load/save with malformed-record skipping
  ├── analytics.py     ──► Summary stats, leaderboard, CGPA tiers, fuzzy & subject search
  └── ai_assistant.py  ──► Claude & Gemini AI integration (student & cohort insights)
```

### Project Structure

```text
Student-Management-System/
├── main.py            # Entry point and interactive menu loop
├── models.py          # Student dataclass, normalization, and serialization
├── storage.py         # Fault-tolerant JSON load/save helpers
├── manager.py         # StudentManager business logic and auto-save state
├── ui.py              # Rich terminal interface (tables, panels, bar charts)
├── analytics.py       # Cohort stats, rankings, fuzzy search, subject similarity
├── ai_assistant.py    # Claude & Gemini AI integration with env-var config & error handling
├── tests/
│   ├── test_manager.py
│   └── test_web.py
├── web/
│   ├── app.py         # FastAPI REST API + Swagger /docs + dashboard server
│   └── static/        # Interactive web dashboard (HTML, CSS, JS)
├── assets/            # Terminal UI screenshots
├── students.json
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Features

### Core Student Management
- **Full CRUD Operations**: Add, search, update, remove, and view student records.
- **Roll Number Normalization**: Automatically trims and uppercases roll numbers across add, search, update, and remove.
- **Validation & Duplicate Prevention**: Enforces non-empty names/roll numbers/subjects, CGPA within `0.0–10.0`, and unique roll numbers.
- **Fault-Tolerant Persistence**: Saves to `students.json` and skips malformed or duplicate records with warnings on load.
- **Auto-Save & Unsaved-Changes Warning**: Automatically saves mutations when Auto-Save is enabled, and warns before exiting if Auto-Save is toggled off with unsaved changes.

### Polished Rich Terminal UI
- **Styled Menu Panels** with live student count, Auto-Save status, and save state indicators.
- **Color-Coded Student Table**: CGPA values and performance badges are color-coded by tier (`>= 9.0` Outstanding, `>= 8.0` Excellent, `>= 7.0` Good, `< 7.0` Needs Focus).
- **Consistent Feedback Helpers**: Dedicated success, warning, info, and error messages.

### Analytics & Smart Search
- **Summary Statistics**: Total students, average CGPA, highest CGPA, and lowest CGPA.
- **Top Performers Leaderboard**: Ranked student leaderboard with configurable limit.
- **CGPA Distribution Chart**: Terminal horizontal bar chart across five performance tiers.
- **Subject Popularity Ranking**: Case-insensitive enrollment counts and cohort percentages.
- **Fuzzy Name Search**: Approximate name matching powered by `difflib.SequenceMatcher`.
- **Students with Similar Subjects**: Finds peers sharing subjects with a target student, ranked by shared count and Jaccard similarity.

### AI Academic Insights (Claude / Gemini)
- **Per-Student Study Plan**: Generates a performance summary, subject-specific study tips, and a 2-week action plan.
- **Cohort Overview**: Summarizes class trends, support priorities, and peer study group suggestions.
- **Dual-Provider Support**: Uses `ANTHROPIC_API_KEY` (Claude) if set, or falls back to `GEMINI_API_KEY` (Google Gemini free tier).
- **Resilient Error Handling**: Gracefully handles missing API keys, offline/connection errors, authentication errors, rate limits, and API failures.

---

## Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/Rajashree0711/Student-Management-System.git
cd Student-Management-System
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure AI Insights (Optional)
Set either `ANTHROPIC_API_KEY` (Claude) or `GEMINI_API_KEY` (Google Gemini free tier) via environment variable (never commit keys to Git):

**Windows (PowerShell):**
```powershell
$env:GEMINI_API_KEY="your-gemini-api-key"
# or: $env:ANTHROPIC_API_KEY="your-anthropic-api-key"
```

**macOS / Linux:**
```bash
export GEMINI_API_KEY="your-gemini-api-key"
# or: export ANTHROPIC_API_KEY="your-anthropic-api-key"
```

Or create a local `.env` file (ignored by `.gitignore`):
```env
GEMINI_API_KEY=your-gemini-api-key
```

---

## Usage

Run the interactive CLI:
```bash
python main.py
```

### Main Menu
- `1` Add Student
- `2` Search Student (by Roll No)
- `3` Update Student
- `4` Remove Student
- `5` View All Students
- `6` Analytics & Smart Search *(opens Analytics submenu)*
- `7` AI Insights (Claude / Gemini) *(opens AI Insights submenu)*
- `8` Save Students Now
- `9` Toggle Auto-Save
- `0` Exit *(prompts if unsaved changes exist)*

### Web Dashboard & REST API (FastAPI)
Start the web server:
```bash
uvicorn web.app:app --reload
```
Then open:
- **Web Dashboard:** `http://127.0.0.1:8000`
- **Interactive API Docs (Swagger UI):** `http://127.0.0.1:8000/docs`

---

## Running Tests

Run the automated `pytest` suite:
```bash
pytest -v
```
