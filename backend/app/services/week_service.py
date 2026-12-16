import json
import logging
import re
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.dsa_weekly import DSAProblem
from app.models.learning import LearningPath, Topic, TopicProgress
from app.models.pipeline import ACTIVE_WEEK_STATUSES, CurriculumWeek
from app.models.user import User
from app.models.workspace import Assignment, Notification, StudySession
from app.schemas.week import WeeklyPlanSchema
from app.services.dsa_bank_seed import seed_dsa_problem_bank
from app.services.seed_curriculum import hydrate_topic_content_for_week

logger = logging.getLogger(__name__)
settings = get_settings()


def _extract_json_block(raw: str) -> str:
    cleaned = raw.strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned)
    if fence:
        return fence.group(1).strip()
    return cleaned


def _get_course_by_id_or_slug(db: Session, course_ref: str) -> LearningPath:
    if str(course_ref).isdigit():
        course = db.query(LearningPath).filter(LearningPath.id == int(course_ref)).first()
    else:
        course = db.query(LearningPath).filter(LearningPath.slug == str(course_ref)).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found.")
    return course


def get_active_week(db: Session, user_id: int, course_id: int) -> Optional[CurriculumWeek]:
    return (
        db.query(CurriculumWeek)
        .filter(
            CurriculumWeek.user_id == user_id,
            CurriculumWeek.course_id == course_id,
            CurriculumWeek.status.in_(ACTIVE_WEEK_STATUSES),
        )
        .order_by(CurriculumWeek.week_number.asc())
        .first()
    )


def get_unlocked_week_limit(db: Session, user_id: int, course_id: int) -> int:
    """Returns the highest week_number currently published/active/completed for (user_id, course_id), minimum 1."""
    rows = (
        db.query(CurriculumWeek)
        .filter(
            CurriculumWeek.user_id == user_id,
            CurriculumWeek.course_id == course_id,
            CurriculumWeek.status.in_(("PUBLISHED", "IN_PROGRESS", "REVIEW_PENDING", "COMPLETED")),
        )
        .all()
    )
    if not rows:
        return 1
    return max(r.week_number for r in rows)


def get_user_active_week_number(db: Session, user_id: int) -> int:
    """Returns the current global active week number across user's courses (defaults to 1)."""
    active = (
        db.query(CurriculumWeek)
        .filter(
            CurriculumWeek.user_id == user_id,
            CurriculumWeek.status.in_(("PUBLISHED", "IN_PROGRESS", "REVIEW_PENDING")),
        )
        .order_by(CurriculumWeek.week_number.desc())
        .first()
    )
    return active.week_number if active else 1


def _get_week_outline_topics(db: Session, course_id: int, week_number: int) -> List[Dict[str, Any]]:
    topics = (
        db.query(Topic)
        .filter(Topic.path_id == course_id, Topic.week_number == week_number)
        .order_by(Topic.order_index.asc())
        .all()
    )
    return [
        {
            "slug": t.slug,
            "title": t.title,
            "difficulty": t.difficulty,
            "estimated_minutes": t.estimated_minutes,
        }
        for t in topics
    ]


def _all_week_numbers_for_course(db: Session, course_id: int) -> List[int]:
    rows = (
        db.query(Topic.week_number)
        .filter(Topic.path_id == course_id)
        .distinct()
        .order_by(Topic.week_number.asc())
        .all()
    )
    return [r[0] for r in rows]


def _get_next_unreleased_week_number(db: Session, user_id: int, course_id: int) -> int:
    completed = (
        db.query(CurriculumWeek)
        .filter(
            CurriculumWeek.user_id == user_id,
            CurriculumWeek.course_id == course_id,
            CurriculumWeek.status == "COMPLETED",
        )
        .order_by(CurriculumWeek.week_number.desc())
        .first()
    )
    next_wk = (completed.week_number + 1) if completed else 1
    available = _all_week_numbers_for_course(db, course_id)
    if available and next_wk > max(available):
        raise HTTPException(status_code=400, detail="All weeks in this course have been completed.")
    return next_wk


