"""FR10 persistence layer (SQLite in local dev, Supabase/PostgreSQL via DIAGNOGEN_DATABASE_URL in production)."""
from __future__ import annotations
import os
import sqlite3
import threading
from contextlib import contextmanager
from app.config import DB_PATH

DATABASE_URL = os.getenv("DIAGNOGEN_DATABASE_URL", "").strip()

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
  user_id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT UNIQUE NOT NULL, full_name TEXT NOT NULL,
  password_hash TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'user' CHECK(role IN ('user','admin')),
  created_at TEXT NOT NULL DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS predictions(
  prediction_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
  input_text TEXT, symptoms_json TEXT NOT NULL, top_disease TEXT NOT NULL, confidence REAL NOT NULL,
  triage_level TEXT NOT NULL, result_json TEXT NOT NULL, model_version TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now')));
CREATE INDEX IF NOT EXISTS idx_pred_user_time ON predictions(user_id, created_at DESC);
CREATE TABLE IF NOT EXISTS model_registry(
  version TEXT PRIMARY KEY, algorithm TEXT NOT NULL, cv_accuracy REAL, metrics_json TEXT,
  is_active INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS audit_log(
  log_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, action TEXT NOT NULL, detail TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')));
"""

PG_SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
  user_id BIGSERIAL PRIMARY KEY, email TEXT UNIQUE NOT NULL, full_name TEXT NOT NULL,
  password_hash TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'user' CHECK(role IN ('user','admin')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW());
CREATE TABLE IF NOT EXISTS predictions(
  prediction_id BIGSERIAL PRIMARY KEY, user_id BIGINT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
  input_text TEXT, symptoms_json TEXT NOT NULL, top_disease TEXT NOT NULL, confidence DOUBLE PRECISION NOT NULL,
  triage_level TEXT NOT NULL, result_json TEXT NOT NULL, model_version TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW());
CREATE INDEX IF NOT EXISTS idx_pred_user_time ON predictions(user_id, created_at DESC);
CREATE TABLE IF NOT EXISTS model_registry(
  version TEXT PRIMARY KEY, algorithm TEXT NOT NULL, cv_accuracy DOUBLE PRECISION, metrics_json TEXT,
  is_active INTEGER NOT NULL DEFAULT 0, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW());
CREATE TABLE IF NOT EXISTS audit_log(
  log_id BIGSERIAL PRIMARY KEY, user_id BIGINT, action TEXT NOT NULL, detail TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW());
"""
_lock = threading.Lock()


class _PgCursor:
    def __init__(self, cur, lastrowid=None):
        self._cur = cur
        self.lastrowid = lastrowid

    @property
    def rowcount(self):
        return self._cur.rowcount

    def fetchone(self):
        return self._cur.fetchone()

    def fetchall(self):
        return self._cur.fetchall()


class _PgConn:
    def __init__(self, pg_conn):
        self._conn = pg_conn

    def execute(self, sql: str, params: tuple = ()):
        q = sql.strip().replace("?", "%s")
        if q.upper().startswith("INSERT OR IGNORE INTO"):
            q = "INSERT INTO" + q[len("INSERT OR IGNORE INTO"):] + " ON CONFLICT DO NOTHING"
        elif q.upper().startswith("INSERT OR REPLACE INTO model_registry"):
            q = ("INSERT INTO model_registry(version,algorithm,cv_accuracy,metrics_json,is_active) "
                 "VALUES(%s,%s,%s,%s,1) ON CONFLICT (version) DO UPDATE SET "
                 "algorithm=EXCLUDED.algorithm, cv_accuracy=EXCLUDED.cv_accuracy, "
                 "metrics_json=EXCLUDED.metrics_json, is_active=1")
        returning_id = False
        upper = q.upper()
        if upper.startswith("INSERT INTO USERS") and "ON CONFLICT" not in upper:
            q += " RETURNING user_id"
            returning_id = True
        elif upper.startswith("INSERT INTO PREDICTIONS"):
            q += " RETURNING prediction_id"
            returning_id = True
        cur = self._conn.cursor()
        cur.execute(q, params)
        last_id = None
        if returning_id:
            row = cur.fetchone()
            if row:
                last_id = next(iter(row.values()))
        return _PgCursor(cur, lastrowid=last_id)

    def executescript(self, script: str):
        for stmt in [s.strip() for s in script.split(";") if s.strip()]:
            self._conn.execute(stmt)


@contextmanager
def conn():
    if DATABASE_URL:
        import psycopg
        from psycopg.rows import dict_row
        c = psycopg.connect(DATABASE_URL, row_factory=dict_row)
        try:
            yield _PgConn(c)
            c.commit()
        except Exception:
            c.rollback()
            raise
        finally:
            c.close()
    else:
        c = sqlite3.connect(DB_PATH, check_same_thread=False)
        c.row_factory = sqlite3.Row
        c.execute("PRAGMA foreign_keys=ON")
        try:
            with _lock:
                yield c
                c.commit()
        finally:
            c.close()


def init():
    with conn() as c:
        c.executescript(PG_SCHEMA if DATABASE_URL else SCHEMA)


def audit(user_id, action, detail=""):
    with conn() as c:
        c.execute("INSERT INTO audit_log(user_id,action,detail) VALUES(?,?,?)", (user_id, action, detail))
