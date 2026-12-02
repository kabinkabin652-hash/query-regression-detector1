from pydantic import BaseModel, Field
from typing import List, Optional, Any, Dict
from datetime import datetime

class OrganisationSchema(BaseModel):
    id: str
    name: str
    created_at: datetime
    class Config:
        from_attributes = True

class UserSchema(BaseModel):
    id: str
    email: str
    role: str
    organisation_id: Optional[str] = None
    class Config:
        from_attributes = True

class QuerySchema(BaseModel):
    id: str
    organisation_id: str
    schema_id: str
    query_fingerprint: str
    normalized_query_text: str
    created_at: datetime
    class Config:
        from_attributes = True

class QueryExecutionSchema(BaseModel):
    id: str
    query_id: str
    organisation_id: str
    timestamp: datetime
    release_id: Optional[str] = None
    change_type: Optional[str] = None
    execution_time_ms: float
    planning_time_ms: float
    rows_returned: int
    rows_scanned: int
    cpu_time_ms: float
    shared_blks_hit: int
    shared_blks_read: int
    index_name: Optional[str] = None
    index_used: bool
    statistics_version: str
    statistics_age_days: int
    plan_hash: str
    plan_json: Dict[str, Any]
    join_type: str
    scan_type: str
    query_status: str
    class Config:
        from_attributes = True

class BaselineSchema(BaseModel):
    query_id: str
    organisation_id: str
    sample_count: int
    median_execution_time_ms: float
    p95_execution_time_ms: float
    p99_execution_time_ms: float
    median_rows_scanned: int
    median_cpu_time_ms: float
    median_shared_blks_hit: int
    median_shared_blks_read: int
    typical_plan_hash: str
    typical_scan_type: str
    typical_join_type: str
    index_usage_rate: float

class EvidenceSchema(BaseModel):
    id: str
    category: str
    description: str
    class Config:
        from_attributes = True

class RegressionSchema(BaseModel):
    id: str
    query_id: str
    organisation_id: str
    release_id: Optional[str] = None
    detected_at: datetime
    severity: str
    confidence: str
    status: str
    baseline_median_ms: float
    current_median_ms: float
    baseline_p95_ms: float
    current_p95_ms: float
    latency_increase_factor: float
    baseline_plan_hash: Optional[str] = None
    current_plan_hash: Optional[str] = None
    baseline_scan_type: Optional[str] = None
    current_scan_type: Optional[str] = None
    baseline_rows_scanned: Optional[int] = None
    current_rows_scanned: Optional[int] = None
    likely_cause: str
    is_pre_user_impact: bool
    evidences: List[EvidenceSchema] = []
    class Config:
        from_attributes = True

class ComparisonSchema(BaseModel):
    query_id: str
    organisation_id: str
    before_execution: Optional[QueryExecutionSchema] = None
    after_execution: Optional[QueryExecutionSchema] = None
    baseline: Optional[BaselineSchema] = None
    regression: Optional[RegressionSchema] = None
    plan_diff: Dict[str, Any]

class ReleaseSchema(BaseModel):
    id: str
    organisation_id: str
    version: str
    deployed_at: datetime
    description: Optional[str] = None
    class Config:
        from_attributes = True

class OrgMetricsSchema(BaseModel):
    organisation_id: str
    total_queries: int
    queries_monitored: int
    active_regressions: int
    critical_regressions: int
    regressions_prevented_pre_impact: int
    false_positive_rate: float
    detection_rate: float

class EvaluationMetricsSchema(BaseModel):
    precision: float
    recall: float
    f1_score: float
    false_positive_rate: float
    false_negative_rate: float
    detection_rate: float
    pre_impact_detection_rate: float
    mean_detection_delay_sec: float
    scenarios_tested: int