def _build_week_fallback(
    db: Session,
    course: LearningPath,
    week_no: int,
    outline: List[Dict[str, Any]],
) -> WeeklyPlanSchema:
    seed_dsa_problem_bank(db)
    cat_map = {"python": "Python", "c": "C", "dsa": "DSA", "gate": "GATE", "aiml": "AI/ML"}
    subj = cat_map.get(course.category, "DSA")

    topic_items = [
        {
            "slug": o["slug"],
            "title": o["title"],
            "objective": f"Master {o['title']} in Week {week_no} of {course.title}.",
        }
        for o in outline
    ]
    if not topic_items:
        topic_items = [
            {
                "slug": f"{course.slug}-w{week_no}",
                "title": f"{course.title} Week {week_no}",
                "objective": f"Complete Week {week_no} milestones for {course.title}.",
            }
        ]

    # Pick up to 3 curated LeetCode/HackerRank problems relevant to the course/week
    dsa_pool = db.query(DSAProblem).filter(DSAProblem.is_original == False).order_by(DSAProblem.id.asc()).all()
    offset = (week_no - 1) * 3
    picked = dsa_pool[offset : offset + 3] or dsa_pool[:3]
    lc_picks = [
        {
            "title": p.title,
            "pattern": p.pattern,
            "difficulty": p.difficulty,
            "url": p.url,
        }
        for p in picked
    ]

    topic_names = ", ".join(t["title"] for t in topic_items[:3])
    return WeeklyPlanSchema(
        week_number=week_no,
        title=f"{course.title} — Week {week_no}",
        weekly_goal=f"Complete Week {week_no} modules ({topic_names}) with hands-on {subj} practice and review.",
        topics=topic_items,
        weekly_assignment={
            "title": f"Week {week_no} {subj} Implementation Assignment: {topic_items[0]['title']}",
            "description": f"Apply Week {week_no} concepts ({topic_names}) in Python and C with complexity analysis.",
            "instructions": "Submit clean code via Code Lab and verify edge cases before requesting weekly review.",
            "difficulty": "Medium" if week_no <= 2 else "Hard",
        },
        leetcode_recommendations=lc_picks,
    )


def _call_gemini_single_week(
    course: LearningPath,
    week_no: int,
    outline: List[Dict[str, Any]],
    fallback: WeeklyPlanSchema,
) -> Tuple[WeeklyPlanSchema, str]:
    """
    Calls Gemini with explicit ONE-WEEK-ONLY hard constraints.
    Rejects any response where week_number != requested week_no or mentioning future weeks.
    """
    if not settings.GEMINI_API_KEY:
        return fallback, "structured_engine"

    schema_hint = json.dumps(WeeklyPlanSchema.model_json_schema(), indent=2)
    prompt = (
        "You are generating learning content for ONE week only.\n\n"
        f"Generate exactly the requested week_number: {week_no}.\n"
        f"Never generate week_number + 1 ({week_no + 1}) or any later week.\n"
        "Do not create future-week lessons, tasks, assignments,\n"
        "explanations, code exercises or video prompts.\n"
        "Follow the supplied curriculum outline and prerequisites.\n"
        "If the student is behind, adapt pacing within this week.\n"
        "Return only the backend's required structured schema.\n"
        "The backend decides whether a later week is unlocked.\n\n"
        f"Course: {course.title} (category: {course.category})\n"
        f"Requested week_number: {week_no}\n"
        f"max_weeks: 1\n"
        f"include_future_weeks: false\n"
        f"Week {week_no} Outline Topics ONLY: {json.dumps(outline)}\n\n"
        f"Return ONLY valid JSON matching:\n{schema_hint}"
    )

    try:
        from google import genai

        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=prompt,
            config={"response_mime_type": "application/json"},
        )
        raw = (response.text or "").strip()
        data = json.loads(_extract_json_block(raw))
        if isinstance(data, list) or "weeks" in data:
            raise ValueError("Gemini attempted to return multiple weeks.")
        validated = WeeklyPlanSchema.model_validate(data)
        if validated.week_number != week_no:
            raise ValueError(f"Gemini returned wrong week_number {validated.week_number} != {week_no}")
        # Ensure returned topic slugs stay inside this week's outline
        allowed_slugs = {o["slug"] for o in outline}
        if allowed_slugs and any(t.slug not in allowed_slugs for t in validated.topics):
            raise ValueError("Gemini returned topics outside the requested week's outline.")
        return validated, "gemini_api"
    except Exception as exc:
        logger.warning("Gemini single-week validation/call fallback for %s W%d: %s", course.slug, week_no, exc)
        if isinstance(exc, ValueError) and ("wrong week_number" in str(exc) or "multiple weeks" in str(exc) or "outside the requested" in str(exc)):
            raise
        return fallback, "structured_engine"


