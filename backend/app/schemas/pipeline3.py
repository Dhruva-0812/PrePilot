from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field


class SupplementaryDSAProblemPayload(BaseModel):
    title: str = Field(min_length=3, max_length=180)
    topic: str = Field(min_length=2)
    pattern: str = Field(min_length=2)
    difficulty: str = Field(pattern="^(Easy|Medium|Hard)$")
    summary: str = Field(min_length=15)
    hints: List[str] = Field(min_length=1)


class WeeklyDSAGenerationPayload(BaseModel):
    title: str = Field(min_length=4)
    adaptation_notes: str = Field(min_length=10)
    supplementary_problems: List[SupplementaryDSAProblemPayload] = Field(min_length=1, max_length=4)


class DSAProblemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    title: str
    platform: str
    url: str
    topic: str
    pattern: str
    difficulty: str
    summary: str
    hints: List[str]
    is_original: bool
    linked_code_slug: Optional[str] = None


class DSAAttemptOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    weekly_assignment_id: int
    problem_id: int
    problem_name: str
    platform: str
    url: str
    topic: str
    pattern: str
    difficulty: str
    attempts: int
    accepted: bool
    time_taken_minutes: int
    hints_used: int
    review_status: str
    notes: str
    updated_at: datetime


class DSAAttemptUpdateRequest(BaseModel):
    attempts: Optional[int] = Field(default=None, ge=0)
    accepted: Optional[bool] = None
    time_taken_minutes: Optional[int] = Field(default=None, ge=0)
    hints_used: Optional[int] = Field(default=None, ge=0)
    review_status: Optional[str] = None  # not_reviewed, needs_review, reviewed, mastered
    notes: Optional[str] = None


class WeeklyDSAAssignmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    week_number: int = 1
    curriculum_week_id: Optional[int] = None
    week_start: str
    week_end: str
    title: str
    completed_topics: List[str]
    weak_patterns: List[str]
    difficulty_distribution: Dict[str, int]
    adaptation_notes: str
    generated_via: str
    status: str
    created_at: datetime
    attempts: List[DSAAttemptOut] = []


class WeeklyProgressReportOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    week_number: int = 1
    curriculum_week_id: Optional[int] = None
    week_start: str
    week_end: str
    summary_markdown: str
    metrics: Dict[str, Any]
    weak_patterns: List[str]
    recommendations: List[str]
    acceptance_rate: float
    avg_review_score: float
    generated_via: str
    created_at: datetime
