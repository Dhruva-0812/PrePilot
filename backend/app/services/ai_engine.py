from typing import Dict, Optional
from sqlalchemy.orm import Session

from app.models.learning import Topic, VideoPrompt
from app.models.user import User
from app.services.gemini_service import generate_video_prompt_text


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
    """Delegates to Pipeline 1 Daily Learning Generator while preserving legacy response keys."""
    from app.services.daily_learning_service import generate_daily_learning_plan_for_user

    result = generate_daily_learning_plan_for_user(
        db=db,
        user=user,
        target_date=target_date,
        force_regenerate=force_regenerate,
    )
    return {
        "date": result["date"],
        "plan_id": result["plan"].id,
        "lesson_id": result["lesson"].id if result.get("lesson") else None,
        "tasks": result["tasks"],
        "adaptation_summary": result["adaptation_summary"],
    }
