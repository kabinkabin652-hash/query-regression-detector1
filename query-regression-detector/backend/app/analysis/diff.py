from typing import Dict, Any, Optional
from app.models.domain import QueryExecution
from app.schemas.schemas import BaselineSchema

def compare_query_plans(
    before_execution: Optional[QueryExecution],
    after_execution: Optional[QueryExecution],
    baseline: Optional[BaselineSchema] = None
) -> Dict[str, Any]:
    """
    Generates a structured BEFORE vs AFTER comparison object with execution plan diffs,
    metric comparisons, and actionable recommendations.
    """
    if not after_execution:
        return {"error": "No current execution telemetry available for comparison"}

    before_plan = before_execution.plan_json if before_execution else {}
    after_plan = after_execution.plan_json if after_execution else {}

    baseline_median = baseline.median_execution_time_ms if baseline else (before_execution.execution_time_ms if before_execution else 0.0)
    current_time = after_execution.execution_time_ms

    latency_ratio = current_time / max(baseline_median, 0.1)

    plan_changed = (before_execution.plan_hash != after_execution.plan_hash) if before_execution else True
    scan_changed = (before_execution.scan_type != after_execution.scan_type) if before_execution else False
    join_changed = (before_execution.join_type != after_execution.join_type) if before_execution else False

    # Extract node breakdown from JSON plan if present
    before_node_type = before_plan.get("Node Type", before_execution.scan_type if before_execution else "Unknown")
    after_node_type = after_plan.get("Node Type", after_execution.scan_type)

    recommendations = []
    if after_execution.scan_type == "Sequential Scan" and (not before_execution or before_execution.scan_type != "Sequential Scan"):
        if after_execution.index_name:
            recommendations.append(f"Investigate index {after_execution.index_name} (check index visibility or query predicate types).")
        else:
            recommendations.append("Consider creating an index on filtered query predicate columns.")

    if after_execution.statistics_age_days >= 14:
        recommendations.append(f"Refresh table statistics (statistics are {after_execution.statistics_age_days} days old).")

    if after_execution.release_id:
        recommendations.append(f"Review code changes in release {after_execution.release_id} for potential ORM query generation changes.")

    if not recommendations:
        recommendations.append("Review changed query plan node costs and execution parameters.")

    explanation_lines = []
    if scan_changed:
        explanation_lines.append(f"The query plan changed scan strategy from {before_execution.scan_type if before_execution else 'Unknown'} to {after_execution.scan_type}.")
    if plan_changed:
        explanation_lines.append(f"Plan hash changed. Execution time increased {latency_ratio:.1f}x compared to baseline.")
    if after_execution.rows_scanned > (before_execution.rows_scanned * 2 if before_execution else 1000):
        explanation_lines.append(f"Rows scanned increased substantially from {before_execution.rows_scanned if before_execution else 0:,} to {after_execution.rows_scanned:,}.")

    explanation = " ".join(explanation_lines) if explanation_lines else "Performance baseline and current telemetry are consistent."

    return {
        "before": {
            "execution_time_ms": before_execution.execution_time_ms if before_execution else baseline_median,
            "scan_type": before_execution.scan_type if before_execution else (baseline.typical_scan_type if baseline else "Unknown"),
            "join_type": before_execution.join_type if before_execution else (baseline.typical_join_type if baseline else "Unknown"),
            "index_name": before_execution.index_name if before_execution else None,
            "index_used": before_execution.index_used if before_execution else True,
            "rows_scanned": before_execution.rows_scanned if before_execution else (baseline.median_rows_scanned if baseline else 0),
            "plan_hash": before_execution.plan_hash if before_execution else (baseline.typical_plan_hash if baseline else "N/A"),
            "plan_node_type": before_node_type
        },
        "after": {
            "execution_time_ms": after_execution.execution_time_ms,
            "scan_type": after_execution.scan_type,
            "join_type": after_execution.join_type,
            "index_name": after_execution.index_name,
            "index_used": after_execution.index_used,
            "rows_scanned": after_execution.rows_scanned,
            "plan_hash": after_execution.plan_hash,
            "plan_node_type": after_node_type
        },
        "diff": {
            "latency_ratio": round(latency_ratio, 2),
            "latency_increase_ms": round(current_time - baseline_median, 2),
            "plan_changed": plan_changed,
            "scan_changed": scan_changed,
            "join_changed": join_changed,
            "rows_scanned_diff": after_execution.rows_scanned - (before_execution.rows_scanned if before_execution else 0)
        },
        "explanation": explanation,
        "recommendations": recommendations
    }
