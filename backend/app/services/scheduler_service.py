import logging
from datetime import datetime, timezone
from typing import Callable, Optional
from zoneinfo import ZoneInfo

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.pipeline import ScheduledJobLog
from app.models.user import User
from app.services.daily_learning_service import generate_daily_learning_plan_for_user, today_ist_str

logger = logging.getLogger(__name__)
IST = ZoneInfo("Asia/Kolkata")

_scheduler: Optional[BackgroundScheduler] = None


def _execute_idempotent_job(
    db: Session,
    job_name: str,
    job_key: str,
    fn: Callable[[], dict],
    user_id: Optional[int] = None,
    max_retries: int = 2,
    force: bool = False,
) -> ScheduledJobLog:
    existing = (
        db.query(ScheduledJobLog)
        .filter(ScheduledJobLog.job_name == job_name, ScheduledJobLog.job_key == job_key)
        .first()
    )
    if existing and existing.status == "success" and not force:
        return existing

    if not existing:
        log_row = ScheduledJobLog(
            job_name=job_name,
            job_key=job_key,
            user_id=user_id,
            scheduled_for=job_key,
            timezone="Asia/Kolkata",
            status="running",
            attempt=1,
            started_at=datetime.now(timezone.utc),
        )
        db.add(log_row)
        db.commit()
        db.refresh(log_row)
    else:
        log_row = existing
        log_row.status = "running"
        log_row.attempt = (log_row.attempt or 0) + 1
        log_row.error_message = ""
        log_row.started_at = datetime.now(timezone.utc)
        db.commit()

    last_err = ""
    for retry in range(max_retries + 1):
        try:
            details = fn()
            log_row.status = "success"
            log_row.details = details
            log_row.finished_at = datetime.now(timezone.utc)
            db.commit()
            db.refresh(log_row)
            return log_row
        except Exception as exc:
            db.rollback()
            last_err = str(exc)
            logger.exception("Scheduled job %s (%s) attempt %d failed: %s", job_name, job_key, retry + 1, exc)
            log_row.attempt = (log_row.attempt or 1) + (1 if retry > 0 else 0)

    log_row.status = "failed"
    log_row.error_message = last_err[:2000]
    log_row.finished_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(log_row)
    return log_row


def run_daily_learning_job(
    target_date: Optional[str] = None,
    user_id: Optional[int] = None,
    force: bool = False,
    db: Optional[Session] = None,
) -> dict:
    """Scheduled 05:00 Asia/Kolkata job: generates daily learning packages idempotently."""
    owns_db = db is None
    session = db or SessionLocal()
    date_str = target_date or today_ist_str()
    try:
        users_q = session.query(User).filter(User.is_active == True)
        if user_id is not None:
            users_q = users_q.filter(User.id == user_id)
        users = users_q.all()

        processed = 0
        skipped = 0
        failed = 0
        for u in users:
            jkey = f"{date_str}:user:{u.id}"
            existing = (
                session.query(ScheduledJobLog)
                .filter(ScheduledJobLog.job_name == "daily_learning_generator", ScheduledJobLog.job_key == jkey)
                .first()
            )
            if existing and existing.status == "success" and not force:
                skipped += 1
                continue

            log_row = _execute_idempotent_job(
                session,
                job_name="daily_learning_generator",
                job_key=jkey,
                user_id=u.id,
                force=force,
                fn=lambda usr=u: {
                    "plan_id": generate_daily_learning_plan_for_user(
                        session, usr, target_date=date_str, force_regenerate=force
                    )["plan"].id,
                    "date": date_str,
                },
            )
            if log_row.status == "success":
                processed += 1
            else:
                failed += 1

        return {"job": "daily_learning_generator", "date": date_str, "processed": processed, "skipped": skipped, "failed": failed}
    finally:
        if owns_db:
            session.close()


def run_weekly_dsa_job(
    user_id: Optional[int] = None,
    force: bool = False,
    db: Optional[Session] = None,
) -> dict:
    """Scheduled Sunday 18:00 Asia/Kolkata job (implemented in Pipeline 3)."""
    owns_db = db is None
    session = db or SessionLocal()
    date_str = today_ist_str()
    try:
        try:
            from app.services.weekly_dsa_service import run_weekly_dsa_for_all_users

            return run_weekly_dsa_for_all_users(session, user_id=user_id, force=force)
        except ImportError:
            log_row = _execute_idempotent_job(
                session,
                job_name="weekly_dsa_generator",
                job_key=f"{date_str}:pending_pipeline_3",
                user_id=user_id,
                force=force,
                fn=lambda: {"status": "awaiting_pipeline_3"},
            )
            return {"job": "weekly_dsa_generator", "status": log_row.status}
    finally:
        if owns_db:
            session.close()


def run_weekly_progress_report_job(
    user_id: Optional[int] = None,
    force: bool = False,
    db: Optional[Session] = None,
) -> dict:
    """Scheduled Sunday 19:00 Asia/Kolkata job (implemented in Pipeline 3)."""
    owns_db = db is None
    session = db or SessionLocal()
    date_str = today_ist_str()
    try:
        try:
            from app.services.weekly_dsa_service import run_weekly_report_for_all_users

            return run_weekly_report_for_all_users(session, user_id=user_id, force=force)
        except ImportError:
            log_row = _execute_idempotent_job(
                session,
                job_name="weekly_progress_report",
                job_key=f"{date_str}:pending_pipeline_3",
                user_id=user_id,
                force=force,
                fn=lambda: {"status": "awaiting_pipeline_3"},
            )
            return {"job": "weekly_progress_report", "status": log_row.status}
    finally:
        if owns_db:
            session.close()


def get_scheduler() -> Optional[BackgroundScheduler]:
    return _scheduler


def start_scheduler() -> BackgroundScheduler:
    global _scheduler
    if _scheduler and _scheduler.running:
        return _scheduler

    scheduler = BackgroundScheduler(timezone=IST)
    scheduler.add_job(
        run_daily_learning_job,
        trigger=CronTrigger(hour=5, minute=0, timezone=IST),
        id="daily_learning_generator",
        replace_existing=True,
        coalesce=True,
        misfire_grace_time=3600,
    )
    scheduler.add_job(
        run_weekly_dsa_job,
        trigger=CronTrigger(day_of_week="sun", hour=18, minute=0, timezone=IST),
        id="weekly_dsa_generator",
        replace_existing=True,
        coalesce=True,
        misfire_grace_time=3600,
    )
    scheduler.add_job(
        run_weekly_progress_report_job,
        trigger=CronTrigger(day_of_week="sun", hour=19, minute=0, timezone=IST),
        id="weekly_progress_report",
        replace_existing=True,
        coalesce=True,
        misfire_grace_time=3600,
    )
    scheduler.start()
    _scheduler = scheduler
    logger.info("PrepPilot APScheduler started in Asia/Kolkata timezone.")
    return scheduler


def stop_scheduler() -> None:
    global _scheduler
    if _scheduler and _scheduler.running:
        _scheduler.shutdown(wait=False)
    _scheduler = None
