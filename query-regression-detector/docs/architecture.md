# System Architecture: Multi-Tenant SaaS Query Regression Detector

## Overview

The Multi-Tenant SaaS Query Regression Detector is designed to identify execution plan and latency regressions across thousands of isolated database schemas operating on a multi-tenant platform. Rather than replacing existing monitoring systems, it integrates directly into monitoring pipelines, slow-query logs, and CI/CD release workflows.

## Pipeline Architecture

```
Database / Query Telemetry (PG EXPLAIN JSON)
                 |
                 v
       Data Collection Layer
                 |
                 v
   Normalization & Query Fingerprinting
                 |
                 v
          Baseline Builder
                 |
                 v
       Plan Comparison Engine
                 |
                 v
    Regression Detection Engine (Rules A-G)
                 |
                 v
     Root Cause & Evidence Engine
                 |
                 v
     Severity & Priority Classifier
                 |
                 v
           FastAPI REST API
                 |
                 v
   Multi-Tenant Role-Based Dashboard
```

## Architectural Components

### 1. Data Collection & Normalization Layer
- **Input**: Query execution telemetry containing query fingerprint, execution time, planning time, rows returned/scanned, CPU/IO metrics, index usage, statistics snapshot age, release ID, and raw/JSON PostgreSQL `EXPLAIN` plans.
- **Normalization**: Strips literal values and parameters from SQL queries, computes a SHA-256 fingerprint hash, and anonymizes customer/tenant data.

### 2. Baseline Builder Engine
Computes robust baseline statistics from historical execution windows:
- **P50 (Median) Latency**, **P95**, and **P99 Tail Latency**
- **Median Rows Scanned** and **Median CPU / I/O Read Metrics**
- **Typical Execution Plan Hash**, **Typical Scan Strategy**, and **Typical Join Strategy**
- **Historical Index Usage Rate**

### 3. Plan Comparison Engine
Compares BEFORE (baseline / pre-release) execution state vs AFTER (post-release / current) state:
- Identifies plan hash mutations.
- Detects scan strategy degradation (e.g., `Index Scan` -> `Sequential Scan`).
- Detects join strategy transitions (e.g., `Nested Loop` -> `Hash Join`).
- Measures delta in rows scanned and block I/O reads.

### 4. Transparent Rule-Based Detection Engine (Rules A-G)
- **Rule A**: Execution time > 2.0x baseline AND absolute latency increase > 100 ms => `REGRESSION`
- **Rule B**: P95 tail latency increase > 50% => `WARNING` / `REGRESSION`
- **Rule C**: Execution time > 3.0x baseline => `CRITICAL`
- **Rule D**: Plan hash changed AND execution time increased > 50% => High Confidence Regression
- **Rule E**: Scan strategy degraded from `Index Scan` to `Sequential Scan` AND latency increased => High Confidence Regression
- **Rule F**: Rows scanned > 2.0x baseline AND latency increased => Data volume / scan surge evidence
- **Rule G**: Table statistics age >= 14 days AND execution plan changed => Stale statistics alert

### 5. Evidence & Root Cause Engine
Generates human-understandable rationale for every alert with cautious phrasing:
- *"Optimizer selected a Sequential Scan instead of an Index Scan likely due to stale table statistics."*
- *"Execution plan structure changed following release REL_018."*

### 6. Multi-Tenant Role-Based Access Control (RBAC)
- **Platform Admin**: Cross-tenant visibility, platform-wide metrics, global regression dashboard.
- **Organisation Admin**: Tenant-scoped view of queries, regressions, and releases.
- **Developer**: Detailed evidence, plan comparison, and recommended actions.
- **External Partner / Read-Only**: Restricted query visibility with sensitive database details masked.

## Privacy & Data Minimization
- **Strict Data Minimization**: No personal names, emails, phone numbers, IP addresses, or raw user content stored.
- **Anonymized Identifiers**: Organizations identified via synthetic tags (`ORG_001`, `ORG_002`).
- **Normalized Queries**: Queries parameterized before storage (`WHERE customer_id = $1`).
