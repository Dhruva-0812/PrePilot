from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.learning import DailyTask, LearningPath, Topic, TopicProgress
from app.models.user import User
from app.models.workspace import Assignment, CalendarEvent, GateMockAttempt, Project, StudySession
from app.routers.learning import _update_streak
from app.schemas.all_schemas import GateMockCreate, StudySessionCreate

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/overview")
def get_analytics_overview(
    days: int = Query(default=30, ge=7, le=180),
    subject: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    today = datetime.now(timezone.utc).date()
    start_date = (today - timedelta(days=days - 1)).isoformat()

    # Load all learning paths & topics
    paths = db.query(LearningPath).all()
    topics = db.query(Topic).all()
    progress_rows = db.query(TopicProgress).filter(TopicProgress.user_id == current_user.id).all()
    prog_by_topic = {p.topic_id: p for p in progress_rows}

    path_cat_by_id = {p.id: p.category for p in paths}
    cat_totals = defaultdict(list)
    for t in topics:
        cat = path_cat_by_id.get(t.path_id, "other")
        pct = prog_by_topic[t.id].completion_percent if t.id in prog_by_topic else 0
        cat_totals[cat].append(pct)

    def _avg(lst):
        return round(sum(lst) / len(lst), 1) if lst else 0.0

    python_progress = _avg(cat_totals["python"])
    c_progress = _avg(cat_totals["c"])
    dsa_progress = _avg(cat_totals["dsa"])
    gate_progress = _avg(cat_totals["gate"])
    aiml_progress = _avg(cat_totals["aiml"])
    overall_progress = round(
        sum(sum(v) for v in cat_totals.values()) / max(1, len(topics)),
        1,
    )

    # Real study sessions within date window
    sess_query = db.query(StudySession).filter(
        StudySession.user_id == current_user.id,
        StudySession.date >= start_date,
    )
    if subject and subject != "All":
        sess_query = sess_query.filter(StudySession.subject == subject)
    sessions = sess_query.order_by(StudySession.date.asc()).all()

    # Daily study hours series (last 7 or 14 days visible cleanly, full window aggregated)
    daily_minutes_map = defaultdict(int)
    subject_minutes_map = defaultdict(int)
    diff_counts = {"Easy": 0, "Medium": 0, "Hard": 0}
    total_problems_from_sessions = 0

    for s in sessions:
        daily_minutes_map[s.date] += s.duration_minutes
        subject_minutes_map[s.subject] += s.duration_minutes
        total_problems_from_sessions += s.problems_solved
        diff_counts["Easy"] += s.difficulty_easy
        diff_counts["Medium"] += s.difficulty_medium
        diff_counts["Hard"] += s.difficulty_hard

    # Also count solved DSA topic progress problems
    dsa_topic_ids = {t.id for t in topics if path_cat_by_id.get(t.path_id) == "dsa"}
    dsa_solved_topics = sum(
        (prog_by_topic[tid].problems_solved or (1 if prog_by_topic[tid].status == "completed" else 0))
        for tid in dsa_topic_ids
        if tid in prog_by_topic
    )
    dsa_problems_solved = max(dsa_solved_topics, total_problems_from_sessions)

    chart_days = min(days, 14)
    daily_study_hours = []
    for i in range(chart_days - 1, -1, -1):
        d = (today - timedelta(days=i)).isoformat()
        hrs = round(daily_minutes_map[d] / 60.0, 2)
        daily_study_hours.append({"date": d[5:], "full_date": d, "hours": hrs, "minutes": daily_minutes_map[d]})

    # Weekly consistency (last 4 weeks)
    weekly_consistency = []
    for w in range(3, -1, -1):
        w_end = today - timedelta(days=w * 7)
        w_start = w_end - timedelta(days=6)
        active_days = sum(
            1
            for i in range(7)
            if daily_minutes_map[(w_start + timedelta(days=i)).isoformat()] > 0
        )
        total_hrs = round(
            sum(daily_minutes_map[(w_start + timedelta(days=i)).isoformat()] for i in range(7)) / 60.0, 1
        )
        weekly_consistency.append(
            {
                "week": f"W{4 - w}",
                "active_days": active_days,
                "hours": total_hrs,
            }
        )

    # Projects stats
    projects = db.query(Project).filter(Project.user_id == current_user.id).all()
    aiml_projects = [p for p in projects if p.category == "aiml_mini" or p.slug == "major-gridsense"]
    aiml_completed = sum(1 for p in aiml_projects if p.status == "completed")
    projects_by_category = []
    for cat_key, label in [
        ("major", "Major Projects"),
        ("python_mini", "Python Mini"),
        ("c_mini", "C Mini"),
        ("aiml_mini", "AI/ML Mini"),
    ]:
        items = [p for p in projects if p.category == cat_key]
        done = sum(1 for p in items if p.status == "completed")
        avg_c = round(sum(p.completion_percent for p in items) / len(items), 1) if items else 0
        projects_by_category.append({"category": label, "completed": done, "total": len(items), "avg_completion": avg_c})

    # GATE mock attempts (real records only)
    mocks = (
        db.query(GateMockAttempt)
        .filter(GateMockAttempt.user_id == current_user.id)
        .order_by(GateMockAttempt.taken_at.asc())
        .all()
    )
    gate_mock_series = [
        {"title": m.title, "subject": m.subject, "score": m.score, "accuracy": m.accuracy, "date": m.taken_at}
        for m in mocks
    ]

    # Subject-wise performance (topics avg + study hours)
    subject_performance = [
        {"subject": "Python", "completion": python_progress, "hours": round(subject_minutes_map.get("Python", 0) / 60.0, 1)},
        {"subject": "C", "completion": c_progress, "hours": round(subject_minutes_map.get("C", 0) / 60.0, 1)},
        {"subject": "DSA", "completion": dsa_progress, "hours": round(subject_minutes_map.get("DSA", 0) / 60.0, 1)},
        {"subject": "GATE", "completion": gate_progress, "hours": round(subject_minutes_map.get("GATE", 0) / 60.0, 1)},
        {"subject": "AI/ML", "completion": aiml_progress, "hours": round(subject_minutes_map.get("AI/ML", 0) / 60.0, 1)},
    ]

    # Dashboard extras: upcoming deadlines, continue learning, recent activity
    upcoming_assignments = (
        db.query(Assignment)
        .filter(
            Assignment.user_id == current_user.id,
            Assignment.status.notin_(["completed", "submitted"]),
        )
        .order_by(Assignment.due_date.asc())
        .limit(4)
        .all()
    )
    upcoming_events = (
        db.query(CalendarEvent)
        .filter(
            CalendarEvent.user_id == current_user.id,
            CalendarEvent.date >= today.isoformat(),
            CalendarEvent.completed == False,
        )
        .order_by(CalendarEvent.date.asc(), CalendarEvent.start_time.asc())
        .limit(5)
        .all()
    )

    # Continue learning topics (in_progress first, else first not_started)
    in_prog_topics = []
    for t in topics:
        pr = prog_by_topic.get(t.id)
        if pr and pr.status in ("in_progress", "needs_revision"):
            in_prog_topics.append({"slug": t.slug, "title": t.title, "completion_percent": pr.completion_percent, "difficulty": t.difficulty})
    if not in_prog_topics:
        for t in topics[:3]:
            in_prog_topics.append({"slug": t.slug, "title": t.title, "completion_percent": 0, "difficulty": t.difficulty})

    recent_tasks = (
        db.query(DailyTask)
        .filter(DailyTask.user_id == current_user.id)
        .order_by(DailyTask.updated_at.desc())
        .limit(6)
        .all()
    )

    return {
        "summary": {
            "overall_progress": overall_progress,
            "gate_progress": gate_progress,
            "dsa_problems_solved": dsa_problems_solved,
            "python_progress": python_progress,
            "c_progress": c_progress,
            "aiml_progress": aiml_progress,
            "aiml_projects_completed": aiml_completed,
            "streak_days": current_user.streak_days,
            "total_study_hours": round(sum(daily_minutes_map.values()) / 60.0, 1),
        },
        "daily_study_hours": daily_study_hours,
        "weekly_consistency": weekly_consistency,
        "monthly_progress": [
            {"track": "Python", "progress": python_progress},
            {"track": "C", "progress": c_progress},
            {"track": "DSA", "progress": dsa_progress},
            {"track": "GATE CS", "progress": gate_progress},
            {"track": "AI/ML", "progress": aiml_progress},
        ],
        "gate_mock_performance": gate_mock_series,
        "dsa_by_difficulty": [
            {"difficulty": "Easy", "count": diff_counts["Easy"]},
            {"difficulty": "Medium", "count": diff_counts["Medium"]},
            {"difficulty": "Hard", "count": diff_counts["Hard"]},
        ],
        "python_vs_c": [
            {"metric": "Curriculum %", "Python": python_progress, "C": c_progress},
            {"metric": "Study Hours", "Python": round(subject_minutes_map.get("Python", 0) / 60.0, 1), "C": round(subject_minutes_map.get("C", 0) / 60.0, 1)},
        ],
        "projects_completion": projects_by_category,
        "subject_performance": subject_performance,
        "upcoming_deadlines": [
            {"id": a.id, "title": a.title, "subject": a.subject, "due_date": a.due_date, "status": a.status}
            for a in upcoming_assignments
        ],
        "today_schedule": [
            {"id": e.id, "title": e.title, "event_type": e.event_type, "subject": e.subject, "date": e.date, "start_time": e.start_time, "end_time": e.end_time}
            for e in upcoming_events
        ],
        "continue_learning": in_prog_topics[:4],
        "recent_activity": [
            {"id": rt.id, "title": rt.title, "subject": rt.subject, "status": rt.status, "date": rt.scheduled_date}
            for rt in recent_tasks
        ],
    }


@router.post("/sessions")
def log_study_session(
    payload: StudySessionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    date_str = payload.date or datetime.now(timezone.utc).date().isoformat()
    sess = StudySession(
        user_id=current_user.id,
        date=date_str,
        subject=payload.subject,
        duration_minutes=payload.duration_minutes,
        problems_solved=payload.problems_solved,
        difficulty_easy=payload.difficulty_easy,
        difficulty_medium=payload.difficulty_medium,
        difficulty_hard=payload.difficulty_hard,
        notes=payload.notes,
    )
    db.add(sess)
    _update_streak(current_user)
    db.commit()
    db.refresh(sess)
    return {"id": sess.id, "date": sess.date, "duration_minutes": sess.duration_minutes}


@router.post("/gate-mocks")
def log_gate_mock(
    payload: GateMockCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    taken = payload.taken_at or datetime.now(timezone.utc).date().isoformat()
    mock = GateMockAttempt(
        user_id=current_user.id,
        title=payload.title,
        subject=payload.subject,
        score=payload.score,
        max_score=payload.max_score,
        accuracy=payload.accuracy,
        taken_at=taken,
    )
    db.add(mock)
    _update_streak(current_user)
    db.commit()
    db.refresh(mock)
    return {"id": mock.id, "title": mock.title, "score": mock.score}
