from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class User(BaseModel):
    """User data model"""
    id: int
    username: str
    email: str
    full_name: str
    phone: Optional[str] = None
    created_at: datetime
    status: str = Field(default="active", pattern="^(active|inactive|suspended)$")
