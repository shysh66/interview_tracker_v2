from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List
from datetime import datetime

from database import get_db, init_db
from models import User, JobApplication, Activity, ActivityType
from schemas import (
    UserCreate,
    UserLogin,
    UserResponse,
    Token,
    ActivityCreate,
    ActivityResponse,
    JobApplicationResponse,
    DashboardStats,
    ApplicationSummary,
    ChatResponse,
    ActivityStats,
)
from auth import (
    get_password_hash,
    authenticate_user,
    create_access_token,
    get_current_user,
)
from nlp_extractor import ActivityExtractor

# Initialize FastAPI app
app = FastAPI(
    title="Interview Tracker API",
    description="API for tracking job application activities",
    version="1.0.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # Vite and React default ports
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize NLP extractor
extractor = ActivityExtractor()


@app.on_event("startup")
def on_startup():
    """Initialize database on startup"""
    init_db()


# Health check
@app.get("/")
def health_check():
    return {"status": "healthy", "message": "Interview Tracker API"}


# Authentication endpoints
@app.post("/auth/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    # Check if username already exists
    if db.query(User).filter(User.username == user_data.username).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered",
        )

    # Check if email already exists
    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # Create new user
    hashed_password = get_password_hash(user_data.password)
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=hashed_password,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Create access token
    access_token = create_access_token(data={"sub": new_user.id})

    return Token(
        access_token=access_token,
        user=UserResponse.from_orm(new_user)
    )


@app.post("/auth/login", response_model=Token)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """Login user"""
    user = authenticate_user(db, credentials.username, credentials.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )

    # Create access token
    access_token = create_access_token(data={"sub": user.id})

    return Token(
        access_token=access_token,
        user=UserResponse.from_orm(user)
    )


@app.get("/auth/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return UserResponse.from_orm(current_user)


# Activity endpoints
@app.post("/activities", response_model=ChatResponse)
def create_activity(
    activity_data: ActivityCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Create a new activity from natural language input
    This is the main chat interface endpoint
    """
    # Extract information from the message
    extracted = extractor.extract(activity_data.message)

    # Validate required fields
    if not extracted.get("company"):
        return ChatResponse(
            success=False,
            message="I couldn't identify the company name. Could you please specify it more clearly?",
        )

    # Find or create job application
    application = (
        db.query(JobApplication)
        .filter(
            JobApplication.user_id == current_user.id,
            JobApplication.company.ilike(f"%{extracted['company']}%"),
        )
        .first()
    )

    if not application:
        # Create new application
        application = JobApplication(
            user_id=current_user.id,
            company=extracted["company"],
            position=extracted.get("position") or "Unknown Position",
        )
        db.add(application)
        db.commit()
        db.refresh(application)
    elif extracted.get("position") and application.position == "Unknown Position":
        # Update position if we now have it
        application.position = extracted["position"]
        db.commit()

    # Create activity
    new_activity = Activity(
        user_id=current_user.id,
        application_id=application.id,
        activity_type=extracted["activity_type"],
        description=activity_data.message,
        contact_person=extracted.get("contact_person"),
        activity_date=extracted["date"],
    )
    db.add(new_activity)
    db.commit()
    db.refresh(new_activity)

    # Update application updated_at
    application.updated_at = datetime.utcnow()
    db.commit()

    # Prepare response message
    response_msg = f"Got it! I've recorded that you {extracted['activity_type'].value.replace('_', ' ')} "
    response_msg += f"at {extracted['company']} for {extracted.get('position') or 'the position'} "
    response_msg += f"on {extracted['date'].strftime('%B %d, %Y')}."

    return ChatResponse(
        success=True,
        message=response_msg,
        activity=ActivityResponse.from_orm(new_activity),
        application=JobApplicationResponse.from_orm(application),
    )


@app.get("/activities", response_model=List[ActivityResponse])
def list_activities(
    skip: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get all activities for current user"""
    activities = (
        db.query(Activity)
        .filter(Activity.user_id == current_user.id)
        .order_by(desc(Activity.activity_date))
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [ActivityResponse.from_orm(a) for a in activities]


# Job Application endpoints
@app.get("/applications", response_model=List[JobApplicationResponse])
def list_applications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get all job applications for current user"""
    applications = (
        db.query(JobApplication)
        .filter(JobApplication.user_id == current_user.id)
        .order_by(desc(JobApplication.updated_at))
        .all()
    )
    return [JobApplicationResponse.from_orm(app) for app in applications]


@app.get("/applications/{application_id}", response_model=JobApplicationResponse)
def get_application(
    application_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get a specific job application with all activities"""
    application = (
        db.query(JobApplication)
        .filter(
            JobApplication.id == application_id,
            JobApplication.user_id == current_user.id,
        )
        .first()
    )
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )
    return JobApplicationResponse.from_orm(application)


# Dashboard endpoints
@app.get("/dashboard/stats", response_model=DashboardStats)
def get_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get dashboard statistics and application summaries"""
    # Get all applications with their activities
    applications = (
        db.query(JobApplication)
        .filter(JobApplication.user_id == current_user.id)
        .order_by(desc(JobApplication.updated_at))
        .all()
    )

    total_applications = len(applications)
    offers = 0
    rejections = 0
    active_applications = 0
    pending_interviews = 0

    application_summaries = []

    for app in applications:
        # Get latest activity
        latest_activity = (
            db.query(Activity)
            .filter(Activity.application_id == app.id)
            .order_by(desc(Activity.activity_date))
            .first()
        )

        if latest_activity:
            activity_type = latest_activity.activity_type

            # Count stats
            if activity_type == ActivityType.OFFER:
                offers += 1
            elif activity_type == ActivityType.REJECTION:
                rejections += 1
            elif activity_type in [
                ActivityType.SCREENING_INTERVIEW,
                ActivityType.TECHNICAL_INTERVIEW,
                ActivityType.DIRECTOR_VP_INTERVIEW,
                ActivityType.HR_INTERVIEW,
            ]:
                pending_interviews += 1
                active_applications += 1
            elif activity_type not in [ActivityType.OFFER, ActivityType.REJECTION]:
                active_applications += 1

            # Create summary
            total_activities = (
                db.query(func.count(Activity.id))
                .filter(Activity.application_id == app.id)
                .scalar()
            )

            application_summaries.append(
                ApplicationSummary(
                    id=app.id,
                    company=app.company,
                    position=app.position,
                    latest_activity=activity_type,
                    latest_activity_date=latest_activity.activity_date,
                    total_activities=total_activities,
                    created_at=app.created_at,
                )
            )

    return DashboardStats(
        total_applications=total_applications,
        active_applications=active_applications,
        offers=offers,
        rejections=rejections,
        pending_interviews=pending_interviews,
        applications=application_summaries,
    )


@app.get("/dashboard/activity-stats", response_model=List[ActivityStats])
def get_activity_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get statistics grouped by activity type"""
    stats = (
        db.query(
            Activity.activity_type,
            func.count(Activity.id).label("count")
        )
        .filter(Activity.user_id == current_user.id)
        .group_by(Activity.activity_type)
        .all()
    )

    return [
        ActivityStats(activity_type=activity_type, count=count)
        for activity_type, count in stats
    ]


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
