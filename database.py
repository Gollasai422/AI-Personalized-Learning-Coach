
import sqlite3
import json
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parent / "learning_coach.db"


def get_connection():
    """Create a connection to the SQLite database."""
    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db():
    """Create the database tables if they do not exist."""
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS learners (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject TEXT NOT NULL,
                goal TEXT NOT NULL,
                level TEXT NOT NULL,
                duration_days INTEGER NOT NULL,
                daily_minutes INTEGER NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS study_plans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                learner_id INTEGER NOT NULL,
                plan_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (learner_id)
                    REFERENCES learners(id)
                    ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS quiz_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                learner_id INTEGER NOT NULL,
                topic TEXT NOT NULL,
                score INTEGER NOT NULL,
                total_questions INTEGER NOT NULL,
                answers_json TEXT NOT NULL,
                feedback_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (learner_id)
                    REFERENCES learners(id)
                    ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS topic_progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                learner_id INTEGER NOT NULL,
                topic TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending',
                updated_at TEXT NOT NULL,
                UNIQUE (learner_id, topic),
                FOREIGN KEY (learner_id)
                    REFERENCES learners(id)
                    ON DELETE CASCADE
            );
        """)


def save_learner(subject, goal, level, duration_days, daily_minutes):
    """Save a learner profile and return its ID."""
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO learners
            (subject, goal, level, duration_days,
             daily_minutes, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                subject,
                goal,
                level,
                duration_days,
                daily_minutes,
                datetime.now().isoformat(timespec="seconds"),
            ),
        )
        return cursor.lastrowid


def save_study_plan(learner_id, plan):
    """Save a generated study plan as JSON."""
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO study_plans
            (learner_id, plan_json, created_at)
            VALUES (?, ?, ?)
            """,
            (
                learner_id,
                json.dumps(plan, ensure_ascii=False),
                datetime.now().isoformat(timespec="seconds"),
            ),
        )
        return cursor.lastrowid


def get_latest_plan(learner_id):
    """Return the most recently saved plan."""
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT * FROM study_plans
            WHERE learner_id = ?
            ORDER BY id DESC LIMIT 1
            """,
            (learner_id,),
        ).fetchone()

    if row is None:
        return None

    result = dict(row)
    result["plan"] = json.loads(result["plan_json"])
    return result


def save_quiz_attempt(
    learner_id, topic, score, total_questions,
    answers, feedback
):
    """Save one quiz attempt and update topic progress."""
    if total_questions <= 0:
        raise ValueError("Total questions must be positive.")

    if not 0 <= score <= total_questions:
        raise ValueError("Quiz score is outside the valid range.")

    now = datetime.now().isoformat(timespec="seconds")
    percentage = score / total_questions * 100

    if percentage < 60:
        status = "Needs Revision"
    elif percentage >= 80:
        status = "Strong"
    else:
        status = "In Progress"

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO quiz_attempts
            (learner_id, topic, score, total_questions,
             answers_json, feedback_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                learner_id,
                topic,
                score,
                total_questions,
                json.dumps(answers, ensure_ascii=False),
                json.dumps(feedback, ensure_ascii=False),
                now,
            ),
        )

        conn.execute(
            """
            INSERT INTO topic_progress
            (learner_id, topic, status, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(learner_id, topic)
            DO UPDATE SET
                status = excluded.status,
                updated_at = excluded.updated_at
            """,
            (learner_id, topic, status, now),
        )


def get_quiz_history(learner_id):
    """Return all quiz attempts, newest first."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT * FROM quiz_attempts
            WHERE learner_id = ?
            ORDER BY id DESC
            """,
            (learner_id,),
        ).fetchall()

    results = []

    for row in rows:
        item = dict(row)
        item["answers"] = json.loads(item.pop("answers_json"))
        item["feedback"] = json.loads(item.pop("feedback_json"))
        results.append(item)

    return results


def get_topic_progress(learner_id):
    """Return saved progress for each topic."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT topic, status, updated_at
            FROM topic_progress
            WHERE learner_id = ?
            ORDER BY topic
            """,
            (learner_id,),
        ).fetchall()

    return [dict(row) for row in rows]


def get_learners():
    """Return saved learner profiles, newest first."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM learners ORDER BY id DESC"
        ).fetchall()

    return [dict(row) for row in rows]
