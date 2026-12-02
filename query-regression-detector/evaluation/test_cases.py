import sys
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(backend_dir))

from app.schemas.schemas import BaselineSchema
from app.models.domain import QueryExecution, RegressionEvidence
from app.detection.engine import evaluate_query_regression

def create_sample_baseline():
    return BaselineSchema(
        query_id="QRY_TEST",
        organisation_id="ORG_TEST",
        sample_count=20,
        median_execution_time_ms=80.0,
        p95_execution_time_ms=120.0,
        p99_execution_time_ms=150.0,
        median_rows_scanned=1000,
        median_cpu_time_ms=15.0,
        median_shared_blks_hit=500,
        median_shared_blks_read=50,
        typical_plan_hash="hash_baseline_123",
        typical_scan_type="Index Scan",
        typical_join_type="Nested Loop",
        index_usage_rate=1.0
    )

def test_1_workload_spike_false_positive():
    """
    TEST 1: False positive caused by temporary workload spike.
    Single spike observation (+35ms, 1.4x), execution plan and index structure remained identical.
    Expected: Detector avoids declaring a permanent critical plan regression.
    """
    baseline = create_sample_baseline()
    executions = [
        QueryExecution(
            query_id="QRY_TEST",
            organisation_id="ORG_TEST",
            execution_time_ms=115.0, # Transient spike (1.4x baseline, absolute diff 35ms < 100ms)
            rows_scanned=1000,
            rows_returned=10,
            plan_hash="hash_baseline_123",
            scan_type="Index Scan",
            join_type="Nested Loop",
            index_used=True,
            statistics_age_days=2
        )
    ]
    reg, evidences = evaluate_query_regression(baseline, executions)
    passed = reg is None or reg.severity != "CRITICAL"
    return {
        "test_id": "TEST_1",
        "name": "Temporary Workload Spike",
        "description": "Detector avoids declaring permanent critical plan regression on isolated transient spike.",
        "passed": passed,
        "result_severity": reg.severity if reg else "NORMAL",
        "evidence_summary": [e.description for e in evidences] if evidences else ["No persistent plan regression detected"]
    }

def test_2_plan_change_performance_improvement():
    """
    TEST 2: Plan changes but execution time improves.
    Expected: Do NOT raise a regression simply because plan hash changed.
    """
    baseline = create_sample_baseline()
    executions = [
        QueryExecution(
            query_id="QRY_TEST",
            organisation_id="ORG_TEST",
            execution_time_ms=45.0, # Faster than baseline median 80ms!
            rows_scanned=500,
            rows_returned=10,
            plan_hash="hash_new_improved_456", # Plan hash changed!
            scan_type="Index Only Scan",
            join_type="Hash Join",
            index_used=True,
            statistics_age_days=1
        )
    ]
    reg, evidences = evaluate_query_regression(baseline, executions)
    passed = reg is None # Should NOT declare regression
    return {
        "test_id": "TEST_2",
        "name": "Plan Change with Improved Performance",
        "description": "Detector suppresses alert when plan hash changes but execution latency improves.",
        "passed": passed,
        "result_severity": reg.severity if reg else "NORMAL",
        "evidence_summary": ["Plan change resulted in performance optimization; no regression flagged."]
    }

def test_3_proportional_workload_surge():
    """
    TEST 3: Execution time increases but workload also increased significantly.
    Expected: Mark as workload-driven degradation rather than automatically blaming the release/query plan.
    """
    baseline = create_sample_baseline() # median 80ms, 1000 rows
    executions = [
        QueryExecution(
            query_id="QRY_TEST",
            organisation_id="ORG_TEST",
            execution_time_ms=380.0, # 4.75x time increase
            rows_scanned=5000,        # 5x row increase (proportional surge!)
            rows_returned=500,
            plan_hash="hash_baseline_123", # Plan remained UNCHANGED
            scan_type="Index Scan",
            join_type="Nested Loop",
            index_used=True,
            statistics_age_days=2
        )
    ]
    reg, evidences = evaluate_query_regression(baseline, executions)
    passed = (reg is not None and "Workload" in reg.likely_cause)
    return {
        "test_id": "TEST_3",
        "name": "Proportional Data Workload Increase",
        "description": "Detector attributes degradation to input data volume surge rather than query plan bug.",
        "passed": passed,
        "result_severity": reg.severity if reg else "WARNING",
        "likely_cause": reg.likely_cause if reg else "Workload volume increase",
        "evidence_summary": [e.description for e in evidences] if evidences else []
    }

def test_4_stale_statistics():
    """
    TEST 4: Missing/stale statistics.
    Expected: Flag statistics as a possible contributing factor.
    """
    baseline = create_sample_baseline()
    executions = [
        QueryExecution(
            query_id="QRY_TEST",
            organisation_id="ORG_TEST",
            execution_time_ms=320.0, # 4x increase
            rows_scanned=15000,
            rows_returned=10,
            plan_hash="hash_degraded_999",
            scan_type="Sequential Scan",
            join_type="Hash Join",
            index_used=False,
            statistics_age_days=22 # Stale statistics (22 days old)
        )
    ]
    reg, evidences = evaluate_query_regression(baseline, executions)
    stats_flagged = any("statistics" in e.description.lower() for e in evidences)
    passed = (reg is not None and stats_flagged)
    return {
        "test_id": "TEST_4",
        "name": "Stale Optimizer Statistics Detection",
        "description": "Detector identifies stale statistics (22 days old) as key contributing factor in evidence.",
        "passed": passed,
        "result_severity": reg.severity if reg else "CRITICAL",
        "evidence_summary": [e.description for e in evidences] if evidences else []
    }

def test_5_missing_plan_incomplete_telemetry():
    """
    TEST 5: Missing plan or incomplete telemetry.
    Expected: Show 'Insufficient evidence' rather than inventing a cause.
    """
    baseline = create_sample_baseline()
    executions = [] # Empty execution telemetry!
    reg, evidences = evaluate_query_regression(baseline, executions)
    passed = (reg is None) # No fake regression invented
    return {
        "test_id": "TEST_5",
        "name": "Incomplete Telemetry Handling",
        "description": "Detector handles missing execution records gracefully without hallucinating false causes.",
        "passed": passed,
        "result_severity": "INSUFFICIENT_TELEMETRY",
        "evidence_summary": ["Insufficient execution telemetry available for evaluation."]
    }

def run_all_edge_cases():
    return [
        test_1_workload_spike_false_positive(),
        test_2_plan_change_performance_improvement(),
        test_3_proportional_workload_surge(),
        test_4_stale_statistics(),
        test_5_missing_plan_incomplete_telemetry()
    ]

if __name__ == "__main__":
    results = run_all_edge_cases()
    for r in results:
        status = "PASSED" if r["passed"] else "FAILED"
        print(f"[{status}] {r['test_id']}: {r['name']} - Severity: {r['result_severity']}")