def generate_current_week(
    db: Session,
    user: User,
    course_ref: str,
    max_weeks: int = 1,
    include_future_weeks: bool = False,
    use_gemini: bool = True,
) -> CurriculumWeek:
    """
    Server-side enforced ONE-WEEK-AT-A-TIME generator.
    Returns existing active week if one is GENERATING/PUBLISHED/IN_PROGRESS/REVIEW_PENDING.
    """
    if max_weeks != 1 or include_future_weeks:
        raise HTTPException(
            status_code=400,
            detail="One-week rule enforced: max_weeks must be 1 and include_future_weeks must be false.",
        )

    course = _get_course_by_id_or_slug(db, course_ref)
    active = get_active_week(db, user.id, course.id)
    if active:
        return active  # Do not generate another week while one is active

    week_no = _get_next_unreleased_week_number(db, user.id, course.id)
    outline = _get_week_outline_topics(db, course.id, week_no)
    if not outline:
        raise HTTPException(status_code=404, detail=f"No curriculum outline found for Week {week_no}.")

    existing_locked = (
        db.query(CurriculumWeek)
        .filter(
            CurriculumWeek.user_id == user.id,
            CurriculumWeek.course_id == course.id,
            CurriculumWeek.week_number == week_no,
        )
        .first()
    )

    fallback = _build_week_fallback(db, course, week_no, outline)
    if use_gemini:
        validated, via = _call_gemini_single_week(course, week_no, outline, fallback)
    else:
        validated, via = fallback, "structured_engine"

    if validated.week_number != week_no:
        raise HTTPException(status_code=502, detail="AI returned invalid week number; aborted.")

    # Save & publish ONE week transactionally
    now = datetime.now(timezone.utc)
    try:
        hydrate_topic_content_for_week(db, course.id, week_no)

        additions = {
            "assignment_title": validated.weekly_assignment.title,
            "leetcode_recommendations": [lc.model_dump() for lc in validated.leetcode_recommendations],
        }

        if existing_locked:
            week_row = existing_locked
            week_row.generation_version = (week_row.generation_version or 1) + 1
            week_row.idempotency_key = f"u{user.id}:c{course.id}:w{week_no}:v{week_row.generation_version}"
            week_row.title = validated.title
            week_row.outline_topics = outline
            week_row.status = "PUBLISHED"
            week_row.weekly_goal = validated.weekly_goal
            week_row.weekly_additions = additions
            week_row.generated_via = via
            week_row.published_at = now
        else:
            week_row = CurriculumWeek(
                user_id=user.id,
                course_id=course.id,
                course_slug=course.slug,
                week_number=week_no,
                title=validated.title,
                outline_topics=outline,
                status="PUBLISHED",
                generation_version=1,
                idempotency_key=f"u{user.id}:c{course.id}:w{week_no}:v1",
                weekly_goal=validated.weekly_goal,
                weekly_additions=additions,
                generated_via=via,
                published_at=now,
            )
            db.add(week_row)

        db.flush()

        # Create weekly assignment for THIS week only (idempotent check)
        existing_asgn = (
            db.query(Assignment)
            .filter(
                Assignment.user_id == user.id,
                Assignment.curriculum_week_id == week_row.id,
            )
            .first()
        )
        if not existing_asgn:
            cat_map = {"python": "Python", "c": "C", "dsa": "DSA", "gate": "GATE", "aiml": "AI/ML"}
            first_topic = (
                db.query(Topic)
                .filter(Topic.path_id == course.id, Topic.week_number == week_no)
                .order_by(Topic.order_index.asc())
                .first()
            )
            db.add(
                Assignment(
                    user_id=user.id,
                    topic_id=first_topic.id if first_topic else None,
                    week_number=week_no,
                    curriculum_week_id=week_row.id,
                    title=validated.weekly_assignment.title,
                    subject=cat_map.get(course.category, "DSA"),
                    description=validated.weekly_assignment.description,
                    instructions=validated.weekly_assignment.instructions,
                    difficulty=validated.weekly_assignment.difficulty,
                    due_date=(now.date() + timedelta(days=6)).isoformat(),
                    estimated_minutes=60,
                    status="not_started",
                )
            )

        # Ensure future weeks exist ONLY as LOCKED lightweight placeholders (zero generated content)
        for fut_wk in _all_week_numbers_for_course(db, course.id):
            if fut_wk <= week_no:
                continue
            fut_exists = (
                db.query(CurriculumWeek)
                .filter(
                    CurriculumWeek.user_id == user.id,
                    CurriculumWeek.course_id == course.id,
                    CurriculumWeek.week_number == fut_wk,
                )
                .first()
            )
            if not fut_exists:
                fut_outline = _get_week_outline_topics(db, course.id, fut_wk)
                db.add(
                    CurriculumWeek(
                        user_id=user.id,
                        course_id=course.id,
                        course_slug=course.slug,
                        week_number=fut_wk,
                        title=f"{course.title} — Week {fut_wk}",
                        outline_topics=fut_outline,
                        status="LOCKED",
                        generation_version=0,
                        idempotency_key=f"u{user.id}:c{course.id}:w{fut_wk}:v0",
                        weekly_goal="",
                        weekly_additions={},
                    )
                )

        db.add(
            Notification(
                user_id=user.id,
                title=f"{course.title}: Week {week_no} Published",
                message=f"Unlocked Week {week_no} ({len(outline)} topics + weekly assignment + LeetCode picks).",
                category="ai_engine",
            )
        )
        db.commit()
        db.refresh(week_row)
        return week_row
    except IntegrityError:
        db.rollback()
        existing = get_active_week(db, user.id, course.id)
        if existing:
            return existing
        raise


