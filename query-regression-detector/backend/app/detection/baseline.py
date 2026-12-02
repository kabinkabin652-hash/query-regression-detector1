import numpy as np
from typing import List, Optional
from app.models.domain import QueryExecution
from app.schemas.schemas import BaselineSchema

def calculate_baseline(query_id: str, executions: List[QueryExecution]) -> Optional[BaselineSchema]:
    """
    Calculates robust baseline metrics from a historical window of query executions.
    Ignores extreme transient outliers or relies on percentiles (P50, P95, P99).
    """
    if not executions:
        return None

    # Filter normal baseline executions (e.g. prior to regression or normal tag if available)
    # For general baseline, take historical executions
    exec_times = [e.execution_time_ms for e in executions]
    rows_scanned = [e.rows_scanned for e in executions]
    cpu_times = [e.cpu_time_ms for e in executions]
    blks_hit = [e.shared_blks_hit for e in executions]
    blks_read = [e.shared_blks_read for e in executions]

    # Calculate percentiles
    median_time = float(np.median(exec_times))
    p95_time = float(np.percentile(exec_times, 95))
    p99_time = float(np.percentile(exec_times, 99))
    
    median_rows = int(np.median(rows_scanned))
    median_cpu = float(np.median(cpu_times))
    median_hit = int(np.median(blks_hit))
    median_read = int(np.median(blks_read))

    # Frequency analysis for plan hash, scan type, join type
    plan_hashes = [e.plan_hash for e in executions if e.plan_hash]
    scan_types = [e.scan_type for e in executions if e.scan_type]
    join_types = [e.join_type for e in executions if e.join_type]
    index_used_counts = [1 if e.index_used else 0 for e in executions]

    typical_plan_hash = max(set(plan_hashes), key=plan_hashes.count) if plan_hashes else "unknown"
    typical_scan_type = max(set(scan_types), key=scan_types.count) if scan_types else "Index Scan"
    typical_join_type = max(set(join_types), key=join_types.count) if join_types else "Nested Loop"
    index_usage_rate = float(sum(index_used_counts) / len(index_used_counts)) if index_used_counts else 1.0

    return BaselineSchema(
        query_id=query_id,
        organisation_id=executions[0].organisation_id,
        sample_count=len(executions),
        median_execution_time_ms=round(median_time, 2),
        p95_execution_time_ms=round(p95_time, 2),
        p99_execution_time_ms=round(p99_time, 2),
        median_rows_scanned=median_rows,
        median_cpu_time_ms=round(median_cpu, 2),
        median_shared_blks_hit=median_hit,
        median_shared_blks_read=median_read,
        typical_plan_hash=typical_plan_hash,
        typical_scan_type=typical_scan_type,
        typical_join_type=typical_join_type,
        index_usage_rate=round(index_usage_rate, 2)
    )
