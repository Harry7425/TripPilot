import json
import sqlite3
from datetime import datetime


def initialize_db(db_path, schema_path):
    with sqlite3.connect(db_path) as connection:
        connection.executescript(schema_path.read_text(encoding="utf-8"))
        columns = {row[1] for row in connection.execute("PRAGMA table_info(trips)")}
        if "travellers" not in columns:
            connection.execute("ALTER TABLE trips ADD COLUMN travellers INTEGER NOT NULL DEFAULT 1")
        if "travel_style" not in columns:
            connection.execute("ALTER TABLE trips ADD COLUMN travel_style TEXT NOT NULL DEFAULT 'Budget'")


def save_trip(db_path, origin, region, budget, days, preferences, plan, travellers=1, travel_style="Budget"):
    with sqlite3.connect(db_path) as connection:
        cursor = connection.execute(
            "INSERT INTO trips(created_at, origin, region, budget, days, preferences, plan_json, travellers, travel_style) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (datetime.now().isoformat(timespec="seconds"), origin, region, budget, days,
             json.dumps(preferences), json.dumps(plan), int(travellers), travel_style),
        )
        return cursor.lastrowid


def load_trips(db_path, limit=50):
    with sqlite3.connect(db_path) as connection:
        connection.row_factory = sqlite3.Row
        return [dict(row) for row in connection.execute(
            "SELECT * FROM trips ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()]
