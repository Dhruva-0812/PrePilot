from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship

from app.core.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class Assignment(Base):
    __tablename__ = "assignments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="SET NULL"), nullable=True)
    week_number = Column(Integer, default=1, index=True)
    curriculum_week_id = Column(Integer, ForeignKey("curriculum_weeks.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(200), nullable=False)
    subject = Column(String(60), nullable=False)
    description = Column(Text, nullable=False)
    instructions = Column(Text, nullable=False)
    difficulty = Column(String(30), default="Medium")
    due_date = Column(String(20), nullable=False)  # YYYY-MM-DD
    estimated_minutes = Column(Integer, default=60)
    status = Column(String(30), default="not_started")  # not_started, in_progress, submitted, completed, needs_revision
    submission_code = Column(Text, default="")
    submission_text = Column(Text, default="")
    submission_link = Column(String(500), default="")
    feedback = Column(Text, default="")
    submitted_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="assignments")


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    slug = Column(String(120), index=True, nullable=False)
    title = Column(String(200), nullable=False)
    category = Column(String(40), nullable=False)  # major, python_mini, c_mini, aiml_mini
    description = Column(Text, nullable=False)
    problem_statement = Column(Text, nullable=False)
    objectives = Column(JSON, default=list)
    required_concepts = Column(JSON, default=list)
    tools = Column(JSON, default=list)
    modules = Column(JSON, default=list)  # especially for major projects (features/modules/bugs)
    milestones = Column(JSON, default=list)
    tasks = Column(JSON, default=list)  # list of {id, title, done}
    bugs = Column(JSON, default=list)  # list of {id, title, severity, resolved}
    github_url = Column(String(500), default="")
    screenshots = Column(JSON, default=list)
    status = Column(String(30), default="not_started")  # not_started, in_progress, completed
    completion_percent = Column(Integer, default=0)
    evaluation = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="projects")


class StudySession(Base):
    __tablename__ = "study_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    date = Column(String(20), index=True, nullable=False)  # YYYY-MM-DD
    subject = Column(String(60), nullable=False)
    duration_minutes = Column(Integer, default=30)
    problems_solved = Column(Integer, default=0)
    difficulty_easy = Column(Integer, default=0)
    difficulty_medium = Column(Integer, default=0)
    difficulty_hard = Column(Integer, default=0)
    score = Column(Float, nullable=True)
    notes = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    user = relationship("User", back_populates="study_sessions")


class GateMockAttempt(Base):
    __tablename__ = "gate_mock_attempts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(160), nullable=False)
    subject = Column(String(80), nullable=False)
    score = Column(Float, nullable=False)
    max_score = Column(Float, default=100.0)
    accuracy = Column(Float, default=0.0)
    taken_at = Column(String(20), nullable=False)  # YYYY-MM-DD
    created_at = Column(DateTime(timezone=True), default=utcnow)

    user = relationship("User", back_populates="gate_mocks")


class CalendarEvent(Base):
    __tablename__ = "calendar_events"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    event_type = Column(String(40), nullable=False)  # schedule, deadline, mock_test, milestone, exam
    subject = Column(String(60), default="General")
    date = Column(String(20), index=True, nullable=False)  # YYYY-MM-DD
    start_time = Column(String(10), default="09:00")
    end_time = Column(String(10), default="10:30")
    description = Column(Text, default="")
    completed = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="calendar_events")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(180), nullable=False)
    message = Column(Text, nullable=False)
    category = Column(String(40), default="info")  # ai_engine, deadline, achievement, system
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    user = relationship("User", back_populates="notifications")
