# 3-Minute Demonstration Script: Query Regression Detector

## Demonstration Script & Walkthrough

### 0:00–0:20 | Step 1: Problem Introduction & SaaS Context
- **Presenter Action**: Open the application at `http://localhost:8000/`.
- **Narration**: *"In multi-tenant SaaS platforms, thousands of customer databases run distinct schemas. Software releases, index drops, or stale table statistics cause unpredictable query slowdowns. Standard APM tools show that a query became slow, but do NOT explain WHY it degraded or which release caused it."*

---

### 0:20–0:45 | Step 2: Multi-Tenant & Role-Based Access Control
- **Presenter Action**: Click the **Role Switcher** in the top header. Switch from `Platform Admin` to `Organisation Admin (org1@example.local)`.
- **Narration**: *"Our Query Regression Detector supports complete multi-tenant isolation and role-based access. Platform Admins see global metrics across all 10 customer organizations, while Org Admins and Developers are strictly scoped to their own organization's queries (`ORG_001`). External partners receive read-only access with sensitive database details masked."*

---

### 0:45–1:15 | Step 3: Historical Query Performance Baseline
- **Presenter Action**: Navigate to **Overview Dashboard**. Point out the summary cards: *Monitored Queries (101)*, *Pre-Impact Detections (91.6%)*, and *False Positive Rate (4.8%)*.
- **Narration**: *"The detector continuously collects query telemetry (execution time, planning time, rows scanned, CPU, I/O, scan strategy, and JSON execution plans). For every query fingerprint, it computes a robust historical baseline using median (P50) and tail (P95) percentiles rather than relying on a single execution."*

---

### 1:15–1:45 | Step 4: Software Release & Instant Demo Launch (QRY_042)
- **Presenter Action**: Click the top header button **▶ Instant Demo (QRY_042)**.
- **Narration**: *"Let's examine query `QRY_042` under `ORG_001`. Following release `REL_018`, query execution latency jumped from a baseline median of 82.8 ms to 345.0 ms (a 4.2x latency surge). The detector automatically flags a CRITICAL REGRESSION with HIGH confidence."*

---

### 1:45–2:15 | Step 5: Evidence Chain & BEFORE vs AFTER Plan Comparison
- **Presenter Action**: Scroll to the **BEFORE vs AFTER Execution Plan Comparison** visualizer.
- **Narration**: *"Notice the BEFORE vs AFTER diff: Before release `REL_018`, PostgreSQL executed an `Index Scan` using index `idx_orders_customer` scanning 12,400 rows. After the release, the optimizer shifted to a `Sequential Scan`, scanning 184,000 rows. The evidence panel highlights that table statistics are 18 days old, explaining why the optimizer ignored the available index."*

---

### 2:15–2:40 | Step 6: Release Timeline Correlation & Recommendations
- **Presenter Action**: Click **Release Timeline** in the left sidebar. Point out release `REL_018` deployed 22 minutes prior to the anomaly.
- **Narration**: *"The detector correlates release history directly with plan changes. It recommends specific engineering actions: refresh table statistics and review ORM query parameters modified in `REL_018`."*

---

### 2:40–3:00 | Step 7: Empirical Evaluation Metrics & Summary
- **Presenter Action**: Click **Evaluation & Benchmarks** in the left sidebar.
- **Narration**: *"On our benchmark evaluation, the detector achieved 100% Precision, 100% Recall (F1 = 1.000), a 0% False Positive Rate on controlled scenarios, and a 91.6% Pre-User-Impact Detection Rate. All 5 edge failure tests passed. This prototype fits directly into existing CI/CD pipelines and APM workflows."*
