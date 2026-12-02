import sqlite3
import os
from pathlib import Path

DB_FILE = Path(__file__).resolve().parent.parent / "query_detector.db"

def get_db_connection():
    conn = sqlite3.connect(str(DB_FILE), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Organisations
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS organisations (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        created_at TEXT NOT NULL
    );
    """)

    # Users
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        email TEXT UNIQUE NOT NULL,
        role TEXT NOT NULL,
        organisation_id TEXT
    );
    """)

    # Queries
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS queries (
        id TEXT PRIMARY KEY,
        organisation_id TEXT NOT NULL,
        schema_id TEXT NOT NULL DEFAULT 'public',
        query_fingerprint TEXT NOT NULL,
        normalized_query_text TEXT NOT NULL,
        created_at TEXT NOT NULL,
        FOREIGN KEY (organisation_id) REFERENCES organisations(id)
    );
    """)

    # Query Executions
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS query_executions (
        id TEXT PRIMARY KEY,
        query_id TEXT NOT NULL,
        organisation_id TEXT NOT NULL,
        timestamp TEXT NOT NULL,
        release_id TEXT,
        change_type TEXT,
        execution_time_ms REAL NOT NULL,
        planning_time_ms REAL DEFAULT 0.5,
        rows_returned INTEGER DEFAULT 0,
        rows_scanned INTEGER DEFAULT 0,
        cpu_time_ms REAL DEFAULT 0.0,
        shared_blks_hit INTEGER DEFAULT 0,
        shared_blks_read INTEGER DEFAULT 0,
        index_name TEXT,
        index_used INTEGER DEFAULT 1,
        statistics_version TEXT DEFAULT 'v1.0',
        statistics_age_days INTEGER DEFAULT 1,
        plan_hash TEXT NOT NULL,
        plan_json TEXT NOT NULL,
        join_type TEXT DEFAULT 'Nested Loop',
        scan_type TEXT DEFAULT 'Index Scan',
        query_status TEXT DEFAULT 'SUCCESS',
        FOREIGN KEY (query_id) REFERENCES queries(id)
    );
    """)

    # Releases
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS releases (
        id TEXT PRIMARY KEY,
        organisation_id TEXT NOT NULL,
        version TEXT NOT NULL,
        deployed_at TEXT NOT NULL,
        description TEXT
    );
    """)

    # Regressions
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS regressions (
        id TEXT PRIMARY KEY,
        query_id TEXT NOT NULL,
        organisation_id TEXT NOT NULL,
        release_id TEXT,
        detected_at TEXT NOT NULL,
        severity TEXT NOT NULL,
        confidence TEXT NOT NULL,
        status TEXT DEFAULT 'ACTIVE',
        baseline_median_ms REAL NOT NULL,
        current_median_ms REAL NOT NULL,
        baseline_p95_ms REAL NOT NULL,
        current_p95_ms REAL NOT NULL,
        latency_increase_factor REAL NOT NULL,
        baseline_plan_hash TEXT,
        current_plan_hash TEXT,
        baseline_scan_type TEXT,
        current_scan_type TEXT,
        baseline_rows_scanned INTEGER,
        current_rows_scanned INTEGER,
        likely_cause TEXT NOT NULL,
        is_pre_user_impact INTEGER DEFAULT 1,
        FOREIGN KEY (query_id) REFERENCES queries(id)
    );
    """)

    # Regression Evidence
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS regression_evidence (
        id TEXT PRIMARY KEY,
        regression_id TEXT NOT NULL,
        category TEXT NOT NULL,
        description TEXT NOT NULL,
        FOREIGN KEY (regression_id) REFERENCES regressions(id)
    );
    """)

    # Evaluation Results
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS evaluation_results (
        id TEXT PRIMARY KEY,
        scenario_id TEXT NOT NULL,
        scenario_name TEXT NOT NULL,
        expected_regression INTEGER NOT NULL,
        detected_regression INTEGER NOT NULL,
        label TEXT NOT NULL,
        severity TEXT NOT NULL,
        confidence TEXT NOT NULL,
        evidence_summary TEXT,
        execution_time TEXT NOT NULL
    );
    """)

    conn.commit()
    conn.close()

def get_db():
    conn = get_db_connection()
    try:
        yield conn
    finally:
        conn.close()
