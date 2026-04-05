from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class ResultInDB(BaseModel):
    interview_id: str
    candidate_id: str
    score: float
    decision: str          # "Selected" or "Rejected"
    confidence: float
    shap_values: Optional[dict] = None
    explanations: List[str] = []
    bias_flags: Optional[dict] = None
    feature_breakdown: Optional[dict] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    id: Optional[str] = None
