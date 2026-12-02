# Integration Workflow Guide

## Fitting into Existing Observability & Release Workflows

The Multi-Tenant SaaS Query Regression Detector fits into existing infrastructure without replacing established APM or database monitoring tools (such as Datadog, Prometheus, or pg_stat_statements).

```
+--------------------------+       +-------------------------------+
|  Existing Monitoring     |       |  CI/CD / Release Deployment  |
|  (pg_stat_statements)    |       |  (GitHub Actions / GitLab)    |
+------------+-------------+       +---------------+---------------+
             |                                     |
             v                                     v
+------------+-------------------------------------+---------------+
|               Data Collection & Analysis API                     |
|                   POST /api/v1/analysis/run                      |
+------------------------------------+-----------------------------+
                                     |
                                     v
+------------------------------------+-----------------------------+
|              Query Regression Detector Engine                     |
|           Baseline -> Plan Diff -> Evidence -> Alert             |
+------------------------------------+-----------------------------+
                                     |
                                     v
+------------------------------------+-----------------------------+
|              Actionable Alert / CI Gate Block                    |
+------------------------------------------------------------------+
```

## Integration Points

### 1. Existing Database & Monitoring Logs
- **pg_stat_statements**: Periodically dump query execution counts, total times, and rows returned into the detector via REST API (`POST /api/v1/analysis/run`).
- **PostgreSQL auto_explain**: Configure `auto_explain.log_min_duration = '100ms'` and `auto_explain.log_format = json` in PostgreSQL `postgresql.conf`. The detector ingests these JSON execution plans directly.

### 2. CI/CD Release Pipeline Gate
Integrate regression checks directly into staging deployment or canary release workflows:
```bash
# Example GitHub Actions or CI/CD Pipeline Step
curl -X POST "http://detector.internal/api/v1/analysis/run?organisation_id=ORG_001" \
  -H "x-user-email: admin@example.local"

# Query active regressions post-canary release
REGRESSIONS=$(curl -s "http://detector.internal/api/v1/regressions?organisation_id=ORG_001&severity=CRITICAL")

if [[ $REGRESSIONS != "[]" ]]; then
  echo "CRITICAL Query Plan Regression Detected! Blocking release roll-out."
  exit 1
fi
```

### 3. Database Migration & DDL Hooks
- Trigger baseline updates when schema migrations (such as `CREATE INDEX` or `DROP INDEX`) execute.
- Ingest table statistics snapshots (`pg_stat_user_tables`) after `ANALYZE` commands.

## PostgreSQL EXPLAIN JSON Format
The detector expects standard PostgreSQL JSON explain structures:
```json
[
  {
    "Plan": {
      "Node Type": "Index Scan",
      "Scan Direction": "Forward",
      "Index Name": "idx_orders_customer",
      "Relation Name": "orders",
      "Startup Cost": 0.42,
      "Total Cost": 84.50,
      "Plan Rows": 24,
      "Plan Width": 64
    },
    "Planning Time": 0.45,
    "Execution Time": 82.86
  }
]
```
