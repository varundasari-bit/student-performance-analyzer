"""SQLite storage for student tracker data."""
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = Path(__file__).resolve().parent / "student_tracker.sqlite3"
DEFAULT_SETTINGS = {
    "subjects": [{"name": f"Subject {i}", "weight": 1} for i in range(1, 6)],
    "advanced": 80,
    "proficient": 70,
    "developing": 60,
    "passMark": 40,
}


def connect():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with connect() as con:
        con.executescript("""
            CREATE TABLE IF NOT EXISTS settings (id INTEGER PRIMARY KEY CHECK(id = 1), data TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS students (id TEXT PRIMARY KEY, name TEXT NOT NULL UNIQUE COLLATE NOCASE);
            CREATE TABLE IF NOT EXISTS assessments (
                id TEXT PRIMARY KEY, student_id TEXT NOT NULL REFERENCES students(id) ON DELETE CASCADE,
                assessment_date TEXT NOT NULL, subjects TEXT NOT NULL
            );
        """)
        con.execute("INSERT OR IGNORE INTO settings(id, data) VALUES(1, ?)", (json.dumps(DEFAULT_SETTINGS),))


def get_settings():
    with connect() as con:
        row = con.execute("SELECT data FROM settings WHERE id=1").fetchone()
        return json.loads(row["data"])


def save_settings(settings):
    with connect() as con:
        con.execute("UPDATE settings SET data=? WHERE id=1", (json.dumps(settings),))


def get_students():
    with connect() as con:
        students = con.execute("SELECT id, name FROM students ORDER BY name COLLATE NOCASE").fetchall()
        result = []
        for student in students:
            assessments = con.execute(
                "SELECT assessment_date, subjects FROM assessments WHERE student_id=? ORDER BY assessment_date, rowid",
                (student["id"],),
            ).fetchall()
            result.append({"id": student["id"], "name": student["name"], "assessments": [
                {"date": item["assessment_date"], "subjects": json.loads(item["subjects"])} for item in assessments
            ]})
        return result


def insert_student(student_id, name):
    with connect() as con:
        con.execute("INSERT INTO students(id, name) VALUES(?, ?)", (student_id, name))


def remove_student(student_id):
    with connect() as con:
        cursor = con.execute("DELETE FROM students WHERE id=?", (student_id,))
        return cursor.rowcount > 0


def insert_assessment(assessment_id, student_id, date, subjects):
    with connect() as con:
        con.execute("INSERT INTO assessments(id, student_id, assessment_date, subjects) VALUES(?, ?, ?, ?)",
                     (assessment_id, student_id, date, json.dumps(subjects)))


def update_student(student_id, name):
    with connect() as con:
        con.execute("UPDATE students SET name=? WHERE id=?", (name, student_id))

