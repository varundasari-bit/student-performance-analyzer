# Student Progress Tracker

## Project folders

- `frontend/` — HTML, CSS, and JavaScript interface for a student's personal progress
- `backend/` — local Python HTTP server
- `api/` — JSON API and request validation
- `database/` — SQLite storage for the web app
- `data/` — CSV inputs and reports, plus the SVG chart from the optional analysis script

## Run the webpage

From the project root, start the server:

```bash
python backend/server.py
```

Open http://127.0.0.1:8000. A student can configure subjects and grade boundaries, save dated marks, and review weighted averages and personal progress. The app stores profiles and assessments in `database/student_tracker.sqlite3`.

## Optional CSV analysis

Run `python student_analysis.py` to create or update files in `data/`. The script reads `data/students.csv` and produces per-student results, class statistics, observed score/attendance combinations, and `data/class_summary.svg`. If the input file is missing, it creates a small example dataset there.
