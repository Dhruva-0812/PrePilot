from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.learning import DailyTask
from app.models.user import User
from app.models.workspace import StudySession
from app.routers.learning import _update_streak
from app.schemas.all_schemas import (
    DailyTaskCreateRequest,
    DailyTaskOut,
    DailyTaskUpdateRequest,
    ManualReviewRequest,
)
from app.services.ai_engine import generate_daily_learning_plan

router = APIRouter(prefix="/api/tasks", tags=["daily-tasks"])


@router.get("/today")
def get_today_tasks(
    date: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    plan = generate_daily_learning_plan(db, current_user, target_date=date, force_regenerate=False)
    return {
        "date": plan["date"],
        "adaptation_summary": plan["adaptation_summary"],
        "tasks": [DailyTaskOut.model_validate(t) for t in plan["tasks"]],
    }


@router.post("/generate")
def regenerate_today_tasks(
    date: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    plan = generate_daily_learning_plan(db, current_user, target_date=date, force_regenerate=True)
    return {
        "date": plan["date"],
        "adaptation_summary": plan["adaptation_summary"],
        "tasks": [DailyTaskOut.model_validate(t) for t in plan["tasks"]],
    }


@router.post("", response_model=DailyTaskOut)
def create_custom_task(
    payload: DailyTaskCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    date_str = payload.scheduled_date or datetime.now(timezone.utc).date().isoformat()
    task = DailyTask(
        user_id=current_user.id,
        scheduled_date=date_str,
        subject=payload.subject,
        title=payload.title,
        topic_name=payload.topic_name,
        estimated_minutes=payload.estimated_minutes,
        difficulty=payload.difficulty,
        status="pending",
        is_ai_generated=False,
        ai_rationale="Added manually by learner.",
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.patch("/{task_id}", response_model=DailyTaskOut)
def update_task(
    task_id: int,
    payload: DailyTaskUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = db.query(DailyTask).filter(DailyTask.id == task_id, DailyTask.user_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")

    was_done = task.status == "completed"
    if payload.status is not None:
        if payload.status not in ("pending", "in_progress", "completed", "needs_revision"):
            raise HTTPException(status_code=400, detail="Invalid task status.")
        task.status = payload.status
        if payload.status == "completed" and not was_done:
            task.completed_at = datetime.now(timezone.utc)
            _update_streak(current_user)
            db.add(
                StudySession(
                    user_id=current_user.id,
                    date=task.scheduled_date,
                    subject=task.subject,
                    duration_minutes=task.estimated_minutes,
                    problems_solved=2 if task.subject in ("DSA", "GATE", "Python", "C") else 1,
                    difficulty_easy=1 if task.difficulty == "Easy" else 0,
                    difficulty_medium=1 if task.difficulty == "Medium" else 0,
                    difficulty_hard=1 if task.difficulty == "Hard" else 0,
                    notes=f"Completed daily task: {task.title}",
                )
            )
    if payload.notes is not None:
        task.notes = payload.notes
    if payload.reviewed_manually is not None:
        task.reviewed_manually = payload.reviewed_manually

    db.commit()
    db.refresh(task)
    return task


@router.post("/manual-review", response_model=DailyTaskOut)
def manual_review_task(
    payload: ManualReviewRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Explicit manual task review mechanism (never auto-completes incomplete tasks)."""
    task = db.query(DailyTask).filter(DailyTask.id == payload.task_id, DailyTask.user_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")

    if payload.status not in ("pending", "in_progress", "completed", "needs_revision"):
        raise HTTPException(status_code=400, detail="Invalid review status.")

    was_done = task.status == "completed"
    task.status = payload.status
    task.reviewed_manually = True
    if payload.notes:
        task.notes = payload.notes
    if payload.status == "completed" and not was_done:
        task.completed_at = datetime.now(timezone.utc)
        _update_streak(current_user)
        db.add(
            StudySession(
                user_id=current_user.id,
                date=datetime.now(timezone.utc).date().isoformat(),
                subject=task.subject,
                duration_minutes=payload.log_minutes or task.estimated_minutes,
                problems_solved=1,
                difficulty_medium=1,
                notes=f"Manually reviewed & completed: {task.title}",
            )
        )

    db.commit()
    db.refresh(task)
    return task
