from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.learning import Topic, VideoPrompt
from app.models.user import User
from app.schemas.all_schemas import VideoPromptOut, VideoPromptRegenerateRequest, VideoPromptUpdateRequest
from app.services.ai_engine import _ensure_topic_video_prompts
from app.services.gemini_service import generate_video_prompt_text

router = APIRouter(prefix="/api/video-prompts", tags=["video-prompts"])


@router.get("/topic/{topic_id}", response_model=List[VideoPromptOut])
def get_topic_prompts(
    topic_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    topic = db.query(Topic).filter(Topic.id == topic_id).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found.")

    _ensure_topic_video_prompts(db, current_user.id, topic)
    db.commit()

    prompts = (
        db.query(VideoPrompt)
        .filter(VideoPrompt.user_id == current_user.id, VideoPrompt.topic_id == topic_id)
        .order_by(VideoPrompt.id.asc())
        .all()
    )
    return prompts


@router.post("/regenerate", response_model=VideoPromptOut)
def regenerate_prompt(
    payload: VideoPromptRegenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.prompt_type not in ("python", "c", "aiml"):
        raise HTTPException(status_code=400, detail="prompt_type must be python, c, or aiml.")
    topic = db.query(Topic).filter(Topic.id == payload.topic_id).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found.")

    prompt = (
        db.query(VideoPrompt)
        .filter(
            VideoPrompt.user_id == current_user.id,
            VideoPrompt.topic_id == payload.topic_id,
            VideoPrompt.prompt_type == payload.prompt_type,
        )
        .first()
    )
    text, via = generate_video_prompt_text(topic, payload.prompt_type, payload.custom_focus)
    if not prompt:
        prompt = VideoPrompt(
            user_id=current_user.id,
            topic_id=payload.topic_id,
            prompt_type=payload.prompt_type,
            prompt_text=text,
            generated_via=via,
            regenerated_count=1,
        )
        db.add(prompt)
    else:
        prompt.prompt_text = text
        prompt.generated_via = via
        prompt.regenerated_count = (prompt.regenerated_count or 0) + 1

    db.commit()
    db.refresh(prompt)
    return prompt


@router.patch("/{prompt_id}", response_model=VideoPromptOut)
def update_prompt(
    prompt_id: int,
    payload: VideoPromptUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    prompt = (
        db.query(VideoPrompt)
        .filter(VideoPrompt.id == prompt_id, VideoPrompt.user_id == current_user.id)
        .first()
    )
    if not prompt:
        raise HTTPException(status_code=404, detail="Video prompt not found.")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(prompt, field, value)
    db.commit()
    db.refresh(prompt)
    return prompt
