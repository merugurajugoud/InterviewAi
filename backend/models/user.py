from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, timezone


import re

from pydantic import BaseModel, Field, EmailStr, validator

class UserBase(BaseModel):
    email: str
    username: str = Field(..., min_length=3, max_length=50)
    role: str  # "admin" or "candidate"

    @validator("email")
    def validate_email(cls, v):
        if not re.match(r"^[^\s@]+@[^\s@]+\.[^\s@]+$", v):
            raise ValueError("Invalid email format")
        return v
        
    @validator("role")
    def validate_role(cls, v):
        if v not in ("admin", "candidate"):
            raise ValueError("Role must be 'admin' or 'candidate'")
        return v

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"
        
    @property
    def is_candidate(self) -> bool:
        return self.role == "candidate"


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)


class UserLogin(BaseModel):
    email: str
    password: str


class UserInDB(UserBase):
    id: Optional[str] = None
    hashed_password: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class UserResponse(UserBase):
    id: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
