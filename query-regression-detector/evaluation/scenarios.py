"""
Evaluation scenarios A-F for controlled experimentation:
Scenario A: Index removed
Scenario B: Statistics become stale
Scenario C: Query plan changes (Index Scan -> Seq Scan)
Scenario D: Workload increases proportionally
Scenario E: Software release introduces query regression
Scenario F: No regression (normal performance)
"""

SCENARIOS = [
    {
        "id": "SCEN_A",
        "name": "Scenario A: Index removed",
        "expected_regression": True,
        "description": "Index idx_orders_customer dropped, query falls back to Sequential Scan with 4.5x latency increase.",
        "params": {"latency_mult": 4.5, "scan": "Sequential Scan", "plan_changed": True, "rows_mult": 12.0, "stats_age": 2}
    },
    {
        "id": "SCEN_B",
        "name": "Scenario B: Statistics become stale",
        "expected_regression": True,
        "description": "Table statistics are 24 days old. Optimizer chooses inefficient plan with 2.8x latency increase.",
        "params": {"latency_mult": 2.8, "scan": "Sequential Scan", "plan_changed": True, "rows_mult": 4.0, "stats_age": 24}
    },
    {
        "id": "SCEN_C",
        "name": "Scenario C: Query plan changes",
        "expected_regression": True,
        "description": "Join strategy changed from Nested Loop to Hash Join causing 3.2x latency spike.",
        "params": {"latency_mult": 3.2, "scan": "Bitmap Scan", "plan_changed": True, "rows_mult": 2.5, "stats_age": 4}
    },
    {
        "id": "SCEN_D",
        "name": "Scenario D: Workload increases",
        "expected_regression": False, # Workload increase, not query plan regression
        "description": "Rows requested increased 5x, latency increased 4.8x proportionally without plan change.",
        "params": {"latency_mult": 4.8, "scan": "Index Scan", "plan_changed": False, "rows_mult": 5.0, "stats_age": 3}
    },
    {
        "id": "SCEN_E",
        "name": "Scenario E: Release introduces regression",
        "expected_regression": True,
        "description": "Release REL_018 introduced N+1 query issue, latency increased 5.1x.",
        "params": {"latency_mult": 5.1, "scan": "Sequential Scan", "plan_changed": True, "rows_mult": 15.0, "stats_age": 5, "release": "REL_018"}
    },
    {
        "id": "SCEN_F",
        "name": "Scenario F: No regression",
        "expected_regression": False,
        "description": "Normal query execution telemetry variation (+5% latency).",
        "params": {"latency_mult": 1.05, "scan": "Index Scan", "plan_changed": False, "rows_mult": 1.0, "stats_age": 1}
    }
]
