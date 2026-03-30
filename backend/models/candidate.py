from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class CandidateProfile(BaseModel):
    name: str
    email: str
    skills: List[str] = []
    experience_years: float = 0.0
    education: str = ""
    job_role: str = ""
    uploaded_by: Optional[str] = None  # recruiter user_id
    created_at: datetime = Field(default_factory=datetime.utcnow)


class CandidateInDB(CandidateProfile):
    id: Optional[str] = None
    interview_id: Optional[str] = None
