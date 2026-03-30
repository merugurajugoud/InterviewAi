from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class FeedbackInDB(BaseModel):
    result_id: str
    candidate_id: str
    skill_gaps: List[str] = []
    communication_gaps: List[str] = []
    experience_gaps: List[str] = []
    improvement_suggestions: List[str] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)
    id: Optional[str] = None
