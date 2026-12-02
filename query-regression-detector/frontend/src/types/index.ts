export interface User {
  email: string;
  role: string;
  organisation_id: string | null;
}

export interface Organisation {
  id: string;
  name: string;
  created_at: string;
}

export interface QueryItem {
  id: string;
  organisation_id: string;
  schema_id: string;
  query_fingerprint: string;
  normalized_query_text: string;
  created_at: string;
}

export interface Evidence {
  id: string;
  category: string;
  description: string;
}

export interface RegressionAlert {
  id: string;
  query_id: string;
  organisation_id: string;
  release_id: string | null;
  detected_at: string;
  severity: 'NORMAL' | 'WARNING' | 'REGRESSION' | 'CRITICAL';
  confidence: 'LOW' | 'MEDIUM' | 'HIGH';
  status: string;
  baseline_median_ms: number;
  current_median_ms: number;
  baseline_p95_ms: number;
  current_p95_ms: number;
  latency_increase_factor: number;
  baseline_plan_hash: string | null;
  current_plan_hash: string | null;
  baseline_scan_type: string | null;
  current_scan_type: string | null;
  baseline_rows_scanned: number | null;
  current_rows_scanned: number | null;
  likely_cause: string;
  is_pre_user_impact: boolean;
  evidences: Evidence[];
}

export interface Baseline {
  query_id: string;
  organisation_id: string;
  sample_count: number;
  median_execution_time_ms: number;
  p95_execution_time_ms: number;
  p99_execution_time_ms: number;
  median_rows_scanned: number;
  median_cpu_time_ms: number;
  median_shared_blks_hit: number;
  median_shared_blks_read: number;
  typical_plan_hash: string;
  typical_scan_type: string;
  typical_join_type: string;
  index_usage_rate: number;
}

export interface QueryExecution {
  id: string;
  query_id: string;
  organisation_id: string;
  timestamp: string;
  release_id: string | null;
  change_type: string | null;
  execution_time_ms: number;
  planning_time_ms: number;
  rows_returned: number;
  rows_scanned: number;
  cpu_time_ms: number;
  shared_blks_hit: number;
  shared_blks_read: number;
  index_name: string | null;
  index_used: boolean;
  statistics_version: string;
  statistics_age_days: number;
  plan_hash: string;
  plan_json: any;
  join_type: string;
  scan_type: string;
  query_status: string;
}

export interface ComparisonData {
  query_id: string;
  organisation_id: string;
  before_execution: QueryExecution | null;
  after_execution: QueryExecution | null;
  baseline: Baseline | null;
  regression: RegressionAlert | null;
  plan_diff: {
    before: {
      execution_time_ms: number;
      scan_type: string;
      join_type: string;
      index_name: string | null;
      index_used: boolean;
      rows_scanned: number;
      plan_hash: string;
      plan_node_type: string;
    };
    after: {
      execution_time_ms: number;
      scan_type: string;
      join_type: string;
      index_name: string | null;
      index_used: boolean;
      rows_scanned: number;
      plan_hash: string;
      plan_node_type: string;
    };
    diff: {
      latency_ratio: number;
      latency_increase_ms: number;
      plan_changed: boolean;
      scan_changed: boolean;
      join_changed: boolean;
      rows_scanned_diff: number;
    };
    explanation: string;
    recommendations: string[];
  };
}

export interface ReleaseItem {
  id: string;
  organisation_id: string;
  version: string;
  deployed_at: string;
  description: string | null;
}

export interface EvaluationMetrics {
  precision: number;
  recall: number;
  f1_score: number;
  false_positive_rate: number;
  false_negative_rate: number;
  detection_rate: number;
  pre_impact_detection_rate: number;
  mean_detection_delay_sec: number;
  scenarios_tested: number;
}

export interface TestCaseResult {
  test_id: string;
  name: string;
  description: string;
  passed: boolean;
  result_severity: string;
  evidence_summary: string[];
  likely_cause?: string;
}
