from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from app.core.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class LearningPath(Base):
    __tablename__ = "learning_paths"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(80), unique=True, index=True, nullable=False)
    title = Column(String(150), nullable=False)
    category = Column(String(60), nullable=False)  # python, c, dsa, gate, aiml
    description = Column(Text, nullable=False)
    difficulty = Column(String(40), default="Beginner to Advanced")
    estimated_hours = Column(Integer, default=40)
    accent_color = Column(String(30), default="#7865F5")
    order_index = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    topics = relationship("Topic", back_populates="path", cascade="all, delete-orphan", order_by="Topic.order_index")


class Topic(Base):
    __tablename__ = "topics"

    id = Column(Integer, primary_key=True, index=True)
    path_id = Column(Integer, ForeignKey("learning_paths.id", ondelete="CASCADE"), nullable=False, index=True)
    slug = Column(String(120), unique=True, index=True, nullable=False)
    title = Column(String(180), nullable=False)
    week_number = Column(Integer, default=1)
    order_index = Column(Integer, default=0)
    difficulty = Column(String(30), default="Medium")  # Easy, Medium, Hard
    estimated_minutes = Column(Integer, default=45)
    prerequisites = Column(JSON, default=list)
    learning_objectives = Column(JSON, default=list)
    introduction = Column(Text, nullable=False)
    explanation = Column(Text, nullable=False)
    formulas = Column(JSON, default=list)  # list of {title, expression, note}
    diagram_spec = Column(JSON, default=dict)  # visual diagram metadata
    examples = Column(JSON, default=list)  # list of {title, steps, output}
    python_code = Column(Text, default="")
    c_code = Column(Text, default="")
    py_vs_c_comparison = Column(JSON, default=list)  # list of {aspect, python, c}
    time_complexity = Column(String(120), default="O(n)")
    space_complexity = Column(String(120), default="O(1)")
    common_mistakes = Column(JSON, default=list)
    practice_questions = Column(JSON, default=list)  # list of {question, hint, solution}
    interview_questions = Column(JSON, default=list)  # list of {question, answer}
    gate_pyqs = Column(JSON, default=list)  # list of {year, question, options, answer, explanation}
    assessment = Column(JSON, default=list)  # list of {question, options, correct_index, explanation}
    is_gate_relevant = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    path = relationship("LearningPath", back_populates="topics")
    progress_records = relationship("TopicProgress", back_populates="topic", cascade="all, delete-orphan")
    video_prompts = relationship("VideoPrompt", back_populates="topic", cascade="all, delete-orphan")


class TopicProgress(Base):
    __tablename__ = "topic_progress"
    __table_args__ = (UniqueConstraint("user_id", "topic_id", name="uq_user_topic_progress"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(String(30), default="not_started")  # not_started, in_progress, completed, needs_revision
    completion_percent = Column(Integer, default=0)
    notes = Column(Text, default="")
    assessment_score = Column(Integer, nullable=True)
    problems_solved = Column(Integer, default=0)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="topic_progress")
    topic = relationship("Topic", back_populates="progress_records")


class VideoPrompt(Base):
    __tablename__ = "video_prompts"
    __table_args__ = (UniqueConstraint("user_id", "topic_id", "prompt_type", name="uq_user_topic_prompt_type"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="CASCADE"), nullable=False, index=True)
    prompt_type = Column(String(20), nullable=False)  # python, c, aiml
    prompt_text = Column(Text, nullable=False)
    saved = Column(Boolean, default=False)
    video_generated = Column(Boolean, default=False)
    regenerated_count = Column(Integer, default=0)
    generated_via = Column(String(40), default="structured_engine")
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="video_prompts")
    topic = relationship("Topic", back_populates="video_prompts")


class DailyTask(Base):
    __tablename__ = "daily_tasks"
    __table_args__ = (UniqueConstraint("user_id", "scheduled_date", "task_key", name="uq_user_date_task_key"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    plan_id = Column(Integer, ForeignKey("learning_plans.id", ondelete="SET NULL"), nullable=True, index=True)
    curriculum_item_id = Column(Integer, ForeignKey("master_curriculum_items.id", ondelete="SET NULL"), nullable=True)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="SET NULL"), nullable=True)
    scheduled_date = Column(String(20), index=True, nullable=False)  # YYYY-MM-DD
    task_key = Column(String(120), nullable=True)
    subject = Column(String(60), nullable=False)  # GATE, Python, C, DSA, AI/ML, Major Project, Mini Project, B.E. Honours
    title = Column(String(200), nullable=False)
    topic_name = Column(String(180), nullable=False)
    estimated_minutes = Column(Integer, default=45)
    difficulty = Column(String(30), default="Medium")
    status = Column(String(30), default="pending")  # pending, in_progress, completed, needs_revision
    notes = Column(Text, default="")
    ai_rationale = Column(Text, default="")
    is_ai_generated = Column(Boolean, default=True)
    reviewed_manually = Column(Boolean, default=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="daily_tasks")
