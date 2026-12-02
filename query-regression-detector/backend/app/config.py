import os
from pydantic import BaseModel

class Settings(BaseModel):
    PROJECT_NAME: str = "Multi-Tenant SaaS Query Regression Detector"
    VERSION: str = "1.0.0"
    API_PREFIX: str = "/api/v1"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./query_detector.db")
    
    # Regression Thresholds (Configurable)
    RULE_A_LATENCY_MULT: float = 2.0         # Latency increase > 2x baseline
    RULE_A_ABS_INCREASE_MS: float = 100.0     # Absolute latency increase > 100ms
    RULE_B_P95_INCREASE_RATIO: float = 0.50   # P95 latency increase > 50%
    RULE_C_CRITICAL_MULT: float = 3.0        # Latency increase > 3x baseline -> CRITICAL
    RULE_D_PLAN_HASH_LATENCY_RATIO: float = 0.50 # Plan hash changed + exec time > 50%
    RULE_F_ROWS_MULT: float = 2.0            # Rows scanned increase > 2x
    RULE_G_STALE_STATS_DAYS: int = 14        # Statistics older than 14 days considered stale
    
    # Simulated User Impact Threshold (for evaluation metric)
    USER_IMPACT_LATENCY_MS: float = 300.0

settings = Settings()
