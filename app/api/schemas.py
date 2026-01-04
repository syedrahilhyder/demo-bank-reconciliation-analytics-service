from pydantic import BaseModel, Field
from typing import Optional

class RunRequest(BaseModel):
    paymentIds: list[str] = Field(min_length=1)
    triggeredBy: Optional[str] = "API"

class ResolveRequest(BaseModel):
    resolvedBy: str
    notes: Optional[str] = None
