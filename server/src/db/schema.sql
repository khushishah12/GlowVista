-- Skin Analysis - SQLite Schema
-- Optimized for 10 users, ~500 analyses per user

PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT    NOT NULL UNIQUE,
    password_hash TEXT    NOT NULL,
    created_at    TEXT    NOT NULL DEFAULT (datetime('now')),
    updated_at    TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS analysis_history (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL,
    analysis_date   TEXT    NOT NULL,
    skin_score      REAL    NOT NULL CHECK (skin_score BETWEEN 0 AND 100),
    acne_score      REAL    NOT NULL CHECK (acne_score BETWEEN 0 AND 100),
    darkcircle_score REAL   NOT NULL CHECK (darkcircle_score BETWEEN 0 AND 100),
    skin_tone       TEXT    NOT NULL,
    image_path      TEXT    NOT NULL,
    notes           TEXT    DEFAULT '',
    created_at      TEXT    NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS reports (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id       INTEGER NOT NULL,
    analysis_id   INTEGER NOT NULL UNIQUE,
    pdf_path      TEXT    NOT NULL,
    created_at    TEXT    NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (analysis_id) REFERENCES analysis_history(id) ON DELETE CASCADE
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_analysis_user_date
    ON analysis_history(user_id, analysis_date DESC);

CREATE UNIQUE INDEX IF NOT EXISTS idx_analysis_user_day
    ON analysis_history(user_id, analysis_date);

CREATE INDEX IF NOT EXISTS idx_reports_user
    ON reports(user_id, created_at DESC);
