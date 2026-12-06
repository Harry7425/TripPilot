CREATE TABLE IF NOT EXISTS trips (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    origin TEXT NOT NULL,
    region TEXT NOT NULL,
    budget REAL NOT NULL,
    days INTEGER NOT NULL,
    preferences TEXT NOT NULL,
    plan_json TEXT NOT NULL,
    travellers INTEGER NOT NULL DEFAULT 1,
    travel_style TEXT NOT NULL DEFAULT 'Budget'
);
