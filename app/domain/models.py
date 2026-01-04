from pydantic import BaseModel, Field
from typing import Literal, Optional
from datetime import datetime

class ReconRun(BaseModel):
    run_id: str
    started_at: datetime
    finished_at: Optional[datetime] = None
    status: Literal["RUNNING", "SUCCESS", "FAILED"] = "RUNNING"
    triggered_by: str = "API"
    summary: dict = Field(default_factory=dict)

class Discrepancy(BaseModel):
    id: str
    run_id: str
    payment_id: str
    ledger_amount_minor: int
    payment_amount_minor: int
    currency: str
    delta_minor: int
    reason: str
    status: Literal["OPEN", "RESOLVED"] = "OPEN"
    created_at: datetime
    resolved_at: Optional[datetime] = None
    resolved_by: Optional[str] = None
    notes: Optional[str] = None
