from typing import List
from fastapi import APIRouter, Body, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.learning import LearningPath
from app.models.user import User
from app.schemas.week import (
    CompleteReviewRequest,
    CourseWeekHistoryOut,
    CurriculumWeekOut,
    GenerateCurrentWeekRequest,
)
from app.services.week_service import (
    complete_week_review,
    generate_current_week,
    get_active_week,
    get_course_weeks_history,
    release_next_week,
)

router = APIRouter(prefix="/api", tags=["curriculum-weeks"])


@router.get("/courses")
def list_courses_with_active_week(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    courses = db.query(LearningPath).order_by(LearningPath.order_index.asc()).all()
    out = []
    for c in courses:
        active = get_active_week(db, current_user.id, c.id)
        if not active:
            active = generate_current_week(db, current_user, str(c.id), max_weeks=1, include_future_weeks=False, use_gemini=False)
        out.append(
            {
                "course_id": c.id,
                "course_slug": c.slug,
                "title": c.title,
                "category": c.category,
                "active_week": CurriculumWeekOut.model_validate(active),
            }
        )
    return out


@router.get("/courses/{course_id}/weeks/current", response_model=CurriculumWeekOut)
def get_course_current_week(
    course_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return generate_current_week(db, current_user, course_id, max_weeks=1, include_future_weeks=False, use_gemini=False)


@router.post("/courses/{course_id}/weeks/generate-current", response_model=CurriculumWeekOut)
def generate_course_current_week(
    course_id: str,
    payload: GenerateCurrentWeekRequest = Body(default_factory=GenerateCurrentWeekRequest),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.weeks is not None and payload.weeks != 1:
        raise HTTPException(status_code=400, detail="Only one week can be generated at a time (weeks=1).")
    if payload.max_weeks != 1 or payload.include_future_weeks:
        raise HTTPException(status_code=400, detail="Only one week can be generated at a time (max_weeks=1).")
    return generate_current_week(
        db=db,
        user=current_user,
        course_ref=course_id,
        max_weeks=1,
        include_future_weeks=False,
    )


@router.post("/weeks/{week_id}/complete-review", response_model=CurriculumWeekOut)
def complete_curriculum_week_review(
    week_id: int,
    payload: CompleteReviewRequest = Body(default_factory=CompleteReviewRequest),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return complete_week_review(db, current_user, week_id, payload.review_notes)


@router.post("/weeks/{week_id}/release-next", response_model=CurriculumWeekOut)
def release_next_curriculum_week(
    week_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return release_next_week(db, current_user, week_id)


@router.get("/courses/{course_id}/weeks/history", response_model=CourseWeekHistoryOut)
def get_course_week_history(
    course_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_course_weeks_history(db, current_user, course_id)

