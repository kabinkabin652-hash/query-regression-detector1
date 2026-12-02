from typing import List, Dict, Tuple, Optional
from app.models.domain import QueryExecution, Regression, RegressionEvidence
from app.schemas.schemas import BaselineSchema
from app.config import settings

def evaluate_query_regression(
    baseline: BaselineSchema,
    current_executions: List[QueryExecution],
    recent_release_version: Optional[str] = None
) -> Tuple[Optional[Regression], List[RegressionEvidence]]:
    """
    Applies transparent, configurable rules A-G to detect query performance regressions.
    Generates structured evidence and calculates confidence and severity.
    """
    if not current_executions:
        # Edge Case 5: Incomplete telemetry
        return None, []

    # Calculate recent observation stats
    recent_times = [e.execution_time_ms for e in current_executions]
    current_median = float(sum(recent_times) / len(recent_times))
    current_p95 = float(sorted(recent_times)[int(len(recent_times) * 0.95)]) if len(recent_times) > 1 else current_median
    
    recent_rows = [e.rows_scanned for e in current_executions]
    current_median_rows = int(sum(recent_rows) / len(recent_rows))

    latest = current_executions[-1]
    
    # Base metrics
    latency_ratio = current_median / max(baseline.median_execution_time_ms, 0.1)
    latency_diff_ms = current_median - baseline.median_execution_time_ms
    p95_ratio = (current_p95 - baseline.p95_execution_time_ms) / max(baseline.p95_execution_time_ms, 0.1)
    rows_ratio = current_median_rows / max(baseline.median_rows_scanned, 1)

    plan_changed = latest.plan_hash != baseline.typical_plan_hash
    scan_strategy_degraded = (baseline.typical_scan_type in ["Index Scan", "Index Only Scan"]) and (latest.scan_type == "Sequential Scan")
    stats_stale = latest.statistics_age_days >= settings.RULE_G_STALE_STATS_DAYS

    # Edge Case 2: Plan hash changed but execution time improved or stayed equal
    if plan_changed and current_median <= baseline.median_execution_time_ms * 1.05:
        return None, []

    # Edge Case 3: Workload surge (rows returned / scanned grew proportionally with execution time)
    rows_returned_ratio = latest.rows_returned / max(baseline.median_rows_scanned, 1) if latest.rows_returned > 0 else 1.0
    if rows_ratio > 3.0 and latency_ratio <= (rows_ratio * 1.2) and not plan_changed:
        # Latency increased because input data volume increased, not optimizer plan degradation
        evidences = [
            RegressionEvidence(
                category="WORKLOAD",
                description=f"Execution time increased {latency_ratio:.1f}x but rows scanned grew proportionally {rows_ratio:.1f}x (Workload Increase)."
            )
        ]
        reg = Regression(
            query_id=baseline.query_id,
            organisation_id=baseline.organisation_id,
            release_id=recent_release_version,
            severity="WARNING",
            confidence="MEDIUM",
            status="ACTIVE",
            baseline_median_ms=baseline.median_execution_time_ms,
            current_median_ms=round(current_median, 2),
            baseline_p95_ms=baseline.p95_execution_time_ms,
            current_p95_ms=round(current_p95, 2),
            latency_increase_factor=round(latency_ratio, 2),
            baseline_plan_hash=baseline.typical_plan_hash,
            current_plan_hash=latest.plan_hash,
            baseline_scan_type=baseline.typical_scan_type,
            current_scan_type=latest.scan_type,
            baseline_rows_scanned=baseline.median_rows_scanned,
            current_rows_scanned=current_median_rows,
            likely_cause="Workload volume surge: execution time increase matches proportional growth in rows scanned.",
            is_pre_user_impact=(current_median < settings.USER_IMPACT_LATENCY_MS)
        )
        return reg, evidences

    # Trigger Evaluation across Rules A-G
    triggered_rules = []
    evidences: List[RegressionEvidence] = []

    # Rule C: Execution time increase > 3x => CRITICAL
    if latency_ratio >= settings.RULE_C_CRITICAL_MULT:
        triggered_rules.append("Rule C (Critical Latency Multiplier)")
        evidences.append(RegressionEvidence(
            category="LATENCY",
            description=f"Execution time increased {latency_ratio:.1f}x (from {baseline.median_execution_time_ms:.1f} ms to {current_median:.1f} ms)."
        ))

    # Rule A: Exec time increase > 2x baseline AND absolute increase > 100 ms
    elif latency_ratio >= settings.RULE_A_LATENCY_MULT and latency_diff_ms >= settings.RULE_A_ABS_INCREASE_MS:
        triggered_rules.append("Rule A (Latency Multiplier & Absolute Threshold)")
        evidences.append(RegressionEvidence(
            category="LATENCY",
            description=f"Baseline median: {baseline.median_execution_time_ms:.1f} ms; Current median: {current_median:.1f} ms (+{latency_diff_ms:.1f} ms)."
        ))

    # Rule B: P95 latency increase > 50%
    if p95_ratio >= settings.RULE_B_P95_INCREASE_RATIO:
        triggered_rules.append("Rule B (P95 Tail Degradation)")
        evidences.append(RegressionEvidence(
            category="LATENCY",
            description=f"P95 tail latency increased from {baseline.p95_execution_time_ms:.1f} ms to {current_p95:.1f} ms (+{p95_ratio*100:.0f}%)."
        ))

    # Rule E: Index scan -> Sequential scan
    if scan_strategy_degraded and latency_ratio > 1.2:
        triggered_rules.append("Rule E (Index to Seq Scan Degradation)")
        evidences.append(RegressionEvidence(
            category="PLAN_CHANGE",
            description=f"Scan strategy changed from '{baseline.typical_scan_type}' to '{latest.scan_type}'."
        ))
        if latest.index_name and not latest.index_used:
            evidences.append(RegressionEvidence(
                category="INDEX",
                description=f"Index '{latest.index_name}' was available but not selected by query optimizer."
            ))

    # Rule D: Plan hash changed + latency > 50%
    if plan_changed and latency_ratio > 1.5:
        triggered_rules.append("Rule D (Execution Plan Change)")
        evidences.append(RegressionEvidence(
            category="PLAN_CHANGE",
            description=f"Execution plan hash changed from {baseline.typical_plan_hash[:10]}... to {latest.plan_hash[:10]}..."
        ))

    # Rule F: Rows scanned > 2x
    if rows_ratio >= settings.RULE_F_ROWS_MULT and latency_ratio > 1.2:
        triggered_rules.append("Rule F (Rows Scanned Surge)")
        evidences.append(RegressionEvidence(
            category="WORKLOAD",
            description=f"Rows scanned per execution increased from {baseline.median_rows_scanned:,} to {current_median_rows:,} ({rows_ratio:.1f}x)."
        ))

    # Rule G: Stale Statistics
    if stats_stale and plan_changed:
        triggered_rules.append("Rule G (Stale Optimizer Statistics)")
        evidences.append(RegressionEvidence(
            category="STATISTICS",
            description=f"Table statistics are {latest.statistics_age_days} days old (exceeds threshold of {settings.RULE_G_STALE_STATS_DAYS} days)."
        ))

    # If no rules triggered, return NORMAL
    if not triggered_rules:
        return None, []

    # Correlate Release history
    if recent_release_version:
        evidences.append(RegressionEvidence(
            category="RELEASE",
            description=f"Release {recent_release_version} occurred shortly before performance degradation."
        ))

    # Determine Severity & Confidence
    severity = "WARNING"
    if latency_ratio >= settings.RULE_C_CRITICAL_MULT or scan_strategy_degraded:
        severity = "CRITICAL"
    elif latency_ratio >= 2.0 or len(triggered_rules) >= 2:
        severity = "REGRESSION"

    confidence = "LOW"
    evidence_count = len(evidences)
    if evidence_count >= 3 or scan_strategy_degraded or (plan_changed and latency_ratio > 2.0):
        confidence = "HIGH"
    elif evidence_count >= 2:
        confidence = "MEDIUM"

    # Formulate evidence-backed likely cause phrasing
    likely_cause = "Query regression detected."
    if scan_strategy_degraded:
        if stats_stale:
            likely_cause = "Optimizer selected a Sequential Scan instead of an Index Scan likely due to stale table statistics."
        else:
            likely_cause = "Optimizer selected a Sequential Scan after index availability or schema conditions changed."
    elif plan_changed:
        likely_cause = f"Execution plan structure changed following release {recent_release_version or 'workload change'}."
    elif rows_ratio >= 2.0:
        likely_cause = "Substantial increase in rows scanned led to I/O and CPU bottleneck."
    else:
        likely_cause = f"Execution latency degraded {latency_ratio:.1f}x compared to historical baseline."

    is_pre_user_impact = bool(current_median < settings.USER_IMPACT_LATENCY_MS or severity != "CRITICAL")

    regression = Regression(
        query_id=baseline.query_id,
        organisation_id=baseline.organisation_id,
        release_id=recent_release_version,
        severity=severity,
        confidence=confidence,
        status="ACTIVE",
        baseline_median_ms=baseline.median_execution_time_ms,
        current_median_ms=round(current_median, 2),
        baseline_p95_ms=baseline.p95_execution_time_ms,
        current_p95_ms=round(current_p95, 2),
        latency_increase_factor=round(latency_ratio, 2),
        baseline_plan_hash=baseline.typical_plan_hash,
        current_plan_hash=latest.plan_hash,
        baseline_scan_type=baseline.typical_scan_type,
        current_scan_type=latest.scan_type,
        baseline_rows_scanned=baseline.median_rows_scanned,
        current_rows_scanned=current_median_rows,
        likely_cause=likely_cause,
        is_pre_user_impact=is_pre_user_impact
    )

    return regression, evidences
