from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.learning import DailyTask, Topic, TopicProgress
from app.models.pipeline import LearningPlan, LessonExplanation, ScheduledJobLog
from app.models.user import User
from app.models.workspace import StudySession
from app.routers.learning import _update_streak
from app.schemas.all_schemas import DailyTaskOut
from app.schemas.pipeline1 import (
    LearningPlanOut,
    LessonExplanationOut,
    MasterCurriculumItemOut,
    PlanAssessmentSubmitRequest,
    ScheduledJobLogOut,
)
from app.services.daily_learning_service import (
    generate_daily_learning_plan_for_user,
    get_curriculum_with_status,
)
from app.services.scheduler_service import get_scheduler, run_daily_learning_job

router = APIRouter(prefix="/api/plans", tags=["learning-plans"])


@router.get("/curriculum", response_model=List[MasterCurriculumItemOut])
def get_master_curriculum(
    track_slug: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    items = get_curriculum_with_status(db, current_user)
    if track_slug:
        items = [it for it in items if it["track_slug"] == track_slug]
    return items


@router.get("/today")
def get_today_learning_plan(
    date: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    bundle = generate_daily_learning_plan_for_user(db, current_user, target_date=date, force_regenerate=False)
    return {
        "date": bundle["date"],
        "plan": LearningPlanOut.model_validate(bundle["plan"]),
        "lesson": LessonExplanationOut.model_validate(bundle["lesson"]) if bundle["lesson"] else None,
        "tasks": [DailyTaskOut.model_validate(t) for t in bundle["tasks"]],
    }


@router.post("/generate")
def generate_today_learning_plan(
    date: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    bundle = generate_daily_learning_plan_for_user(db, current_user, target_date=date, force_regenerate=True)
    return {
        "date": bundle["date"],
        "plan": LearningPlanOut.model_validate(bundle["plan"]),
        "lesson": LessonExplanationOut.model_validate(bundle["lesson"]) if bundle["lesson"] else None,
        "tasks": [DailyTaskOut.model_validate(t) for t in bundle["tasks"]],
    }


@router.get("/history", response_model=List[LearningPlanOut])
def list_learning_plan_history(
    limit: int = Query(default=14, ge=1, le=60),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(LearningPlan)
        .filter(LearningPlan.user_id == current_user.id)
        .order_by(LearningPlan.plan_date.desc())
        .limit(limit)
        .all()
    )


@router.get("/jobs/logs", response_model=List[ScheduledJobLogOut])
def list_scheduler_logs(
    limit: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(ScheduledJobLog)
        .filter((ScheduledJobLog.user_id == current_user.id) | (ScheduledJobLog.user_id.is_(None)))
        .order_by(ScheduledJobLog.started_at.desc())
        .limit(limit)
        .all()
    )


@router.get("/jobs/schedule")
def get_scheduler_status(current_user: User = Depends(get_current_user)):
    scheduler = get_scheduler()
    jobs = []
    if scheduler:
        for j in scheduler.get_jobs():
            jobs.append(
                {
                    "id": j.id,
                    "next_run_time": j.next_run_time.isoformat() if j.next_run_time else None,
                    "trigger": str(j.trigger),
                }
            )
    return {
        "running": bool(scheduler and scheduler.running),
        "timezone": "Asia/Kolkata",
        "jobs": jobs,
    }


@router.post("/jobs/run-daily")
def trigger_daily_scheduler_now(
    date: Optional[str] = None,
    force: bool = False,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return run_daily_learning_job(target_date=date, user_id=current_user.id, force=force, db=db)


@router.get("/{plan_id}")
def get_learning_plan_detail(
    plan_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    plan = (
        db.query(LearningPlan)
        .filter(LearningPlan.id == plan_id, LearningPlan.user_id == current_user.id)
        .first()
    )
    if not plan:
        raise HTTPException(status_code=404, detail="Learning plan not found.")
    lesson = db.query(LessonExplanation).filter(LessonExplanation.plan_id == plan.id).first()
    tasks = (
        db.query(DailyTask)
        .filter(DailyTask.user_id == current_user.id, DailyTask.scheduled_date == plan.plan_date)
        .order_by(DailyTask.id.asc())
        .all()
    )
    return {
        "plan": LearningPlanOut.model_validate(plan),
        "lesson": LessonExplanationOut.model_validate(lesson) if lesson else None,
        "tasks": [DailyTaskOut.model_validate(t) for t in tasks],
    }


@router.post("/{plan_id}/assessment")
def submit_plan_daily_assessment(
    plan_id: int,
    payload: PlanAssessmentSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    plan = (
        db.query(LearningPlan)
        .filter(LearningPlan.id == plan_id, LearningPlan.user_id == current_user.id)
        .first()
    )
    if not plan:
        raise HTTPException(status_code=404, detail="Learning plan not found.")
    lesson = db.query(LessonExplanation).filter(LessonExplanation.plan_id == plan.id).first()
    if not lesson or not lesson.daily_assessment:
        raise HTTPException(status_code=400, detail="No daily assessment attached to this plan.")

    questions = lesson.daily_assessment
    correct = 0
    results = []
    for idx, q in enumerate(questions):
        chosen = payload.answers[idx] if idx < len(payload.answers) else -1
        expected = q.get("correct_index", 0)
        is_ok = chosen == expected
        if is_ok:
            correct += 1
        results.append(
            {
                "question_index": idx,
                "chosen": chosen,
                "correct_index": expected,
                "is_correct": is_ok,
                "explanation": q.get("explanation", ""),
            }
        )

    score = int((correct / len(questions)) * 100)
    lesson.assessment_score = score
    lesson.assessment_answers = payload.answers
    plan.status = "completed" if score >= 50 else "needs_revision"

    if plan.topic_id:
        topic = db.query(Topic).filter(Topic.id == plan.topic_id).first()
        prog = (
            db.query(TopicProgress)
            .filter(TopicProgress.user_id == current_user.id, TopicProgress.topic_id == plan.topic_id)
            .first()
        )
        if not prog:
            prog = TopicProgress(user_id=current_user.id, topic_id=plan.topic_id)
            db.add(prog)
        prog.assessment_score = score
        if score >= 50:
            prog.status = "completed"
            prog.completion_percent = 100
            prog.completed_at = datetime.now(timezone.utc)
        else:
            prog.status = "needs_revision"
            prog.completion_percent = max(prog.completion_percent or 0, 50)
        if topic:
            _update_streak(current_user)

    db.add(
        StudySession(
            user_id=current_user.id,
            date=plan.plan_date,
            subject=plan.subject if plan.subject in ("GATE", "Python", "C", "DSA", "AI/ML") else "DSA",
            duration_minutes=30,
            problems_solved=correct,
            score=float(score),
            notes=f"Daily assessment for {plan.topic_title}: {score}%",
        )
    )
    db.commit()
    return {
        "score": score,
        "correct": correct,
        "total": len(questions),
        "plan_status": plan.status,
        "results": results,
    }
