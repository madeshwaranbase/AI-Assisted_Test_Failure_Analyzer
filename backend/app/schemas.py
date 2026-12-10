from datetime import datetime
from pydantic import BaseModel, Field

class AnalysisOut(BaseModel):
    id: int
    filename: str
    framework: str
    test_name: str
    status: str
    category: str
    root_cause: str
    confidence: float
    recommendation: str
    evidence: dict
    provider: str
    created_at: datetime
    model_config = {"from_attributes": True}

class JiraDraft(BaseModel):
    summary: str
    description: str
    issue_type: str = "Bug"
    status: str = "DRAFT"
