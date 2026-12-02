import json
import random
import hashlib
from datetime import datetime, timezone, timedelta
from pathlib import Path

def generate_synthetic_dataset(seed: int = 42, output_path: str = "data/synthetic/dataset.json"):
    random.seed(seed)

    organisations = []
    users = []
    queries = []
    executions = []
    releases = []
    indexes = []
    statistics = []
    schema_changes = []

    # 1. Generate 10 Organisations (ORG_001 to ORG_010)
    for i in range(1, 11):
        org_id = f"ORG_{i:03d}"
        organisations.append({
            "id": org_id,
            "name": f"SaaS Enterprise Customer {i}",
            "created_at": (datetime.now(timezone.utc) - timedelta(days=180)).isoformat()
        })

    # Synthetic User Accounts
    users.extend([
        {"id": "usr_admin", "email": "admin@example.local", "role": "Platform Admin", "organisation_id": None},
        {"id": "usr_org1", "email": "org1@example.local", "role": "Organisation Admin", "organisation_id": "ORG_001"},
        {"id": "usr_dev", "email": "developer@example.local", "role": "Developer", "organisation_id": "ORG_001"},
        {"id": "usr_partner", "email": "partner@example.local", "role": "External Partner / Read-only", "organisation_id": "ORG_001"},
    ])

    base_time = datetime.now(timezone.utc) - timedelta(days=3)

    # 2. Generate Releases for ORG_001
    rel_017_time = base_time + timedelta(hours=2)
    rel_018_time = base_time + timedelta(hours=26) # 22 minutes before QRY_042 degradation observation

    releases.append({
        "id": "REL_017",
        "organisation_id": "ORG_001",
        "version": "v2.4.1",
        "deployed_at": rel_017_time.isoformat(),
        "description": "Standard maintenance release: dependency updates and minor UI fixes."
    })
    releases.append({
        "id": "REL_018",
        "organisation_id": "ORG_001",
        "version": "v2.5.0",
        "deployed_at": rel_018_time.isoformat(),
        "description": "Core release: updated database ORM models and revised query parameters."
    })

    # 3. Create DEMO QUERY: QRY_042 under ORG_001
    demo_fingerprint = hashlib.sha256(b"SELECT * FROM orders WHERE customer_id = $1 AND status = $2").hexdigest()
    queries.append({
        "id": "QRY_042",
        "organisation_id": "ORG_001",
        "schema_id": "public",
        "query_fingerprint": demo_fingerprint,
        "normalized_query_text": "SELECT id, customer_id, order_date, total_amount FROM orders WHERE customer_id = $1 AND status = $2 ORDER BY order_date DESC",
        "created_at": (base_time - timedelta(days=30)).isoformat()
    })

    # Historical BEFORE Executions for QRY_042 (82 ms, Index Scan, idx_orders_customer, 12,400 rows)
    plan_before_hash = hashlib.sha256(b"Index Scan on idx_orders_customer").hexdigest()
    for t_idx in range(15):
        t_stamp = rel_017_time + timedelta(hours=t_idx)
        exec_time = random.normalvariate(82.0, 3.5)
        executions.append({
            "id": f"exec_demo_before_{t_idx}",
            "query_id": "QRY_042",
            "organisation_id": "ORG_001",
            "timestamp": t_stamp.isoformat(),
            "release_id": "REL_017",
            "change_type": "none",
            "execution_time_ms": round(max(exec_time, 75.0), 2),
            "planning_time_ms": 0.45,
            "rows_returned": 24,
            "rows_scanned": 12400,
            "cpu_time_ms": 14.2,
            "shared_blks_hit": 1540,
            "shared_blks_read": 12,
            "index_name": "idx_orders_customer",
            "index_used": True,
            "statistics_version": "v1.4",
            "statistics_age_days": 2,
            "plan_hash": plan_before_hash,
            "plan_json": {
                "Node Type": "Index Scan",
                "Index Name": "idx_orders_customer",
                "Relation Name": "orders",
                "Startup Cost": 0.42,
                "Total Cost": 84.50,
                "Plan Rows": 24,
                "Plan Width": 64
            },
            "join_type": "Nested Loop",
            "scan_type": "Index Scan",
            "query_status": "SUCCESS"
        })

    # AFTER Executions for QRY_042 post REL_018 (345 ms, Sequential Scan, 184,000 rows, stats 18 days old)
    plan_after_hash = hashlib.sha256(b"Sequential Scan on orders").hexdigest()
    for t_idx in range(5):
        t_stamp = rel_018_time + timedelta(minutes=22 + (t_idx * 5))
        exec_time = random.normalvariate(345.0, 12.0)
        executions.append({
            "id": f"exec_demo_after_{t_idx}",
            "query_id": "QRY_042",
            "organisation_id": "ORG_001",
            "timestamp": t_stamp.isoformat(),
            "release_id": "REL_018",
            "change_type": "release",
            "execution_time_ms": round(exec_time, 2),
            "planning_time_ms": 0.85,
            "rows_returned": 24,
            "rows_scanned": 184000,
            "cpu_time_ms": 88.4,
            "shared_blks_hit": 420,
            "shared_blks_read": 8420,
            "index_name": "idx_orders_customer",
            "index_used": False, # Index NOT selected by optimizer!
            "statistics_version": "v1.4",
            "statistics_age_days": 18, # 18 days old statistics!
            "plan_hash": plan_after_hash,
            "plan_json": {
                "Node Type": "Sequential Scan",
                "Relation Name": "orders",
                "Startup Cost": 0.00,
                "Total Cost": 3450.00,
                "Plan Rows": 24,
                "Plan Width": 64,
                "Filter": "(customer_id = $1 AND status = $2)"
            },
            "join_type": "None",
            "scan_type": "Sequential Scan",
            "query_status": "SUCCESS"
        })

    # 4. Generate 100+ unique query fingerprints across 10 organisations and 500+ total execution observations
    query_counter = 100
    for org in organisations:
        org_id = org["id"]
        # Add 10 queries per org
        for q_idx in range(1, 11):
            qid = f"QRY_{query_counter:03d}"
            query_counter += 1

            fp = hashlib.sha256(f"SELECT * FROM table_{q_idx} WHERE tenant_id = '{org_id}'".encode()).hexdigest()
            queries.append({
                "id": qid,
                "organisation_id": org_id,
                "schema_id": "public",
                "query_fingerprint": fp,
                "normalized_query_text": f"SELECT id, col1, col2 FROM tbl_{q_idx} WHERE org_id = $1 AND category = $2",
                "created_at": (base_time - timedelta(days=20)).isoformat()
            })

            # Normal Baseline Executions
            base_lat = random.uniform(15.0, 95.0)
            p_hash = hashlib.sha256(f"Plan for {qid}".encode()).hexdigest()
            for ex in range(6):
                executions.append({
                    "id": f"exec_{qid}_{ex}",
                    "query_id": qid,
                    "organisation_id": org_id,
                    "timestamp": (base_time + timedelta(hours=ex * 4)).isoformat(),
                    "release_id": None,
                    "change_type": "none",
                    "execution_time_ms": round(random.normalvariate(base_lat, base_lat * 0.05), 2),
                    "planning_time_ms": 0.3,
                    "rows_returned": 10,
                    "rows_scanned": random.randint(100, 1500),
                    "cpu_time_ms": 5.0,
                    "shared_blks_hit": 120,
                    "shared_blks_read": 4,
                    "index_name": f"idx_tbl_{q_idx}_pkey",
                    "index_used": True,
                    "statistics_version": "v1.0",
                    "statistics_age_days": random.randint(1, 5),
                    "plan_hash": p_hash,
                    "plan_json": {"Node Type": "Index Scan", "Index Name": f"idx_tbl_{q_idx}_pkey"},
                    "join_type": "Nested Loop",
                    "scan_type": "Index Scan",
                    "query_status": "SUCCESS"
                })

    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)

    dataset = {
        "organisations": organisations,
        "users": users,
        "queries": queries,
        "executions": executions,
        "releases": releases,
        "indexes": indexes,
        "statistics": statistics,
        "schema_changes": schema_changes
    }

    with open(out_file, "w") as f:
        json.dump(dataset, f, indent=2)

    print(f"Generated synthetic dataset with {len(organisations)} orgs, {len(queries)} queries, {len(executions)} executions at {output_path}")

if __name__ == "__main__":
    generate_synthetic_dataset()
