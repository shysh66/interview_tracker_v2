from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List
from models import ActivityType


# User schemas
class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# Activity schemas
class ActivityCreate(BaseModel):
    message: str = Field(..., description="Natural language activity description")


class ActivityResponse(BaseModel):
    id: int
    activity_type: ActivityType
    description: Optional[str]
    contact_person: Optional[str]
    activity_date: datetime
    created_at: datetime
    application_id: int

    class Config:
        from_attributes = True


# Job Application schemas
class JobApplicationResponse(BaseModel):
    id: int
    company: str
    position: str
    created_at: datetime
    updated_at: datetime
    activities: List[ActivityResponse] = []

    class Config:
        from_attributes = True


# Dashboard schemas
class ApplicationSummary(BaseModel):
    """Summary of a job application with latest status"""
    id: int
    company: str
    position: str
    latest_activity: ActivityType
    latest_activity_date: datetime
    total_activities: int
    created_at: datetime


class DashboardStats(BaseModel):
    """Overall statistics for the dashboard"""
    total_applications: int
    active_applications: int
    offers: int
    rejections: int
    pending_interviews: int
    applications: List[ApplicationSummary]


class ActivityStats(BaseModel):
    """Statistics by activity type"""
    activity_type: ActivityType
    count: int


# Chat response
class ChatResponse(BaseModel):
    """Response after processing a chat message"""
    success: bool
    message: str
    activity: Optional[ActivityResponse] = None
    application: Optional[JobApplicationResponse] = None