def complete_week_review(
    db: Session,
    user: User,
    week_id: int,
    review_notes: str = "",
) -> CurriculumWeek:
    week = (
        db.query(CurriculumWeek)
        .filter(CurriculumWeek.id == week_id, CurriculumWeek.user_id == user.id)
        .first()
    )
    if not week:
        raise HTTPException(status_code=404, detail="Curriculum week not found.")
    if week.status == "LOCKED":
        raise HTTPException(status_code=409, detail="Cannot review a locked future week.")
    if week.status == "COMPLETED":
        return week

    now = datetime.now(timezone.utc)
    week.status = "COMPLETED"
    week.review_notes = review_notes or week.review_notes or "Weekly review completed."
    week.reviewed_at = now
    week.completed_at = now

    db.add(
        StudySession(
            user_id=user.id,
            date=now.date().isoformat(),
            subject="DSA" if week.course_slug == "dsa" else "GATE" if "gate" in week.course_slug else "Python",
            duration_minutes=30,
            problems_solved=1,
            notes=f"Completed weekly review for {week.title}",
        )
    )
    db.commit()
    db.refresh(week)
    return week


def release_next_week(
    db: Session,
    user: User,
    week_id: int,
    use_gemini: bool = True,
) -> CurriculumWeek:
    week = (
        db.query(CurriculumWeek)
        .filter(CurriculumWeek.id == week_id, CurriculumWeek.user_id == user.id)
        .first()
    )
    if not week:
        raise HTTPException(status_code=404, detail="Curriculum week not found.")

    if week.status != "COMPLETED" or week.reviewed_at is None:
        raise HTTPException(
            status_code=409,
            detail="Week review required before releasing the next week.",
        )

    # Ensure no other active week exists for this course
    active = get_active_week(db, user.id, week.course_id)
    if active:
        raise HTTPException(
            status_code=409,
            detail=f"Week {active.week_number} is already active. Complete its review before releasing another week.",
        )

    return generate_current_week(
        db=db,
        user=user,
        course_ref=str(week.course_id),
        max_weeks=1,
        include_future_weeks=False,
        use_gemini=use_gemini,
    )


