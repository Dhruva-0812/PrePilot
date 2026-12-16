from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.learning import LearningPath, Topic, TopicProgress
from app.models.pipeline import CurriculumWeek
from app.models.user import User
from app.models.workspace import Assignment, Project, StudySession
from app.schemas.all_schemas import (
    AssessmentSubmitRequest,
    LearningPathOut,
    TopicDetailOut,
    TopicProgressUpdate,
    TopicSummaryOut,
)
from app.services.ai_engine import _ensure_topic_video_prompts
from app.services.seed_curriculum import hydrate_topic_content_for_week
from app.services.week_service import (
    generate_current_week,
    get_active_week,
    get_unlocked_week_limit,
)

router = APIRouter(prefix="/api/learning", tags=["learning"])


def _update_streak(user: User) -> None:
    today = datetime.now(timezone.utc).date().isoformat()
    if user.last_active_date == today:
        return
    if user.last_active_date:
        try:
            prev = datetime.fromisoformat(user.last_active_date).date()
            diff = (datetime.now(timezone.utc).date() - prev).days
            user.streak_days = user.streak_days + 1 if diff == 1 else 1
        except ValueError:
            user.streak_days = 1
    else:
        user.streak_days = 1
    user.last_active_date = today


@router.get("/paths", response_model=List[LearningPathOut])
def list_learning_paths(
    category: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(LearningPath).order_by(LearningPath.order_index.asc())
    if category:
        q = q.filter(LearningPath.category == category)
    paths = q.all()

    progress_map = {
        tp.topic_id: tp
        for tp in db.query(TopicProgress).filter(TopicProgress.user_id == current_user.id).all()
    }

    result = []
    for p in paths:
        active_week = get_active_week(db, current_user.id, p.id)
        if not active_week:
            has_any_wk = (
                db.query(CurriculumWeek)
                .filter(CurriculumWeek.user_id == current_user.id, CurriculumWeek.course_id == p.id)
                .count()
            )
            if has_any_wk == 0:
                active_week = generate_current_week(
                    db, current_user, str(p.id), max_weeks=1, include_future_weeks=False, use_gemini=False
                )
        unlocked_limit = get_unlocked_week_limit(db, current_user.id, p.id)
        active_wk_no = active_week.week_number if active_week else unlocked_limit

        topic_summaries = []
        total_pct = 0
        for t in p.topics:
            is_locked = t.week_number > unlocked_limit
            prog = progress_map.get(t.id)
            pct = prog.completion_percent if prog else 0
            st = "locked" if is_locked else (prog.status if prog else "not_started")
            wk_status = (
                "LOCKED"
                if is_locked
                else (active_week.status if active_week and t.week_number == active_week.week_number else "COMPLETED")
            )
            total_pct += pct
            topic_summaries.append(
                TopicSummaryOut(
                    id=t.id,
                    path_id=t.path_id,
                    slug=t.slug,
                    title=t.title,
                    week_number=t.week_number,
                    order_index=t.order_index,
                    difficulty=t.difficulty,
                    estimated_minutes=t.estimated_minutes,
                    prerequisites=t.prerequisites or [],
                    is_gate_relevant=t.is_gate_relevant,
                    status=st,
                    completion_percent=pct,
                    locked=is_locked,
                    week_status=wk_status,
                )
            )
        avg_pct = int(total_pct / len(p.topics)) if p.topics else 0
        result.append(
            LearningPathOut(
                id=p.id,
                slug=p.slug,
                title=p.title,
                category=p.category,
                description=p.description,
                difficulty=p.difficulty,
                estimated_hours=p.estimated_hours,
                accent_color=p.accent_color,
                completion_percent=avg_pct,
                active_week_number=active_wk_no,
                active_week_id=active_week.id if active_week else None,
                active_week_status=active_week.status if active_week else "COMPLETED",
                topics=topic_summaries,
            )
        )
    return result


@router.get("/topics/{slug}", response_model=TopicDetailOut)
def get_topic_detail(
    slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    topic = db.query(Topic).filter(Topic.slug == slug).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found.")

    path = db.query(LearningPath).filter(LearningPath.id == topic.path_id).first()
    if path:
        active_week = get_active_week(db, current_user.id, path.id)
        unlocked_limit = get_unlocked_week_limit(db, current_user.id, path.id)
        if topic.week_number > unlocked_limit:
            raise HTTPException(
                status_code=403,
                detail=f"Week {topic.week_number} is locked. Complete and review Week {unlocked_limit} before unlocking future content.",
            )
        hydrate_topic_content_for_week(db, path.id, topic.week_number)
        if active_week and active_week.week_number == topic.week_number and active_week.status == "PUBLISHED":
            active_week.status = "IN_PROGRESS"
        db.refresh(topic)
    prog = (
        db.query(TopicProgress)
        .filter(TopicProgress.user_id == current_user.id, TopicProgress.topic_id == topic.id)
        .first()
    )
    if not prog:
        prog = TopicProgress(user_id=current_user.id, topic_id=topic.id, status="in_progress", completion_percent=10)
        db.add(prog)
        db.commit()
        db.refresh(prog)

    _ensure_topic_video_prompts(db, current_user.id, topic)
    db.commit()

    return TopicDetailOut(
        id=topic.id,
        path_id=topic.path_id,
        path_slug=path.slug if path else "",
        path_title=path.title if path else "",
        path_category=path.category if path else "",
        slug=topic.slug,
        title=topic.title,
        week_number=topic.week_number,
        order_index=topic.order_index,
        difficulty=topic.difficulty,
        estimated_minutes=topic.estimated_minutes,
        prerequisites=topic.prerequisites or [],
        learning_objectives=topic.learning_objectives or [],
        introduction=topic.introduction,
        explanation=topic.explanation,
        formulas=topic.formulas or [],
        diagram_spec=topic.diagram_spec or {},
        examples=topic.examples or [],
        python_code=topic.python_code,
        c_code=topic.c_code,
        py_vs_c_comparison=topic.py_vs_c_comparison or [],
        time_complexity=topic.time_complexity,
        space_complexity=topic.space_complexity,
        common_mistakes=topic.common_mistakes or [],
        practice_questions=topic.practice_questions or [],
        interview_questions=topic.interview_questions or [],
        gate_pyqs=topic.gate_pyqs or [],
        assessment=topic.assessment or [],
        is_gate_relevant=topic.is_gate_relevant,
        progress_status=prog.status,
        completion_percent=prog.completion_percent,
        notes=prog.notes or "",
        assessment_score=prog.assessment_score,
    )


@router.patch("/topics/{slug}/progress")
def update_topic_progress(
    slug: str,
    payload: TopicProgressUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    topic = db.query(Topic).filter(Topic.slug == slug).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found.")

    path = db.query(LearningPath).filter(LearningPath.id == topic.path_id).first()
    prog = (
        db.query(TopicProgress)
        .filter(TopicProgress.user_id == current_user.id, TopicProgress.topic_id == topic.id)
        .first()
    )
    if not prog:
        prog = TopicProgress(user_id=current_user.id, topic_id=topic.id)
        db.add(prog)

    was_completed = prog.status == "completed"
    if payload.status is not None:
        prog.status = payload.status
        if payload.status == "completed" and payload.completion_percent is None:
            prog.completion_percent = 100
            prog.completed_at = datetime.now(timezone.utc)
    if payload.completion_percent is not None:
        prog.completion_percent = payload.completion_percent
        if payload.completion_percent >= 100 and prog.status != "completed":
            prog.status = "completed"
            prog.completed_at = datetime.now(timezone.utc)
    if payload.notes is not None:
        prog.notes = payload.notes
    if payload.problems_solved is not None:
        prog.problems_solved = payload.problems_solved

    if prog.status == "completed" and not was_completed:
        _update_streak(current_user)
        subj_map = {"python": "Python", "c": "C", "dsa": "DSA", "gate": "GATE", "aiml": "AI/ML"}
        subj = subj_map.get(path.category if path else "", "DSA")
        db.add(
            StudySession(
                user_id=current_user.id,
                date=datetime.now(timezone.utc).date().isoformat(),
                subject=subj,
                duration_minutes=topic.estimated_minutes,
                problems_solved=max(1, payload.problems_solved or 2),
                difficulty_easy=1 if topic.difficulty == "Easy" else 0,
                difficulty_medium=1 if topic.difficulty == "Medium" else 0,
                difficulty_hard=1 if topic.difficulty == "Hard" else 0,
                notes=f"Completed topic: {topic.title}",
            )
        )

    db.commit()
    return {
        "status": prog.status,
        "completion_percent": prog.completion_percent,
        "notes": prog.notes,
        "assessment_score": prog.assessment_score,
    }


@router.post("/topics/{slug}/assessment")
def submit_topic_assessment(
    slug: str,
    payload: AssessmentSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    topic = db.query(Topic).filter(Topic.slug == slug).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found.")

    questions = topic.assessment or []
    if not questions:
        raise HTTPException(status_code=400, detail="No assessment questions for this topic.")

    correct = 0
    results = []
    for idx, q in enumerate(questions):
        chosen = payload.answers[idx] if idx < len(payload.answers) else -1
        is_ok = chosen == q.get("correct_index", 0)
        if is_ok:
            correct += 1
        results.append(
            {
                "question_index": idx,
                "chosen": chosen,
                "correct_index": q.get("correct_index", 0),
                "is_correct": is_ok,
                "explanation": q.get("explanation", ""),
            }
        )

    score = int((correct / len(questions)) * 100)
    prog = (
        db.query(TopicProgress)
        .filter(TopicProgress.user_id == current_user.id, TopicProgress.topic_id == topic.id)
        .first()
    )
    if not prog:
        prog = TopicProgress(user_id=current_user.id, topic_id=topic.id)
        db.add(prog)

    prog.assessment_score = score
    if score >= 50:
        prog.status = "completed"
        prog.completion_percent = 100
        prog.completed_at = datetime.now(timezone.utc)
        _update_streak(current_user)
    else:
        prog.status = "needs_revision"
        prog.completion_percent = max(prog.completion_percent or 0, 50)

    path = db.query(LearningPath).filter(LearningPath.id == topic.path_id).first()
    subj_map = {"python": "Python", "c": "C", "dsa": "DSA", "gate": "GATE", "aiml": "AI/ML"}
    db.add(
        StudySession(
            user_id=current_user.id,
            date=datetime.now(timezone.utc).date().isoformat(),
            subject=subj_map.get(path.category if path else "", "DSA"),
            duration_minutes=max(20, topic.estimated_minutes // 2),
            problems_solved=correct,
            difficulty_easy=1 if topic.difficulty == "Easy" else 0,
            difficulty_medium=1 if topic.difficulty == "Medium" else 0,
            difficulty_hard=1 if topic.difficulty == "Hard" else 0,
            score=float(score),
            notes=f"Assessment on {topic.title}: {score}%",
        )
    )
    db.commit()

    return {
        "score": score,
        "correct": correct,
        "total": len(questions),
        "status": prog.status,
        "results": results,
    }


@router.get("/search")
def global_search(
    q: str = Query(min_length=1, max_length=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    term = f"%{q.strip()}%"
    raw_topics = db.query(Topic).filter(Topic.title.ilike(term)).limit(20).all()
    topics = [
        t for t in raw_topics if t.week_number <= get_unlocked_week_limit(db, current_user.id, t.path_id)
    ][:8]
    projects = (
        db.query(Project)
        .filter(Project.user_id == current_user.id, Project.title.ilike(term))
        .limit(6)
        .all()
    )
    assignments = (
        db.query(Assignment)
        .filter(Assignment.user_id == current_user.id, Assignment.title.ilike(term))
        .limit(6)
        .all()
    )
    return {
        "topics": [{"slug": t.slug, "title": t.title, "difficulty": t.difficulty} for t in topics],
        "projects": [{"slug": p.slug, "title": p.title, "category": p.category} for p in projects],
        "assignments": [{"id": a.id, "title": a.title, "subject": a.subject, "status": a.status} for a in assignments],
    }
