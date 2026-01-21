from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

Base = declarative_base()


class ActivityType(str, enum.Enum):
    FOUND_POSITION = "found_position"
    SENT_CV = "sent_cv"
    CV_FORWARDED = "cv_forwarded"
    SCREENING_INTERVIEW = "screening_interview"
    TECHNICAL_INTERVIEW = "technical_interview"
    DIRECTOR_VP_INTERVIEW = "director_vp_interview"
    HR_INTERVIEW = "hr_interview"
    REFERENCES_CHECK = "references_check"
    OFFER = "offer"
    REJECTION = "rejection"
    OTHER = "other"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    applications = relationship("JobApplication", back_populates="user", cascade="all, delete-orphan")
    activities = relationship("Activity", back_populates="user", cascade="all, delete-orphan")


class JobApplication(Base):
    __tablename__ = "job_applications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    company = Column(String, nullable=False, index=True)
    position = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="applications")
    activities = relationship("Activity", back_populates="application", cascade="all, delete-orphan")


class Activity(Base):
    __tablename__ = "activities"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    application_id = Column(Integer, ForeignKey("job_applications.id"), nullable=False)
    activity_type = Column(SQLEnum(ActivityType), nullable=False)
    description = Column(String, nullable=True)  # Original user input
    contact_person = Column(String, nullable=True)  # e.g., "Shira", "Ohad, the CTO"
    activity_date = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="activities")
    application = relationship("JobApplication", back_populates="activities")
