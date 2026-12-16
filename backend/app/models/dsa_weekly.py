from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from app.core.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class DSAProblem(Base):
    __tablename__ = "dsa_problem_bank"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(140), unique=True, index=True, nullable=False)
    title = Column(String(200), nullable=False)
    platform = Column(String(40), nullable=False)  # LeetCode, HackerRank, PrepPilot Original
    url = Column(String(500), default="")
    topic = Column(String(80), index=True, nullable=False)  # Arrays, Strings, Hashing, Trees, Graphs, DP, etc.
    pattern = Column(String(80), index=True, nullable=False)  # Two Pointers, Sliding Window, Binary Search, BFS/DFS, etc.
    difficulty = Column(String(20), index=True, nullable=False)  # Easy, Medium, Hard
    summary = Column(Text, default="")
    hints = Column(JSON, default=list)
    is_original = Column(Boolean, default=False)
    linked_code_slug = Column(String(120), nullable=True)  # optional link to Code Lab problem
    created_at = Column(DateTime(timezone=True), default=utcnow)


class WeeklyDSAAssignment(Base):
    __tablename__ = "weekly_dsa_assignments"
    __table_args__ = (UniqueConstraint("user_id", "week_start", name="uq_user_weekly_dsa"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    week_number = Column(Integer, default=1, index=True)
    curriculum_week_id = Column(Integer, ForeignKey("curriculum_weeks.id", ondelete="SET NULL"), nullable=True)
    week_start = Column(String(20), index=True, nullable=False)  # YYYY-MM-DD
    week_end = Column(String(20), nullable=False)
    title = Column(String(200), nullable=False)
    completed_topics = Column(JSON, default=list)
    weak_patterns = Column(JSON, default=list)
    difficulty_distribution = Column(JSON, default=dict)  # {easy: 30, medium: 50, hard: 20}
    adaptation_notes = Column(Text, default="")
    generated_via = Column(String(40), default="structured_engine")
    status = Column(String(30), default="active")
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    attempts = relationship("DSAAttempt", back_populates="weekly_assignment", cascade="all, delete-orphan", order_by="DSAAttempt.id")


class DSAAttempt(Base):
    __tablename__ = "dsa_attempts"
    __table_args__ = (UniqueConstraint("weekly_assignment_id", "problem_id", name="uq_weekly_attempt_problem"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    weekly_assignment_id = Column(Integer, ForeignKey("weekly_dsa_assignments.id", ondelete="CASCADE"), nullable=False, index=True)
    problem_id = Column(Integer, ForeignKey("dsa_problem_bank.id", ondelete="CASCADE"), nullable=False)
    problem_name = Column(String(200), nullable=False)
    platform = Column(String(40), nullable=False)
    url = Column(String(500), default="")
    topic = Column(String(80), nullable=False)
    pattern = Column(String(80), default="")
    difficulty = Column(String(20), nullable=False)
    attempts = Column(Integer, default=0)
    accepted = Column(Boolean, default=False)
    time_taken_minutes = Column(Integer, default=0)
    hints_used = Column(Integer, default=0)
    review_status = Column(String(30), default="not_reviewed")  # not_reviewed, needs_review, reviewed, mastered
    notes = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    weekly_assignment = relationship("WeeklyDSAAssignment", back_populates="attempts")
    problem = relationship("DSAProblem")


class WeeklyProgressReport(Base):
    __tablename__ = "weekly_progress_reports"
    __table_args__ = (UniqueConstraint("user_id", "week_start", name="uq_user_weekly_report"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    week_start = Column(String(20), index=True, nullable=False)
    week_end = Column(String(20), nullable=False)
    summary_markdown = Column(Text, nullable=False)
    metrics = Column(JSON, default=dict)
    weak_patterns = Column(JSON, default=list)
    recommendations = Column(JSON, default=list)
    acceptance_rate = Column(Float, default=0.0)
    avg_review_score = Column(Float, default=0.0)
    generated_via = Column(String(40), default="structured_engine")
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)
