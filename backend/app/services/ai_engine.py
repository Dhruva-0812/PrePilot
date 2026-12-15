from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional
from sqlalchemy.orm import Session

from app.models.learning import DailyTask, LearningPath, Topic, TopicProgress, VideoPrompt
from app.models.user import User, UserPreferences
from app.models.workspace import Notification, Project
from app.services.gemini_service import generate_video_prompt_text


SUBJECT_TRACK_MAP = [
    ("GATE", "gate"),
    ("DSA", "dsa"),
    ("Python", "python"),
    ("C", "c"),
    ("AI/ML", "aiml"),
]


def _today_str() -> str:
    return datetime.now(timezone.utc).date().isoformat()


def _yesterday_str() -> str:
    return (datetime.now(timezone.utc).date() - timedelta(days=1)).isoformat()


def _ensure_topic_video_prompts(db: Session, user_id: int, topic: Topic) -> None:
    for ptype in ("python", "c", "aiml"):
        existing = (
            db.query(VideoPrompt)
            .filter(
                VideoPrompt.user_id == user_id,
                VideoPrompt.topic_id == topic.id,
                VideoPrompt.prompt_type == ptype,
            )
            .first()
        )
        if not existing:
            text, via = generate_video_prompt_text(topic, ptype)
            db.add(
                VideoPrompt(
                    user_id=user_id,
                    topic_id=topic.id,
                    prompt_type=ptype,
                    prompt_text=text,
                    generated_via=via,
                )
            )