def get_course_weeks_history(db: Session, user: User, course_ref: str) -> Dict[str, Any]:
    course = _get_course_by_id_or_slug(db, course_ref)
    rows = (
        db.query(CurriculumWeek)
        .filter(CurriculumWeek.user_id == user.id, CurriculumWeek.course_id == course.id)
        .order_by(CurriculumWeek.week_number.asc())
        .all()
    )
    if not rows:
        # Lazily initialize Week 1 ONLY
        generate_current_week(db, user, str(course.id), max_weeks=1, include_future_weeks=False, use_gemini=False)
        rows = (
            db.query(CurriculumWeek)
            .filter(CurriculumWeek.user_id == user.id, CurriculumWeek.course_id == course.id)
            .order_by(CurriculumWeek.week_number.asc())
            .all()
        )

    active = next((r for r in rows if r.status in ACTIVE_WEEK_STATUSES), None)
    completed = [r for r in rows if r.status == "COMPLETED"]
    locked = [
        {
            "week_number": r.week_number,
            "title": r.title,
            "status": "LOCKED",
            "outline_topics": r.outline_topics or [],
        }
        for r in rows
        if r.status == "LOCKED"
    ]
    return {
        "course_id": course.id,
        "course_slug": course.slug,
        "course_title": course.title,
        "active_week": active,
        "completed_weeks": completed,
        "locked_weeks": locked,
    }


def migrate_existing_users_to_one_week(db: Session) -> None:
    """
    Safe migration for existing accounts (e.g. preppilot.db):
    Preserves all existing user progress and ensures each user has Week 1 active
    and Weeks 2+ initialized as LOCKED placeholders without wiping progress.
    """
    users = db.query(User).all()
    courses = db.query(LearningPath).order_by(LearningPath.order_index.asc()).all()
    if not users or not courses:
        return

    for u in users:
        for course in courses:
            has_any = (
                db.query(CurriculumWeek)
                .filter(CurriculumWeek.user_id == u.id, CurriculumWeek.course_id == course.id)
                .count()
            )
            if has_any > 0:
                continue

            # Check if user has progress on any topic in this course to preserve status safely
            topic_ids_by_wk: Dict[int, List[int]] = {}
            for t in db.query(Topic).filter(Topic.path_id == course.id).all():
                topic_ids_by_wk.setdefault(t.week_number, []).append(t.id)

            prog_rows = (
                db.query(TopicProgress)
                .filter(TopicProgress.user_id == u.id)
                .all()
            )
            prog_tids = {p.topic_id for p in prog_rows}

            highest_started_wk = 1
            for wk, tids in topic_ids_by_wk.items():
                if any(tid in prog_tids for tid in tids):
                    highest_started_wk = max(highest_started_wk, wk)

            now = datetime.now(timezone.utc)
            for wk in sorted(topic_ids_by_wk.keys()):
                outline = _get_week_outline_topics(db, course.id, wk)
                if wk < highest_started_wk:
                    status = "COMPLETED"
                    pub_at = now
                    comp_at = now
                elif wk == highest_started_wk:
                    status = "IN_PROGRESS" if any(tid in prog_tids for tid in topic_ids_by_wk[wk]) else "PUBLISHED"
                    pub_at = now
                    comp_at = None
                    hydrate_topic_content_for_week(db, course.id, wk)
                else:
                    status = "LOCKED"
                    pub_at = None
                    comp_at = None

                db.add(
                    CurriculumWeek(
                        user_id=u.id,
                        course_id=course.id,
                        course_slug=course.slug,
                        week_number=wk,
                        title=f"{course.title} — Week {wk}",
                        outline_topics=outline,
                        status=status,
                        generation_version=1 if status != "LOCKED" else 0,
                        idempotency_key=f"u{u.id}:c{course.id}:w{wk}:v{1 if status != 'LOCKED' else 0}",
                        weekly_goal=f"Complete Week {wk} of {course.title}." if status != "LOCKED" else "",
                        weekly_additions={},
                        published_at=pub_at,
                        reviewed_at=comp_at,
                        completed_at=comp_at,
                    )
                )
        db.commit()

