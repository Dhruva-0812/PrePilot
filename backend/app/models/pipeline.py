from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Index, Integer, JSON, String, Text, UniqueConstraint, text
from sqlalchemy.orm import relationship

from app.core.database import Base


def utcnow():
    return datetime.now(timezone.utc)


ACTIVE_WEEK_STATUSES = ("GENERATING", "PUBLISHED", "IN_PROGRESS", "REVIEW_PENDING")


class CurriculumWeek(Base):
    __tablename__ = "curriculum_weeks"
    __table_args__ = (
        UniqueConstraint("user_id", "course_id", "week_number", name="uq_user_course_week"),
        Index(
            "uq_one_active_week_per_user_course",
            "user_id",
            "course_id",
            unique=True,
            sqlite_where=text("status IN ('GENERATING', 'PUBLISHED', 'IN_PROGRESS', 'REVIEW_PENDING')"),
            postgresql_where=text("status IN ('GENERATING', 'PUBLISHED', 'IN_PROGRESS', 'REVIEW_PENDING')"),
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    course_id = Column(Integer, ForeignKey("learning_paths.id", ondelete="CASCADE"), nullable=False, index=True)
    course_slug = Column(String(80), index=True, nullable=False)
    week_number = Column(Integer, nullable=False, index=True)
    title = Column(String(200), nullable=False)
    outline_topics = Column(JSON, default=list)  # Lightweight topic titles/slugs only
    status = Column(String(30), nullable=False, default="LOCKED", index=True)
    generation_version = Column(Integer, nullable=False, default=1)
    idempotency_key = Column(String(180), unique=True, nullable=False)
    weekly_goal = Column(Text, default="")
    weekly_additions = Column(JSON, default=dict)
    review_notes = Column(Text, default="")
    generated_via = Column(String(40), default="structured_engine")
    published_at = Column(DateTime(timezone=True), nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User")
    course = relationship("LearningPath")


class MasterCurriculumItem(Base):
    __tablename__ = "master_curriculum_items"

    id = Column(Integer, primary_key=True, index=True)
    track_slug = Column(String(60), index=True, nullable=False)  # gate_cs_2027, python, c, dsa, aiml, major_preppilot, major_gridsense, mini_projects, be_honours
    track_title = Column(String(140), nullable=False)
    category = Column(String(60), index=True, nullable=False)  # GATE, Python, C, DSA, AI/ML, Major Project, Mini Project, B.E. Honours
    topic_slug = Column(String(140), unique=True, index=True, nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, default="")
    week_number = Column(Integer, default=1, index=True)
    order_index = Column(Integer, default=0, index=True)
    difficulty = Column(String(30), default="Medium")
    estimated_minutes = Column(Integer, default=45)
    dependency_slugs = Column(JSON, default=list)  # list of topic_slug dependencies
    linked_topic_id = Column(Integer, ForeignKey("topics.id", ondelete="SET NULL"), nullable=True)
    linked_project_slug = Column(String(120), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    linked_topic = relationship("Topic")


class LearningPlan(Base):
    __tablename__ = "learning_plans"
    __table_args__ = (UniqueConstraint("user_id", "plan_date", name="uq_user_learning_plan_date"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    plan_date = Column(String(20), index=True, nullable=False)  # YYYY-MM-DD (Asia/Kolkata)
    week_number = Column(Integer, default=1, index=True)
    curriculum_week_id = Column(Integer, ForeignKey("curriculum_weeks.id", ondelete="SET NULL"), nullable=True)
    curriculum_item_id = Column(Integer, ForeignKey("master_curriculum_items.id", ondelete="SET NULL"), nullable=True)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="SET NULL"), nullable=True)
    subject = Column(String(80), nullable=False)
    topic_title = Column(String(200), nullable=False)
    adaptation_summary = Column(Text, default="")
    weak_areas = Column(JSON, default=list)
    pending_topics = Column(JSON, default=list)
    completion_snapshot = Column(JSON, default=dict)
    generated_via = Column(String(40), default="structured_engine")
    status = Column(String(30), default="active")  # active, completed, needs_revision
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User")
    curriculum_item = relationship("MasterCurriculumItem")
    topic = relationship("Topic")
    lesson = relationship("LessonExplanation", back_populates="plan", uselist=False, cascade="all, delete-orphan")


class LessonExplanation(Base):
    __tablename__ = "lesson_explanations"
    __table_args__ = (UniqueConstraint("plan_id", name="uq_lesson_plan_id"),)

    id = Column(Integer, primary_key=True, index=True)
    plan_id = Column(Integer, ForeignKey("learning_plans.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="SET NULL"), nullable=True)
    week_number = Column(Integer, default=1, index=True)
    subject = Column(String(80), nullable=False)
    topic = Column(String(200), nullable=False)
    learning_objectives = Column(JSON, default=list)
    detailed_explanation = Column(Text, nullable=False)
    examples = Column(JSON, default=list)
    important_formulas = Column(JSON, default=list)
    python_implementation = Column(Text, default="")
    c_implementation = Column(Text, default="")
    python_c_comparison = Column(JSON, default=list)
    practice_questions = Column(JSON, default=list)
    gate_questions = Column(JSON, default=list)
    interview_questions = Column(JSON, default=list)
    major_project_task = Column(JSON, default=dict)
    video_prompts = Column(JSON, default=dict)  # {python, c, aiml}
    daily_assessment = Column(JSON, default=list)
    assessment_score = Column(Integer, nullable=True)
    assessment_answers = Column(JSON, nullable=True)
    generated_via = Column(String(40), default="structured_engine")
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    plan = relationship("LearningPlan", back_populates="lesson")


class ProjectMilestone(Base):
    __tablename__ = "project_milestones"
    __table_args__ = (UniqueConstraint("user_id", "project_slug", "title", name="uq_user_project_milestone"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=True, index=True)
    project_slug = Column(String(120), index=True, nullable=False)
    title = Column(String(200), nullable=False)
    module_name = Column(String(120), default="Core")
    description = Column(Text, default="")
    due_label = Column(String(60), default="Week 1")
    status = Column(String(30), default="pending")  # pending, in_progress, completed
    order_index = Column(Integer, default=0)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class ScheduledJobLog(Base):
    __tablename__ = "scheduled_job_logs"
    __table_args__ = (UniqueConstraint("job_name", "job_key", name="uq_scheduled_job_name_key"),)

    id = Column(Integer, primary_key=True, index=True)
    job_name = Column(String(80), index=True, nullable=False)
    job_key = Column(String(120), index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    scheduled_for = Column(String(40), nullable=False)
    timezone = Column(String(40), default="Asia/Kolkata")
    status = Column(String(30), default="running")  # running, success, failed, skipped
    attempt = Column(Integer, default=1)
    details = Column(JSON, default=dict)
    error_message = Column(Text, default="")
    started_at = Column(DateTime(timezone=True), default=utcnow)
    finished_at = Column(DateTime(timezone=True), nullable=True)
