from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class InterviewData(BaseModel):
    candidate_id: str
    transcript_text: str
    file_name: Optional[str] = None
    uploaded_by: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class InterviewInDB(InterviewData):
    id: Optional[str] = None
    nlp_features: Optional[dict] = None
    processed: bool = False
