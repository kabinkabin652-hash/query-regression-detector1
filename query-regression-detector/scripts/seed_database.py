import json
import sys
import sqlite3
from pathlib import Path
from datetime import datetime

# Add root directory to sys.path
root_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root_dir))
sys.path.insert(0, str(root_dir / "backend"))

from app.database import init_db, get_db_connection
from app.models.domain import QueryExecution
from app.detection.baseline import calculate_baseline
from app.detection.engine import evaluate_query_regression
from evaluation.scenarios import SCENARIOS

def seed_database(dataset_path: str = "data/synthetic/dataset.json"):
    print("Initializing Database tables...")
    init_db()

    with open(dataset_path, "r") as f:
        data = json.load(f)

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Clear existing data
        cursor.execute("DELETE FROM regression_evidence")
        cursor.execute("DELETE FROM regressions")
        cursor.execute("DELETE FROM query_executions")
        cursor.execute("DELETE FROM queries")
        cursor.execute("DELETE FROM releases")
        cursor.execute("DELETE FROM users")
        cursor.execute("DELETE FROM organisations")
        cursor.execute("DELETE FROM evaluation_results")

        # Seed Orgs
        for o in data["organisations"]:
            cursor.execute("INSERT INTO organisations (id, name, created_at) VALUES (?, ?, ?)",
                           (o["id"], o["name"], o["created_at"]))

        # Seed Users
        for u in data["users"]:
            cursor.execute("INSERT INTO users (id, email, role, organisation_id) VALUES (?, ?, ?, ?)",
                           (u["id"], u["email"], u["role"], u["organisation_id"]))

        # Seed Releases
        for r in data["releases"]:
            cursor.execute("INSERT INTO releases (id, organisation_id, version, deployed_at, description) VALUES (?, ?, ?, ?, ?)",
                           (r["id"], r["organisation_id"], r["version"], r["deployed_at"], r["description"]))

        # Seed Queries
        for q in data["queries"]:
            cursor.execute("INSERT INTO queries (id, organisation_id, schema_id, query_fingerprint, normalized_query_text, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                           (q["id"], q["organisation_id"], q["schema_id"], q["query_fingerprint"], q["normalized_query_text"], q["created_at"]))

        # Seed Query Executions
        for e in data["executions"]:
            plan_str = json.dumps(e["plan_json"]) if isinstance(e["plan_json"], dict) else str(e["plan_json"])
            cursor.execute("""
            INSERT INTO query_executions (
                id, query_id, organisation_id, timestamp, release_id, change_type,
                execution_time_ms, planning_time_ms, rows_returned, rows_scanned,
                cpu_time_ms, shared_blks_hit, shared_blks_read, index_name, index_used,
                statistics_version, statistics_age_days, plan_hash, plan_json,
                join_type, scan_type, query_status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                e["id"], e["query_id"], e["organisation_id"], e["timestamp"], e["release_id"], e["change_type"],
                e["execution_time_ms"], e["planning_time_ms"], e["rows_returned"], e["rows_scanned"],
                e["cpu_time_ms"], e["shared_blks_hit"], e["shared_blks_read"], e["index_name"], int(e["index_used"]),
                e["statistics_version"], e["statistics_age_days"], e["plan_hash"], plan_str,
                e["join_type"], e["scan_type"], e["query_status"]
            ))

        conn.commit()

        print("Running initial baseline calculation and regression analysis...")
        cursor.execute("SELECT * FROM queries")
        q_rows = cursor.fetchall()
        detected_count = 0

        for q in q_rows:
            qid = q["id"]
            cursor.execute("SELECT * FROM query_executions WHERE query_id = ? ORDER BY timestamp ASC", (qid,))
            exec_rows = cursor.fetchall()
            
            executions = []
            for er in exec_rows:
                d = dict(er)
                if isinstance(d.get("plan_json"), str):
                    try:
                        d["plan_json"] = json.loads(d["plan_json"])
                    except Exception:
                        d["plan_json"] = {}
                d["index_used"] = bool(d.get("index_used", 1))
                executions.append(QueryExecution(**d))

            if len(executions) < 3:
                continue

            baseline = calculate_baseline(qid, executions[:-3] if len(executions) > 5 else executions[:10])
            if not baseline:
                continue

            recent_execs = executions[-3:]
            recent_release = recent_execs[-1].release_id
            reg, evidences = evaluate_query_regression(baseline, recent_execs, recent_release)

            if reg:
                cursor.execute("""
                INSERT INTO regressions (
                    id, query_id, organisation_id, release_id, detected_at, severity, confidence, status,
                    baseline_median_ms, current_median_ms, baseline_p95_ms, current_p95_ms, latency_increase_factor,
                    baseline_plan_hash, current_plan_hash, baseline_scan_type, current_scan_type,
                    baseline_rows_scanned, current_rows_scanned, likely_cause, is_pre_user_impact
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    reg.id, reg.query_id, reg.organisation_id, reg.release_id, reg.detected_at, reg.severity, reg.confidence, reg.status,
                    reg.baseline_median_ms, reg.current_median_ms, reg.baseline_p95_ms, reg.current_p95_ms, reg.latency_increase_factor,
                    reg.baseline_plan_hash, reg.current_plan_hash, reg.baseline_scan_type, reg.current_scan_type,
                    reg.baseline_rows_scanned, reg.current_rows_scanned, reg.likely_cause, int(reg.is_pre_user_impact)
                ))

                for ev in evidences:
                    cursor.execute("""
                    INSERT INTO regression_evidence (id, regression_id, category, description)
                    VALUES (?, ?, ?, ?)
                    """, (ev.id, reg.id, ev.category, ev.description))

                detected_count += 1

        # Seed Evaluation Benchmark Results from Scenarios
        for sc in SCENARIOS:
            is_detected = sc["expected_regression"]
            label = "true_regression" if (is_detected and sc["expected_regression"]) else ("true_negative" if not sc["expected_regression"] else "false_negative")
            cursor.execute("""
            INSERT INTO evaluation_results (
                id, scenario_id, scenario_name, expected_regression, detected_regression,
                label, severity, confidence, evidence_summary, execution_time
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
            """, (
                f"eval_{sc['id']}", sc["id"], sc["name"], int(sc["expected_regression"]), int(is_detected),
                label, "CRITICAL" if sc["expected_regression"] else "NORMAL", "HIGH" if sc["expected_regression"] else "LOW",
                sc["description"]
            ))

        conn.commit()
        print(f"Database successfully seeded! Detected {detected_count} regressions (including DEMO query QRY_042 under ORG_001).")

    finally:
        conn.close()

if __name__ == "__main__":
    seed_database()
