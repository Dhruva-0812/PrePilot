from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship

from app.core.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class CodeSubmission(Base):
    __tablename__ = "code_submissions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="SET NULL"), nullable=True)
    assignment_id = Column(Integer, ForeignKey("assignments.id", ondelete="SET NULL"), nullable=True)
    problem_slug = Column(String(120), index=True, nullable=True)
    language = Column(String(20), nullable=False)  # python, c
    problem_title = Column(String(200), nullable=False)
    problem_statement = Column(Text, default="")
    source_code = Column(Text, nullable=False)
    status = Column(String(30), nullable=False, default="queued")  # passed, failed, compile_error, runtime_error, timeout, blocked
    passed_cases = Column(Integer, default=0)
    total_cases = Column(Integer, default=0)
    execution_time_ms = Column(Integer, default=0)
    stdout = Column(Text, default="")
    stderr = Column(Text, default="")
    sandbox_mode = Column(String(40), default="isolated_subprocess")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    user = relationship("User")
    test_results = relationship("TestResult", back_populates="submission", cascade="all, delete-orphan", order_by="TestResult.case_index")
    ai_review = relationship("AICodeReview", back_populates="submission", uselist=False, cascade="all, delete-orphan")


class TestResult(Base):
    __tablename__ = "test_results"

    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("code_submissions.id", ondelete="CASCADE"), nullable=False, index=True)
    case_index = Column(Integer, nullable=False)
    case_name = Column(String(120), default="Test Case")
    input_data = Column(Text, default="")
    expected_output = Column(Text, default="")
    actual_output = Column(Text, default="")
    passed = Column(Boolean, default=False)
    execution_time_ms = Column(Integer, default=0)
    error_message = Column(Text, default="")

    submission = relationship("CodeSubmission", back_populates="test_results")


class AICodeReview(Base):
    __tablename__ = "ai_code_reviews"

    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("code_submissions.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    overall_evaluation = Column(Text, nullable=False)
    score = Column(Integer, default=0)
    correctness_verdict = Column(String(60), nullable=False)
    time_complexity = Column(String(120), default="O(n)")
    space_complexity = Column(String(120), default="O(1)")
    bugs = Column(JSON, default=list)
    error_explanation = Column(Text, default="")
    edge_cases = Column(JSON, default=list)
    language_practices = Column(JSON, default=list)
    optimization_suggestions = Column(JSON, default=list)
    improvement_suggestions = Column(JSON, default=list)
    optimized_solution = Column(Text, default="")
    recommended_followup = Column(JSON, default=dict)
    generated_via = Column(String(40), default="structured_engine")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    submission = relationship("CodeSubmission", back_populates="ai_review")
