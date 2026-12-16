from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator


class WeeklyTopicOutlineSchema(BaseModel):
    slug: str = Field(min_length=2)
    title: str = Field(min_length=2)
    objective: str = Field(min_length=5)


class WeeklyAssignmentSpec(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=10)
    instructions: str = Field(min_length=5)
    difficulty: str = Field(pattern="^(Easy|Medium|Hard)$")


class WeeklyLeetCodePick(BaseModel):
    title: str = Field(min_length=2)
    pattern: str = Field(min_length=2)
    difficulty: str = Field(pattern="^(Easy|Medium|Hard)$")
    url: str = ""


class WeeklyPlanSchema(BaseModel):
    """Strict schema enforced for Gemini one-week-only generation."""

    week_number: int = Field(ge=1)
    title: str = Field(min_length=3, max_length=200)
    weekly_goal: str = Field(min_length=10)
    topics: List[WeeklyTopicOutlineSchema] = Field(min_length=1)
    weekly_assignment: WeeklyAssignmentSpec
    leetcode_recommendations: List[WeeklyLeetCodePick] = Field(default_factory=list)

    @field_validator("topics")
    @classmethod
    def ensure_single_week_topics(cls, v: List[WeeklyTopicOutlineSchema]) -> List[WeeklyTopicOutlineSchema]:
        if len(v) > 8:
            raise ValueError("A single week cannot contain more than 8 topics.")
        return v


class GenerateCurrentWeekRequest(BaseModel):
    max_weeks: int = 1
    weeks: Optional[int] = None
    include_future_weeks: bool = False


class CompleteReviewRequest(BaseModel):
    review_notes: str = ""


class CurriculumWeekOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    course_id: int
    course_slug: str
    week_number: int
    title: str
    outline_topics: List[Dict[str, Any]]
    status: str
    generation_version: int
    idempotency_key: str
    weekly_goal: str
    weekly_additions: Dict[str, Any]
    review_notes: str
    generated_via: str
    published_at: Optional[datetime] = None
    reviewed_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime


class LockedWeekPlaceholderOut(BaseModel):
    week_number: int
    title: str
    status: str = "LOCKED"
    outline_topics: List[Dict[str, Any]]  # Lightweight titles/slugs only; zero lesson content


class CourseWeekHistoryOut(BaseModel):
    course_id: int
    course_slug: str
    course_title: str
    active_week: Optional[CurriculumWeekOut] = None
    completed_weeks: List[CurriculumWeekOut] = []
    locked_weeks: List[LockedWeekPlaceholderOut] = []

