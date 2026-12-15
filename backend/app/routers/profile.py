from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, hash_password, verify_password
from app.models.learning import DailyTask, TopicProgress
from app.models.user import User, UserPreferences
from app.models.workspace import Assignment, CalendarEvent, Project, StudySession
from app.schemas.all_schemas import (
    OnboardingRequest,
    PasswordChangeRequest,
    PreferencesUpdateRequest,
    ProfileUpdateRequest,
    UserOut,
)
from app.services.ai_engine import generate_daily_learning_plan

router = APIRouter(prefix="/api/profile", tags=["profile"])


@router.post("/onboarding", response_model=UserOut)
def complete_onboarding(
    payload: OnboardingRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    prefs = db.query(UserPreferences).filter(UserPreferences.user_id == current_user.id).first()
    if not prefs:
        prefs = UserPreferences(user_id=current_user.id)
        db.add(prefs)

    prefs.programming_experience = payload.programming_experience
    prefs.preferred_languages = payload.preferred_languages
    prefs.dsa_level = payload.dsa_level
    prefs.gate_status = payload.gate_status
    prefs.placement_goals = payload.placement_goals
    prefs.learning_preferences = payload.learning_preferences
    prefs.daily_study_hours = payload.daily_study_hours
    prefs.onboarding_completed = True

    current_user.preferred_languages = payload.preferred_languages
    if "GATE" in payload.gate_status:
        current_user.current_phase = f"{payload.dsa_level} DSA + {payload.gate_status}"
    else:
        current_user.current_phase = f"{payload.programming_experience} Track • {payload.placement_goals}"

    db.commit()
    db.refresh(current_user)

    # Generate initial personalized daily mission from onboarding answers
    generate_daily_learning_plan(db, current_user, force_regenerate=True)
    db.refresh(current_user)
    return UserOut.model_validate(current_user)


@router.patch("/me", response_model=UserOut)
def update_profile(
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(current_user, field, value)
    db.commit()
    db.refresh(current_user)
    return UserOut.model_validate(current_user)


@router.patch("/preferences", response_model=UserOut)
def update_preferences(
    payload: PreferencesUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    prefs = db.query(UserPreferences).filter(UserPreferences.user_id == current_user.id).first()
    if not prefs:
        prefs = UserPreferences(user_id=current_user.id)
        db.add(prefs)

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(prefs, field, value)
    if payload.preferred_languages is not None:
        current_user.preferred_languages = payload.preferred_languages
    db.commit()
    db.refresh(current_user)
    return UserOut.model_validate(current_user)


@router.post("/change-password")
def change_password(
    payload: PasswordChangeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(payload.current_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Current password is incorrect.")
    current_user.hashed_password = hash_password(payload.new_password)
    db.commit()
    return {"message": "Password updated successfully."}


@router.get("/export")
def export_user_data(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    prefs = db.query(UserPreferences).filter(UserPreferences.user_id == current_user.id).first()
    progress = db.query(TopicProgress).filter(TopicProgress.user_id == current_user.id).all()
    tasks = db.query(DailyTask).filter(DailyTask.user_id == current_user.id).all()
    assignments = db.query(Assignment).filter(Assignment.user_id == current_user.id).all()
    projects = db.query(Project).filter(Project.user_id == current_user.id).all()
    sessions = db.query(StudySession).filter(StudySession.user_id == current_user.id).all()
    events = db.query(CalendarEvent).filter(CalendarEvent.user_id == current_user.id).all()

    return {
        "user": {
            "full_name": current_user.full_name,
            "email": current_user.email,
            "education_level": current_user.education_level,
            "learning_goals": current_user.learning_goals,
            "preferred_languages": current_user.preferred_languages,
            "current_phase": current_user.current_phase,
            "streak_days": current_user.streak_days,
        },
        "preferences": {
            "programming_experience": prefs.programming_experience if prefs else None,
            "dsa_level": prefs.dsa_level if prefs else None,
            "gate_status": prefs.gate_status if prefs else None,
            "placement_goals": prefs.placement_goals if prefs else None,
            "daily_study_hours": prefs.daily_study_hours if prefs else None,
        },
        "topic_progress": [
            {"topic_id": p.topic_id, "status": p.status, "completion_percent": p.completion_percent, "notes": p.notes, "assessment_score": p.assessment_score}
            for p in progress
        ],
        "daily_tasks": [
            {"date": t.scheduled_date, "subject": t.subject, "title": t.title, "status": t.status, "notes": t.notes}
            for t in tasks
        ],
        "assignments": [
            {"title": a.title, "subject": a.subject, "status": a.status, "due_date": a.due_date}
            for a in assignments
        ],
        "projects": [
            {"title": pr.title, "category": pr.category, "status": pr.status, "completion_percent": pr.completion_percent, "github_url": pr.github_url}
            for pr in projects
        ],
        "study_sessions": [
            {"date": s.date, "subject": s.subject, "duration_minutes": s.duration_minutes, "problems_solved": s.problems_solved}
            for s in sessions
        ],
        "calendar_events": [
            {"title": c.title, "type": c.event_type, "date": c.date, "start_time": c.start_time, "end_time": c.end_time}
            for c in events
        ],
    }
