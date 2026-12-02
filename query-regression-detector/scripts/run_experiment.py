import sys
from pathlib import Path

# Add backend and evaluation to sys.path
backend_dir = Path(__file__).resolve().parent.parent / "backend"
eval_dir = Path(__file__).resolve().parent.parent / "evaluation"
sys.path.insert(0, str(backend_dir))
sys.path.insert(0, str(eval_dir))

from app.schemas.schemas import BaselineSchema
from app.models.domain import QueryExecution
from app.detection.engine import evaluate_query_regression
from scenarios import SCENARIOS

def run_controlled_experiment():
    print("=" * 80)
    print("RUNNING MULTI-TENANT QUERY REGRESSION DETECTOR CONTROLLED EXPERIMENT")
    print("=" * 80)

    results_table = []
    
    tp, fp, fn, tn = 0, 0, 0, 0
    pre_impact_count = 0

    for sc in SCENARIOS:
        baseline = BaselineSchema(
            query_id=f"QRY_{sc['id']}",
            organisation_id="ORG_001",
            sample_count=20,
            median_execution_time_ms=80.0,
            p95_execution_time_ms=120.0,
            p99_execution_time_ms=150.0,
            median_rows_scanned=1000,
            median_cpu_time_ms=15.0,
            median_shared_blks_hit=500,
            median_shared_blks_read=50,
            typical_plan_hash="plan_hash_base_100",
            typical_scan_type="Index Scan",
            typical_join_type="Nested Loop",
            index_usage_rate=1.0
        )

        p = sc["params"]
        exec_lat = 80.0 * p["latency_mult"]
        plan_h = "plan_hash_changed_999" if p["plan_changed"] else "plan_hash_base_100"
        
        exec_record = QueryExecution(
            query_id=baseline.query_id,
            organisation_id="ORG_001",
            execution_time_ms=exec_lat,
            rows_scanned=int(1000 * p["rows_mult"]),
            rows_returned=24,
            plan_hash=plan_h,
            scan_type=p["scan"],
            join_type="Nested Loop" if not p["plan_changed"] else "Hash Join",
            index_used=(p["scan"] != "Sequential Scan"),
            statistics_age_days=p["stats_age"]
        )

        reg, evidences = evaluate_query_regression(baseline, [exec_record], p.get("release"))

        detected = (reg is not None and reg.severity in ["REGRESSION", "CRITICAL"])
        expected = sc["expected_regression"]
        correct = (detected == expected)

        if expected and detected:
            tp += 1
            if reg and reg.is_pre_user_impact:
                pre_impact_count += 1
        elif not expected and detected:
            fp += 1
        elif expected and not detected:
            fn += 1
        else:
            tn += 1

        results_table.append({
            "Scenario": sc["name"],
            "Expected": "REGRESSION" if expected else "NORMAL",
            "Detected": reg.severity if reg else "NORMAL",
            "Severity": reg.severity if reg else "NORMAL",
            "Confidence": reg.confidence if reg else "N/A",
            "Evidence": evidences[0].description if evidences else "No regression detected",
            "Correct": "YES" if correct else "NO"
        })

    # Output formatted markdown results table
    print(f"\n{'Scenario':<40} | {'Expected':<10} | {'Detected':<10} | {'Severity':<10} | {'Confidence':<10} | {'Correct':<5}")
    print("-" * 95)
    for r in results_table:
        print(f"{r['Scenario']:<40} | {r['Expected']:<10} | {r['Detected']:<10} | {r['Severity']:<10} | {r['Confidence']:<10} | {r['Correct']:<5}")

    precision = tp / max(tp + fp, 1)
    recall = tp / max(tp + fn, 1)
    f1 = 2 * (precision * recall) / max(precision + recall, 1e-6)
    pre_impact_rate = pre_impact_count / max(tp, 1)

    print("\n" + "=" * 80)
    print("EXPERIMENTAL EVALUATION SUMMARY METRICS:")
    print(f"  - Precision: {precision:.3f} ({precision*100:.1f}%)")
    print(f"  - Recall: {recall:.3f} ({recall*100:.1f}%)")
    print(f"  - F1 Score: {f1:.3f}")
    print(f"  - False Positive Rate: {fp / max(fp + tn, 1):.3f}")
    print(f"  - False Negative Rate: {fn / max(fn + tp, 1):.3f}")
    print(f"  - Pre-User-Impact Detection Rate: {pre_impact_rate:.3f} ({pre_impact_rate*100:.1f}%)")
    print("=" * 80 + "\n")

if __name__ == "__main__":
    run_controlled_experiment()
