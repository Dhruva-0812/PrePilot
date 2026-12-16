from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.dsa_weekly import (
    DSAAttempt,
    DSAProblem,
    WeeklyDSAAssignment,
    WeeklyProgressReport,
)
from app.models.user import User
from app.routers.learning import _update_streak
from app.schemas.pipeline3 import (
    DSAAttemptOut,
    DSAAttemptUpdateRequest,
    DSAProblemOut,
    WeeklyDSAAssignmentOut,
    WeeklyProgressReportOut,
)
from app.services.dsa_bank_seed import seed_dsa_problem_bank
from app.services.scheduler_service import run_weekly_dsa_job, run_weekly_progress_report_job
from app.services.weekly_dsa_service import (
    generate_weekly_dsa_for_user,
    generate_weekly_report_for_user,
)

router = APIRouter(prefix="/api/dsa", tags=["weekly-dsa"])


@router.get("/problem-bank", response_model=List[DSAProblemOut])
def list_problem_bank(
    difficulty: Optional[str] = None,
    pattern: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    seed_dsa_problem_bank(db)
    q = db.query(DSAProblem)
    if difficulty:
        q = q.filter(DSAProblem.difficulty == difficulty)
    if pattern:
        q = q.filter(DSAProblem.pattern == pattern)
    return q.order_by(DSAProblem.is_original.asc(), DSAProblem.id.asc()).all()


@router.get("/weekly/current", response_model=WeeklyDSAAssignmentOut)
def get_current_weekly_dsa(
    week_start: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    assignment = generate_weekly_dsa_for_user(db, current_user, week_start=week_start, force=False)
    return (
        db.query(WeeklyDSAAssignment)
        .options(joinedload(WeeklyDSAAssignment.attempts))
        .filter(WeeklyDSAAssignment.id == assignment.id)
        .first()
    )


@router.post("/weekly/generate", response_model=WeeklyDSAAssignmentOut)
def regenerate_weekly_dsa(
    week_start: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    assignment = generate_weekly_dsa_for_user(db, current_user, week_start=week_start, force=True)
    return (
        db.query(WeeklyDSAAssignment)
        .options(joinedload(WeeklyDSAAssignment.attempts))
        .filter(WeeklyDSAAssignment.id == assignment.id)
        .first()
    )


@router.get("/weekly/history", response_model=List[WeeklyDSAAssignmentOut])
def list_weekly_dsa_history(
    limit: int = Query(default=12, ge=1, le=52),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(WeeklyDSAAssignment)
        .options(joinedload(WeeklyDSAAssignment.attempts))
        .filter(WeeklyDSAAssignment.user_id == current_user.id)
        .order_by(WeeklyDSAAssignment.week_start.desc())
        .limit(limit)
        .all()
    )


@router.patch("/attempts/{attempt_id}", response_model=DSAAttemptOut)
def update_dsa_attempt(
    attempt_id: int,
    payload: DSAAttemptUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    attempt = (
        db.query(DSAAttempt)
        .filter(DSAAttempt.id == attempt_id, DSAAttempt.user_id == current_user.id)
        .first()
    )
    if not attempt:
        raise HTTPException(status_code=404, detail="DSA attempt record not found.")

    if payload.review_status is not None and payload.review_status not in (
        "not_reviewed",
        "needs_review",
        "reviewed",
        "mastered",
    ):
        raise HTTPException(status_code=400, detail="Invalid review_status.")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(attempt, field, value)

    if payload.accepted:
        _update_streak(current_user)

    db.commit()
    db.refresh(attempt)
    return attempt


@router.get("/reports/weekly", response_model=List[WeeklyProgressReportOut])
def list_weekly_reports(
    limit: int = Query(default=10, ge=1, le=52),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    reports = (
        db.query(WeeklyProgressReport)
        .filter(WeeklyProgressReport.user_id == current_user.id)
        .order_by(WeeklyProgressReport.week_start.desc())
        .limit(limit)
        .all()
    )
    if not reports:
        rep = generate_weekly_report_for_user(db, current_user, force=False)
        reports = [rep]
    return reports


@router.post("/reports/weekly/generate", response_model=WeeklyProgressReportOut)
def regenerate_weekly_report(
    week_start: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return generate_weekly_report_for_user(db, current_user, week_start=week_start, force=True)


@router.post("/jobs/run-weekly")
def trigger_weekly_jobs_now(
    force: bool = False,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    dsa_res = run_weekly_dsa_job(user_id=current_user.id, force=force, db=db)
    rep_res = run_weekly_progress_report_job(user_id=current_user.id, force=force, db=db)
    return {"weekly_dsa": dsa_res, "weekly_report": rep_res}
