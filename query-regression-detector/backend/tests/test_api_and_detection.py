import pytest
import sys
from pathlib import Path
from fastapi.testclient import TestClient

backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.main import app
from app.schemas.schemas import BaselineSchema
from app.models.domain import QueryExecution
from app.detection.engine import evaluate_query_regression
from app.analysis.diff import compare_query_plans

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_rule_c_critical_regression():
    baseline = BaselineSchema(
        query_id="QRY_042",
        organisation_id="ORG_001",
        sample_count=20,
        median_execution_time_ms=82.0,
        p95_execution_time_ms=120.0,
        p99_execution_time_ms=150.0,
        median_rows_scanned=12400,
        median_cpu_time_ms=14.0,
        median_shared_blks_hit=1500,
        median_shared_blks_read=10,
        typical_plan_hash="h1",
        typical_scan_type="Index Scan",
        typical_join_type="Nested Loop",
        index_usage_rate=1.0
    )
    executions = [
        QueryExecution(
            query_id="QRY_042",
            organisation_id="ORG_001",
            execution_time_ms=345.0, # 4.2x increase!
            rows_scanned=184000,
            rows_returned=24,
            plan_hash="h2",
            scan_type="Sequential Scan",
            index_name="idx_orders_customer",
            index_used=False,
            statistics_age_days=18
        )
    ]
    reg, evidences = evaluate_query_regression(baseline, executions, "REL_018")
    assert reg is not None
    assert reg.severity == "CRITICAL"
    assert reg.confidence == "HIGH"
    assert "Sequential Scan" in reg.likely_cause or "statistics" in reg.likely_cause
    assert len(evidences) >= 3

def test_plan_comparison_diff():
    before = QueryExecution(
        execution_time_ms=82.0, scan_type="Index Scan", join_type="Nested Loop",
        index_name="idx_orders_customer", index_used=True, rows_scanned=12400, plan_hash="h1"
    )
    after = QueryExecution(
        execution_time_ms=345.0, scan_type="Sequential Scan", join_type="None",
        index_name="idx_orders_customer", index_used=False, rows_scanned=184000, plan_hash="h2",
        statistics_age_days=18, release_id="REL_018"
    )
    diff = compare_query_plans(before, after)
    assert diff["diff"]["plan_changed"] is True
    assert diff["diff"]["scan_changed"] is True
    assert len(diff["recommendations"]) >= 2
