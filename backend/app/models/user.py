from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship

from app.core.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    education_level = Column(String(100), default="B.E. / B.Tech CSE")
    learning_goals = Column(JSON, default=list)
    preferred_languages = Column(JSON, default=lambda: ["Python", "C"])
    avatar_url = Column(String(500), default="")
    is_active = Column(Boolean, default=True)
    email_verified = Column(Boolean, default=False)
    verification_token_hash = Column(String(128), nullable=True)
    verification_expires_at = Column(DateTime(timezone=True), nullable=True)
    reset_token_hash = Column(String(128), nullable=True)
    reset_expires_at = Column(DateTime(timezone=True), nullable=True)
    current_phase = Column(String(120), default="Foundation & Core Systems")
    streak_days = Column(Integer, default=0)
    last_active_date = Column(String(20), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    preferences = relationship("UserPreferences", back_populates="user", uselist=False, cascade="all, delete-orphan")
    topic_progress = relationship("TopicProgress", back_populates="user", cascade="all, delete-orphan")
    video_prompts = relationship("VideoPrompt", back_populates="user", cascade="all, delete-orphan")
    daily_tasks = relationship("DailyTask", back_populates="user", cascade="all, delete-orphan")
    assignments = relationship("Assignment", back_populates="user", cascade="all, delete-orphan")
    projects = relationship("Project", back_populates="user", cascade="all, delete-orphan")
    study_sessions = relationship("StudySession", back_populates="user", cascade="all, delete-orphan")
    calendar_events = relationship("CalendarEvent", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")
    gate_mocks = relationship("GateMockAttempt", back_populates="user", cascade="all, delete-orphan")


class UserPreferences(Base):
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    programming_experience = Column(String(60), default="Intermediate")
    preferred_languages = Column(JSON, default=lambda: ["Python", "C"])
    dsa_level = Column(String(60), default="Intermediate")
    gate_status = Column(String(80), default="Preparing for GATE 2027 CS")
    placement_goals = Column(String(255), default="Product Engineering & AI/ML Roles")
    learning_preferences = Column(JSON, default=lambda: ["Visual Explanations", "Code-First Labs", "GATE PYQ Practice"])
    daily_study_hours = Column(Integer, default=4)
    theme = Column(String(20), default="dark")
    notifications_enabled = Column(Boolean, default=True)
    daily_reminder_time = Column(String(10), default="08:30")
    onboarding_completed = Column(Boolean, default=False)
    roadmap_notes = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="preferences")
