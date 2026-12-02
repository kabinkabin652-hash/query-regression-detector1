import uuid
import json
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, timezone

def generate_uuid():
    return str(uuid.uuid4())

class Organisation(BaseModel):
    id: str
    name: str
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class User(BaseModel):
    id: str = Field(default_factory=generate_uuid)
    email: str
    role: str
    organisation_id: Optional[str] = None

class Query(BaseModel):
    id: str
    organisation_id: str
    schema_id: str = "public"
    query_fingerprint: str
    normalized_query_text: str
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class QueryExecution(BaseModel):
    id: str = Field(default_factory=generate_uuid)
    query_id: str
    organisation_id: str
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    release_id: Optional[str] = None
    change_type: Optional[str] = None
    execution_time_ms: float
    planning_time_ms: float = 0.5
    rows_returned: int = 0
    rows_scanned: int = 0
    cpu_time_ms: float = 0.0
    shared_blks_hit: int = 0
    shared_blks_read: int = 0
    index_name: Optional[str] = None
    index_used: bool = True
    statistics_version: str = "v1.0"
    statistics_age_days: int = 1
    plan_hash: str = "default_hash"
    plan_json: Dict[str, Any] = Field(default_factory=dict)
    join_type: str = "Nested Loop"
    scan_type: str = "Index Scan"
    query_status: str = "SUCCESS"

class Release(BaseModel):
    id: str
    organisation_id: str
    version: str
    deployed_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    description: Optional[str] = None

class Regression(BaseModel):
    id: str = Field(default_factory=generate_uuid)
    query_id: str
    organisation_id: str
    release_id: Optional[str] = None
    detected_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    severity: str
    confidence: str
    status: str = "ACTIVE"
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
    is_pre_user_impact: bool = True

class RegressionEvidence(BaseModel):
    id: str = Field(default_factory=generate_uuid)
    regression_id: Optional[str] = None
    category: str
    description: str

class EvaluationResult(BaseModel):
    id: str = Field(default_factory=generate_uuid)
    scenario_id: str
    scenario_name: str
    expected_regression: bool
    detected_regression: bool
    label: str
    severity: str
    confidence: str
    evidence_summary: Optional[str] = None
    execution_time: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