def generate_daily_learning_plan(
    db: Session,
    user: User,
    target_date: Optional[str] = None,
    force_regenerate: bool = False,
) -> Dict:
    """
    Daily AI Learning Engine:
    1. Reads user's schedule & preferences (study hours, GATE status, goals).
    2. Checks previous task completion (never auto-completes incomplete tasks!).
    3. Identifies pending topics across GATE, Python, C, DSA, AI/ML.
    4. Adapts workload based on recent completion ratio.
    5. Schedules balanced tasks including Major Projects, Mini-Projects & B.E. Honours.
    6. Ensures VideoPrompts & TopicProgress rows exist in the DB.
    """
    date_str = target_date or _today_str()
    prefs = db.query(UserPreferences).filter(UserPreferences.user_id == user.id).first()
    daily_hours = prefs.daily_study_hours if prefs else 4
    daily_minutes_budget = max(90, min(daily_hours, 10) * 60)

    existing_today = (
        db.query(DailyTask)
        .filter(DailyTask.user_id == user.id, DailyTask.scheduled_date == date_str)
        .order_by(DailyTask.id.asc())
        .all()
    )
    if existing_today and not force_regenerate:
        return {
            "date": date_str,
            "tasks": existing_today,
            "adaptation_summary": "Loaded today's active learning mission from your roadmap.",
        }

    if force_regenerate and existing_today:
        # Preserve completed tasks! Only replace pending/non-completed AI tasks
        for t in existing_today:
            if t.status != "completed" and t.is_ai_generated:
                db.delete(t)
        db.flush()

    # Step 2: Check previous task completion (strictly NEVER auto-complete incomplete tasks)
    prev_tasks = (
        db.query(DailyTask)
        .filter(DailyTask.user_id == user.id, DailyTask.scheduled_date < date_str)
        .order_by(DailyTask.scheduled_date.desc())
        .limit(12)
        .all()
    )
    prev_total = len(prev_tasks)
    prev_done = sum(1 for t in prev_tasks if t.status == "completed")
    prev_incomplete = [t for t in prev_tasks if t.status in ("pending", "in_progress", "needs_revision")]

    completion_rate = (prev_done / prev_total) if prev_total > 0 else 1.0
    if prev_total > 0 and completion_rate < 0.6:
        workload_scale = 0.75
        adaptation_note = (
            f"Previous completion was {int(completion_rate * 100)}%. Reduced new load by 25% "
            f"and prioritized revision of unfinished topics."
        )
    elif prev_total > 0 and completion_rate >= 0.85:
        workload_scale = 1.05
        adaptation_note = (
            f"Strong momentum ({int(completion_rate * 100)}% completion). Advancing across core tracks "
            f"plus project implementation."
        )
    else:
        workload_scale = 1.0
        adaptation_note = "Balanced multi-track daily mission calibrated to your daily study target."

    adjusted_budget = int(daily_minutes_budget * workload_scale)

    # Step 3 & 4: Identify next pending topics per category
    completed_topic_ids = {
        tp.topic_id
        for tp in db.query(TopicProgress)
        .filter(TopicProgress.user_id == user.id, TopicProgress.status == "completed")
        .all()
    }

    created_tasks: List[DailyTask] = []
    minutes_used = 0

    # If there is an unfinished recent task, surface a manual revision carry-over task (not auto-completed!)
    if prev_incomplete:
        carry = prev_incomplete[0]
        task = DailyTask(
            user_id=user.id,
            topic_id=carry.topic_id,
            scheduled_date=date_str,
            subject=carry.subject,
            title=f"Revision & Completion: {carry.topic_name}",
            topic_name=carry.topic_name,
            estimated_minutes=min(45, carry.estimated_minutes),
            difficulty=carry.difficulty,
            status="needs_revision",
            ai_rationale="Carried forward from incomplete previous session for manual review.",
            is_ai_generated=True,
        )
        db.add(task)
        created_tasks.append(task)
        minutes_used += task.estimated_minutes

    # Select next pending topics across GATE, DSA, Python, C, AI/ML
    for subject_label, cat in SUBJECT_TRACK_MAP:
        if minutes_used >= adjusted_budget and len(created_tasks) >= 4:
            break
        path = db.query(LearningPath).filter(LearningPath.category == cat).first()
        if not path:
            continue
        topics = db.query(Topic).filter(Topic.path_id == path.id).order_by(Topic.order_index.asc()).all()
        next_topic = next((tp for tp in topics if tp.id not in completed_topic_ids), topics[0] if topics else None)
        if not next_topic:
            continue

        # Ensure TopicProgress & 3 Gemini video prompts exist
        prog = (
            db.query(TopicProgress)
            .filter(TopicProgress.user_id == user.id, TopicProgress.topic_id == next_topic.id)
            .first()
        )
        if not prog:
            db.add(TopicProgress(user_id=user.id, topic_id=next_topic.id, status="not_started", completion_percent=0))

        _ensure_topic_video_prompts(db, user.id, next_topic)

        t = DailyTask(
            user_id=user.id,
            topic_id=next_topic.id,
            scheduled_date=date_str,
            subject=subject_label,
            title=f"Master {next_topic.title}",
            topic_name=next_topic.title,
            estimated_minutes=next_topic.estimated_minutes,
            difficulty=next_topic.difficulty,
            status="pending",
            ai_rationale=f"{adaptation_note} Selected next pending {subject_label} module with Python/C labs & 3 Gemini video prompts.",
            is_ai_generated=True,
        )
        db.add(t)
        created_tasks.append(t)
        minutes_used += next_topic.estimated_minutes

    # Add Major Project, Mini-Project, and B.E. Honours tasks so all 8 required pillars are covered
    major_proj = (
        db.query(Project)
        .filter(Project.user_id == user.id, Project.category == "major", Project.status != "completed")
        .first()
    )
    if major_proj:
        mp_task = DailyTask(
            user_id=user.id,
            topic_id=None,
            scheduled_date=date_str,
            subject="Major Project",
            title=f"Advance {major_proj.title.split('—')[0].strip()}",
            topic_name=major_proj.title,
            estimated_minutes=45,
            difficulty="Hard",
            status="pending",
            ai_rationale="Daily incremental milestone toward Major Project completion.",
            is_ai_generated=True,
        )
        db.add(mp_task)
        created_tasks.append(mp_task)

    mini_proj = (
        db.query(Project)
        .filter(
            Project.user_id == user.id,
            Project.category.in_(["python_mini", "c_mini", "aiml_mini"]),
            Project.status != "completed",
        )
        .first()
    )
    if mini_proj:
        mini_task = DailyTask(
            user_id=user.id,
            topic_id=None,
            scheduled_date=date_str,
            subject="Mini Project",
            title=f"Build Mini-Project: {mini_proj.title}",
            topic_name=mini_proj.title,
            estimated_minutes=35,
            difficulty="Medium",
            status="pending",
            ai_rationale="Hands-on mini-project sprint to reinforce applied engineering skills.",
            is_ai_generated=True,
        )
        db.add(mini_task)
        created_tasks.append(mini_task)

    honours_task = DailyTask(
        user_id=user.id,
        topic_id=None,
        scheduled_date=date_str,
        subject="B.E. Honours",
        title="B.E. Honours Research & System Design Notes",
        topic_name="GridSense Architecture & Literature Review",
        estimated_minutes=30,
        difficulty="Medium",
        status="pending",
        ai_rationale="Aligns academic B.E. Honours deliverables with practical AI/ML engineering.",
        is_ai_generated=True,
    )
    db.add(honours_task)
    created_tasks.append(honours_task)

    db.add(
        Notification(
            user_id=user.id,
            title="Daily AI Mission Ready",
            message=f"Generated {len(created_tasks)} personalized tasks for {date_str}. {adaptation_note}",
            category="ai_engine",
        )
    )
    db.commit()

    all_today = (
        db.query(DailyTask)
        .filter(DailyTask.user_id == user.id, DailyTask.scheduled_date == date_str)
        .order_by(DailyTask.id.asc())
        .all()
    )
    return {
        "date": date_str,
        "tasks": all_today,
        "adaptation_summary": adaptation_note,
    }
