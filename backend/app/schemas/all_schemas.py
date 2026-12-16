from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, EmailStr, Field


# ---------- Auth & User ----------
class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    education_level: str = "B.E. / B.Tech CSE"
    learning_goals: List[str] = Field(default_factory=lambda: ["GATE CS 2027", "Software Engineering Placements", "AI/ML Projects"])
    preferred_languages: List[str] = Field(default_factory=lambda: ["Python", "C"])


class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    remember_me: bool = True


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(min_length=8, max_length=128)


class VerifyEmailRequest(BaseModel):
    token: str


class PasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8, max_length=128)


class UserPreferencesOut(BaseModel):
    programming_experience: str
    preferred_languages: List[str]
    dsa_level: str
    gate_status: str
    placement_goals: str
    learning_preferences: List[str]
    daily_study_hours: int
    theme: str
    notifications_enabled: bool
    daily_reminder_time: str
    onboarding_completed: bool
    roadmap_notes: str

    class Config:
        from_attributes = True


class UserOut(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    education_level: str
    learning_goals: List[str]
    preferred_languages: List[str]
    avatar_url: str
    email_verified: bool
    current_phase: str
    streak_days: int
    created_at: datetime
    preferences: Optional[UserPreferencesOut] = None

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class OnboardingRequest(BaseModel):
    programming_experience: str
    preferred_languages: List[str]
    dsa_level: str
    gate_status: str
    placement_goals: str
    learning_preferences: List[str]
    daily_study_hours: int = Field(ge=1, le=14)


class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    education_level: Optional[str] = None
    learning_goals: Optional[List[str]] = None
    preferred_languages: Optional[List[str]] = None
    avatar_url: Optional[str] = None
    current_phase: Optional[str] = None


class PreferencesUpdateRequest(BaseModel):
    programming_experience: Optional[str] = None
    preferred_languages: Optional[List[str]] = None
    dsa_level: Optional[str] = None
    gate_status: Optional[str] = None
    placement_goals: Optional[str] = None
    learning_preferences: Optional[List[str]] = None
    daily_study_hours: Optional[int] = Field(default=None, ge=1, le=14)
    theme: Optional[str] = None
    notifications_enabled: Optional[bool] = None
    daily_reminder_time: Optional[str] = None
    roadmap_notes: Optional[str] = None


# ---------- Learning Hub & Topics ----------
class TopicSummaryOut(BaseModel):
    id: int
    path_id: int
    slug: str
    title: str
    week_number: int
    order_index: int
    difficulty: str
    estimated_minutes: int
    prerequisites: List[str]
    is_gate_relevant: bool
    status: str = "not_started"
    completion_percent: int = 0
    locked: bool = False
    week_status: str = "PUBLISHED"


class LearningPathOut(BaseModel):
    id: int
    slug: str
    title: str
    category: str
    description: str
    difficulty: str
    estimated_hours: int
    accent_color: str
    completion_percent: int = 0
    active_week_number: int = 1
    active_week_id: Optional[int] = None
    active_week_status: str = "PUBLISHED"
    topics: List[TopicSummaryOut] = []


class TopicDetailOut(BaseModel):
    id: int
    path_id: int
    path_slug: str
    path_title: str
    path_category: str
    slug: str
    title: str
    week_number: int
    order_index: int
    difficulty: str
    estimated_minutes: int
    prerequisites: List[str]
    learning_objectives: List[str]
    introduction: str
    explanation: str
    formulas: List[Dict[str, Any]]
    diagram_spec: Dict[str, Any]
    examples: List[Dict[str, Any]]
    python_code: str
    c_code: str
    py_vs_c_comparison: List[Dict[str, Any]]
    time_complexity: str
    space_complexity: str
    common_mistakes: List[str]
    practice_questions: List[Dict[str, Any]]
    interview_questions: List[Dict[str, Any]]
    gate_pyqs: List[Dict[str, Any]]
    assessment: List[Dict[str, Any]]
    is_gate_relevant: bool
    progress_status: str = "not_started"
    completion_percent: int = 0
    notes: str = ""
    assessment_score: Optional[int] = None


class TopicProgressUpdate(BaseModel):
    status: Optional[str] = None
    completion_percent: Optional[int] = Field(default=None, ge=0, le=100)
    notes: Optional[str] = None
    problems_solved: Optional[int] = Field(default=None, ge=0)


class AssessmentSubmitRequest(BaseModel):
    answers: List[int]


# ---------- Video Prompts ----------
class VideoPromptOut(BaseModel):
    id: int
    topic_id: int
    prompt_type: str
    prompt_text: str
    saved: bool
    video_generated: bool
    regenerated_count: int
    generated_via: str
    updated_at: datetime

    class Config:
        from_attributes = True


class VideoPromptRegenerateRequest(BaseModel):
    topic_id: int
    prompt_type: str  # python, c, aiml
    custom_focus: str = ""


class VideoPromptUpdateRequest(BaseModel):
    saved: Optional[bool] = None
    video_generated: Optional[bool] = None
    prompt_text: Optional[str] = None


# ---------- Daily Tasks ----------
class DailyTaskOut(BaseModel):
    id: int
    topic_id: Optional[int]
    scheduled_date: str
    subject: str
    title: str
    topic_name: str
    estimated_minutes: int
    difficulty: str
    status: str
    notes: str
    ai_rationale: str
    is_ai_generated: bool
    reviewed_manually: bool
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DailyTaskCreateRequest(BaseModel):
    scheduled_date: Optional[str] = None
    subject: str
    title: str
    topic_name: str
    estimated_minutes: int = 45
    difficulty: str = "Medium"


class DailyTaskUpdateRequest(BaseModel):
    status: Optional[str] = None  # pending, in_progress, completed, needs_revision
    notes: Optional[str] = None
    reviewed_manually: Optional[bool] = None


class ManualReviewRequest(BaseModel):
    task_id: int
    status: str  # completed, needs_revision, in_progress, pending
    notes: str = ""
    log_minutes: int = 0


# ---------- Assignments ----------
class AssignmentCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    subject: str
    description: str
    instructions: str = ""
    difficulty: str = "Medium"
    due_date: str
    estimated_minutes: int = 60
    topic_id: Optional[int] = None


class AssignmentUpdate(BaseModel):
    status: Optional[str] = None
    submission_code: Optional[str] = None
    submission_text: Optional[str] = None
    submission_link: Optional[str] = None
    feedback: Optional[str] = None


class AssignmentOut(BaseModel):
    id: int
    topic_id: Optional[int]
    week_number: int = 1
    curriculum_week_id: Optional[int] = None
    title: str
    subject: str
    description: str
    instructions: str
    difficulty: str
    due_date: str
    estimated_minutes: int
    status: str
    submission_code: str
    submission_text: str
    submission_link: str
    feedback: str
    submitted_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ---------- Projects ----------
class ProjectOut(BaseModel):
    id: int
    slug: str
    title: str
    category: str
    description: str
    problem_statement: str
    objectives: List[str]
    required_concepts: List[str]
    tools: List[str]
    modules: List[Dict[str, Any]]
    milestones: List[Dict[str, Any]]
    tasks: List[Dict[str, Any]]
    bugs: List[Dict[str, Any]]
    github_url: str
    screenshots: List[str]
    status: str
    completion_percent: int
    evaluation: str
    updated_at: datetime

    class Config:
        from_attributes = True


class ProjectUpdate(BaseModel):
    status: Optional[str] = None
    completion_percent: Optional[int] = Field(default=None, ge=0, le=100)
    github_url: Optional[str] = None
    screenshots: Optional[List[str]] = None
    tasks: Optional[List[Dict[str, Any]]] = None
    modules: Optional[List[Dict[str, Any]]] = None
    milestones: Optional[List[Dict[str, Any]]] = None
    bugs: Optional[List[Dict[str, Any]]] = None
    evaluation: Optional[str] = None


# ---------- Analytics & Sessions ----------
class StudySessionCreate(BaseModel):
    date: Optional[str] = None
    subject: str
    duration_minutes: int = Field(ge=5, le=720)
    problems_solved: int = Field(default=0, ge=0)
    difficulty_easy: int = Field(default=0, ge=0)
    difficulty_medium: int = Field(default=0, ge=0)
    difficulty_hard: int = Field(default=0, ge=0)
    notes: str = ""


class GateMockCreate(BaseModel):
    title: str
    subject: str
    score: float = Field(ge=0, le=100)
    max_score: float = 100.0
    accuracy: float = Field(ge=0, le=100)
    taken_at: Optional[str] = None


# ---------- Calendar & Notifications ----------
class CalendarEventCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    event_type: str  # schedule, deadline, mock_test, milestone, exam
    subject: str = "General"
    date: str
    start_time: str = "09:00"
    end_time: str = "10:30"
    description: str = ""


class CalendarEventUpdate(BaseModel):
    title: Optional[str] = None
    event_type: Optional[str] = None
    subject: Optional[str] = None
    date: Optional[str] = None
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None


class CalendarEventOut(BaseModel):
    id: int
    title: str
    event_type: str
    subject: str
    date: str
    start_time: str
    end_time: str
    description: str
    completed: bool

    class Config:
        from_attributes = True


class NotificationOut(BaseModel):
    id: int
    title: str
    message: str
    category: str
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True
