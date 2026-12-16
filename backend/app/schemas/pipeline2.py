from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field


class CodeTestCaseInput(BaseModel):
    name: str = "Test Case"
    input_data: str = ""
    expected_output: str = ""


class CodeSubmitRequest(BaseModel):
    language: str = Field(description="python or c")
    problem_slug: Optional[str] = None
    problem_title: str = Field(default="Custom Coding Challenge", min_length=2, max_length=200)
    problem_statement: str = Field(default="", max_length=8000)
    source_code: str = Field(min_length=1, max_length=50000)
    topic_id: Optional[int] = None
    assignment_id: Optional[int] = None
    test_cases: List[CodeTestCaseInput] = Field(default_factory=list, max_length=20)


class FollowupProblem(BaseModel):
    title: str = Field(min_length=2)
    difficulty: str = "Medium"
    topic: str = "DSA"
    reason: str = ""


class AICodeReviewPayload(BaseModel):
    """Strict Pydantic contract for Gemini code review feedback."""

    overall_evaluation: str = Field(min_length=10)
    score: int = Field(ge=0, le=100)
    correctness_verdict: str = Field(min_length=2)
    time_complexity: str = Field(min_length=2)
    space_complexity: str = Field(min_length=2)
    bugs: List[str] = Field(default_factory=list)
    error_explanation: str = ""
    edge_cases: List[str] = Field(default_factory=list)
    language_practices: List[str] = Field(default_factory=list)
    optimization_suggestions: List[str] = Field(default_factory=list)
    improvement_suggestions: List[str] = Field(default_factory=list)
    optimized_solution: str = ""
    recommended_followup: FollowupProblem


class TestResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    case_index: int
    case_name: str
    input_data: str
    expected_output: str
    actual_output: str
    passed: bool
    execution_time_ms: int
    error_message: str


class AICodeReviewOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    submission_id: int
    overall_evaluation: str
    score: int
    correctness_verdict: str
    time_complexity: str
    space_complexity: str
    bugs: List[str]
    error_explanation: str
    edge_cases: List[str]
    language_practices: List[str]
    optimization_suggestions: List[str]
    improvement_suggestions: List[str]
    optimized_solution: str
    recommended_followup: Dict[str, Any]
    generated_via: str
    created_at: datetime


class CodeSubmissionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    topic_id: Optional[int] = None
    assignment_id: Optional[int] = None
    problem_slug: Optional[str] = None
    language: str
    problem_title: str
    problem_statement: str
    source_code: str
    status: str
    passed_cases: int
    total_cases: int
    execution_time_ms: int
    stdout: str
    stderr: str
    sandbox_mode: str
    created_at: datetime
    test_results: List[TestResultOut] = []
    ai_review: Optional[AICodeReviewOut] = None


class CodeProblemOut(BaseModel):
    slug: str
    title: str
    topic: str
    difficulty: str
    problem_statement: str
    starter_python: str
    starter_c: str
    test_cases: List[CodeTestCaseInput]
