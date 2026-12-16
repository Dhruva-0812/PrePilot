from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class FormulaItem(BaseModel):
    title: str = Field(min_length=1)
    expression: str = Field(min_length=1)
    note: str = ""


class ExampleItem(BaseModel):
    title: str = Field(min_length=1)
    steps: List[str] = Field(min_length=1)
    output: str = Field(min_length=1)


class ComparisonItem(BaseModel):
    aspect: str = Field(min_length=1)
    python: str = Field(min_length=1)
    c: str = Field(min_length=1)


class PracticeQuestionItem(BaseModel):
    question: str = Field(min_length=3)
    hint: str = ""
    solution: str = Field(min_length=3)


class GateQuestionItem(BaseModel):
    year: str = "GATE CS Practice"
    question: str = Field(min_length=5)
    options: List[str] = Field(min_length=2)
    answer: str = Field(min_length=1)
    explanation: str = ""


class InterviewQuestionItem(BaseModel):
    question: str = Field(min_length=3)
    answer: str = Field(min_length=3)


class MajorProjectTaskItem(BaseModel):
    project_name: str = Field(min_length=2)
    project_slug: str = "major-preppilot"
    module: str = Field(min_length=2)
    task_title: str = Field(min_length=3)
    description: str = Field(min_length=5)
    deliverables: List[str] = Field(default_factory=list)


class VideoPromptTriple(BaseModel):
    python: str = Field(min_length=20)
    c: str = Field(min_length=20)
    aiml: str = Field(min_length=20)


class AssessmentQuestionItem(BaseModel):
    question: str = Field(min_length=5)
    options: List[str] = Field(min_length=2)
    correct_index: int = Field(ge=0)
    explanation: str = ""


class DailyLearningPackagePayload(BaseModel):
    """Strict Pydantic contract for Pipeline 1 Gemini output & deterministic fallback."""

    subject: str = Field(min_length=1)
    topic: str = Field(min_length=2)
    learning_objectives: List[str] = Field(min_length=2)
    detailed_explanation: str = Field(min_length=40)
    examples: List[ExampleItem] = Field(min_length=1)
    important_formulas: List[FormulaItem] = Field(min_length=1)
    python_implementation: str = Field(min_length=15)
    c_implementation: str = Field(min_length=15)
    python_c_comparison: List[ComparisonItem] = Field(min_length=2)
    practice_questions: List[PracticeQuestionItem] = Field(min_length=1)
    gate_questions: List[GateQuestionItem] = Field(default_factory=list)
    interview_questions: List[InterviewQuestionItem] = Field(min_length=1)
    major_project_task: MajorProjectTaskItem
    video_prompts: VideoPromptTriple
    daily_assessment: List[AssessmentQuestionItem] = Field(min_length=1)


# ---------- API Response Schemas ----------
class MasterCurriculumItemOut(BaseModel):
    id: int
    track_slug: str
    track_title: str
    category: str
    topic_slug: str
    title: str
    description: str
    week_number: int = 1
    order_index: int
    difficulty: str
    estimated_minutes: int
    dependency_slugs: List[str]
    linked_topic_id: Optional[int] = None
    linked_project_slug: Optional[str] = None
    status: str = "not_started"
    unlocked: bool = True
    unmet_dependencies: List[str] = Field(default_factory=list)


class LessonExplanationOut(BaseModel):
    id: int
    plan_id: int
    topic_id: Optional[int] = None
    week_number: int = 1
    subject: str
    topic: str
    learning_objectives: List[str]
    detailed_explanation: str
    examples: List[Dict[str, Any]]
    important_formulas: List[Dict[str, Any]]
    python_implementation: str
    c_implementation: str
    python_c_comparison: List[Dict[str, Any]]
    practice_questions: List[Dict[str, Any]]
    gate_questions: List[Dict[str, Any]]
    interview_questions: List[Dict[str, Any]]
    major_project_task: Dict[str, Any]
    video_prompts: Dict[str, Any]
    daily_assessment: List[Dict[str, Any]]
    assessment_score: Optional[int] = None
    assessment_answers: Optional[List[int]] = None
    generated_via: str
    created_at: datetime

    class Config:
        from_attributes = True


class LearningPlanOut(BaseModel):
    id: int
    plan_date: str
    week_number: int = 1
    curriculum_week_id: Optional[int] = None
    curriculum_item_id: Optional[int] = None
    topic_id: Optional[int] = None
    subject: str
    topic_title: str
    adaptation_summary: str
    weak_areas: List[str]
    pending_topics: List[str]
    completion_snapshot: Dict[str, Any]
    generated_via: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class PlanAssessmentSubmitRequest(BaseModel):
    answers: List[int]


class ScheduledJobLogOut(BaseModel):
    id: int
    job_name: str
    job_key: str
    user_id: Optional[int] = None
    scheduled_for: str
    timezone: str
    status: str
    attempt: int
    details: Dict[str, Any]
    error_message: str
    started_at: datetime
    finished_at: Optional[datetime] = None

    class Config:
        from_attributes = True
