import json
import logging
import re
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Tuple

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.code_review import AICodeReview, CodeSubmission, TestResult
from app.models.user import User
from app.models.workspace import Notification, StudySession
from app.routers.learning import _update_streak
from app.schemas.pipeline2 import AICodeReviewPayload, CodeSubmitRequest
from app.services.code_problems import get_problem_by_slug
from app.services.sandbox_service import execute_in_sandbox

logger = logging.getLogger(__name__)
settings = get_settings()

SUBMISSION_RATE_LIMIT_WINDOW_MIN = 5
SUBMISSION_RATE_LIMIT_MAX = 30


def _extract_json_block(raw: str) -> str:
    cleaned = raw.strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned)
    if fence:
        return fence.group(1).strip()
    return cleaned


def _authoritative_verdict(exec_result: Dict[str, Any]) -> str:
    status = exec_result["status"]
    passed = exec_result["passed_cases"]
    total = exec_result["total_cases"]
    if status == "passed" and passed == total:
        return f"Accepted ({passed}/{total} test cases passed)"
    if status == "compile_error":
        return "Compilation Error (0 test cases passed)"
    if status == "timeout":
        return f"Time Limit Exceeded ({passed}/{total} test cases passed)"
    if status == "blocked":
        return "Blocked by Sandbox Security Policy"
    if status == "runtime_error":
        return f"Runtime Error ({passed}/{total} test cases passed)"
    return f"Wrong Answer ({passed}/{total} test cases passed)"


def _build_fallback_review(
    language: str,
    problem_title: str,
    source_code: str,
    exec_result: Dict[str, Any],
) -> AICodeReviewPayload:
    verdict = _authoritative_verdict(exec_result)
    passed = exec_result["passed_cases"]
    total = max(1, exec_result["total_cases"])
    status = exec_result["status"]

    pass_ratio = passed / total
    score = int(pass_ratio * 80 + (15 if status == "passed" else 0) + (5 if len(source_code.splitlines()) >= 5 else 0))
    score = max(0, min(100, score))

    bugs: List[str] = []
    if status == "compile_error":
        bugs.append(f"Compilation failed: {exec_result['stderr'][:280]}")
    elif status == "timeout":
        bugs.append("Infinite loop or quadratic blowup exceeded the 3s sandbox CPU/wall-time limit.")
    elif status == "blocked":
        bugs.append(exec_result["stderr"])
    elif passed < total:
        failing = [tr for tr in exec_result["test_results"] if not tr["passed"]]
        for fcase in failing[:3]:
            bugs.append(f"{fcase['case_name']}: {fcase['error_message']}")

    nested_loops = len(re.findall(r"\bfor\b|\bwhile\b", source_code))
    est_time = "O(n^2)" if nested_loops >= 2 and "mid" not in source_code else "O(n log n)" if "sort" in source_code else "O(n)"
    est_space = "O(n)" if any(tok in source_code for tok in ("dict", "seen", "stack", "nums[", "st[")) else "O(1)"

    lang_practices = (
        [
            "Add explicit type annotations on functions and guard empty stdin cleanly.",
            "Prefer single-pass dictionary/set lookups over nested linear scans.",
        ]
        if language == "python"
        else [
            "Check `scanf` return values and enforce buffer length bounds (e.g., `%2047s`).",
            "Avoid fixed-size stack arrays when `n` may vary; validate bounds or use `malloc`/`free`.",
        ]
    )

    return AICodeReviewPayload(
        overall_evaluation=(
            f"Sandbox executed {passed}/{total} test cases for '{problem_title}' in {language.upper()} "
            f"({exec_result['execution_time_ms']} ms total). Authoritative verdict: {verdict}."
        ),
        score=score,
        correctness_verdict=verdict,
        time_complexity=est_time,
        space_complexity=est_space,
        bugs=bugs,
        error_explanation=exec_result["stderr"][:600] if exec_result["stderr"] else (
            "All predefined test cases passed without runtime or compiler errors."
            if status == "passed"
            else "Review the failing test-case expected vs actual stdout diff above."
        ),
        edge_cases=[
            "Empty input / n = 0",
            "Single-element input or duplicate values",
            "Negative numbers and maximum constraint bounds",
        ],
        language_practices=lang_practices,
        optimization_suggestions=[
            "Replace nested scans with a hash map, two pointers, or binary search where applicable.",
            "Minimize redundant I/O allocations inside inner loops.",
        ],
        improvement_suggestions=[
            "Separate core algorithm logic into a pure helper function for easier unit testing.",
            "Document invariant and worst-case time/space complexity in a concise comment.",
        ],
        optimized_solution=source_code,
        recommended_followup={
            "title": "Subarray Sum Equals K" if "Two Sum" in problem_title else "Merge Intervals",
            "difficulty": "Medium",
            "topic": "Arrays & Hashing",
            "reason": "Reinforces single-pass invariant design and hash-based lookup optimization.",
        },
    )


def _call_gemini_code_review(
    language: str,
    problem_title: str,
    problem_statement: str,
    source_code: str,
    exec_result: Dict[str, Any],
    fallback: AICodeReviewPayload,
) -> Tuple[AICodeReviewPayload, str]:
    if not settings.GEMINI_API_KEY:
        return fallback, "structured_engine"

    verdict = _authoritative_verdict(exec_result)
    schema_hint = json.dumps(AICodeReviewPayload.model_json_schema(), indent=2)
    prompt = (
        f"You are PrepPilot's Senior Code Reviewer.\n"
        f"CRITICAL RULE: The sandbox execution results below are AUTHORITATIVE. "
        f"You MUST NOT claim tests passed if passed_cases < total_cases or status != 'passed'.\n\n"
        f"Problem: {problem_title}\n"
        f"Statement: {problem_statement}\n"
        f"Language: {language}\n"
        f"Authoritative Execution Status: {exec_result['status']}\n"
        f"Authoritative Verdict: {verdict}\n"
        f"Stdout: {exec_result['stdout'][:1000]}\n"
        f"Stderr: {exec_result['stderr'][:1000]}\n"
        f"Test Cases: {json.dumps(exec_result['test_results'])}\n\n"
        f"Source Code:\n```{language}\n{source_code}\n```\n\n"
        f"Evaluate on: Correctness, Time complexity, Space complexity, Code quality, Edge cases, "
        f"Language-specific practices, and Optimization suggestions.\n"
        f"Return ONLY valid JSON matching:\n{schema_hint}"
    )

    try:
        from google import genai

        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=prompt,
            config={"response_mime_type": "application/json"},
        )
        raw = (response.text or "").strip()
        data = json.loads(_extract_json_block(raw))
        # Enforce authoritative execution verdict
        data["correctness_verdict"] = verdict
        if exec_result["status"] != "passed" and int(data.get("score", 0)) >= 90:
            data["score"] = min(65, int(data.get("score", 60)))
        validated = AICodeReviewPayload.model_validate(data)
        return validated, "gemini_api"
    except Exception as exc:
        logger.warning("Gemini code review failed, using structured fallback: %s", exc)
        return fallback, "structured_engine"


def submit_and_review_code(
    db: Session,
    user: User,
    payload: CodeSubmitRequest,
    enforce_rate_limit: bool = True,
) -> CodeSubmission:
    lang = payload.language.strip().lower()
    if lang not in ("python", "c"):
        raise HTTPException(status_code=400, detail="Unsupported language. Only 'python' and 'c' are allowed.")

    if enforce_rate_limit:
        cutoff = datetime.now(timezone.utc) - timedelta(minutes=SUBMISSION_RATE_LIMIT_WINDOW_MIN)
        recent_count = (
            db.query(CodeSubmission)
            .filter(CodeSubmission.user_id == user.id, CodeSubmission.created_at >= cutoff)
            .count()
        )
        if recent_count >= SUBMISSION_RATE_LIMIT_MAX:
            raise HTTPException(
                status_code=429,
                detail=f"Submission rate limit exceeded (max {SUBMISSION_RATE_LIMIT_MAX} per {SUBMISSION_RATE_LIMIT_WINDOW_MIN} mins).",
            )

    problem_meta = get_problem_by_slug(payload.problem_slug)
    problem_title = payload.problem_title
    problem_statement = payload.problem_statement
    test_cases = [tc.model_dump() for tc in payload.test_cases]

    if problem_meta:
        if problem_title == "Custom Coding Challenge":
            problem_title = problem_meta["title"]
        if not problem_statement:
            problem_statement = problem_meta["problem_statement"]
        if not test_cases:
            test_cases = problem_meta["test_cases"]

    submission = CodeSubmission(
        user_id=user.id,
        topic_id=payload.topic_id,
        assignment_id=payload.assignment_id,
        problem_slug=payload.problem_slug,
        language=lang,
        problem_title=problem_title,
        problem_statement=problem_statement,
        source_code=payload.source_code,
        status="queued",
    )
    db.add(submission)
    db.flush()

    # Step 3-5: Execute in isolated sandbox
    exec_result = execute_in_sandbox(lang, payload.source_code, test_cases)
    submission.status = exec_result["status"]
    submission.passed_cases = exec_result["passed_cases"]
    submission.total_cases = exec_result["total_cases"]
    submission.execution_time_ms = exec_result["execution_time_ms"]
    submission.stdout = exec_result["stdout"]
    submission.stderr = exec_result["stderr"]
    submission.sandbox_mode = exec_result["sandbox_mode"]

    for tr in exec_result["test_results"]:
        db.add(
            TestResult(
                submission_id=submission.id,
                case_index=tr["case_index"],
                case_name=tr["case_name"],
                input_data=tr["input_data"],
                expected_output=tr["expected_output"],
                actual_output=tr["actual_output"],
                passed=tr["passed"],
                execution_time_ms=tr["execution_time_ms"],
                error_message=tr["error_message"],
            )
        )

    # Step 6-9: Authoritative execution + Gemini structured code review
    fallback = _build_fallback_review(lang, problem_title, payload.source_code, exec_result)
    review_payload, via = _call_gemini_code_review(
        language=lang,
        problem_title=problem_title,
        problem_statement=problem_statement,
        source_code=payload.source_code,
        exec_result=exec_result,
        fallback=fallback,
    )

    db.add(
        AICodeReview(
            submission_id=submission.id,
            user_id=user.id,
            overall_evaluation=review_payload.overall_evaluation,
            score=review_payload.score,
            correctness_verdict=review_payload.correctness_verdict,
            time_complexity=review_payload.time_complexity,
            space_complexity=review_payload.space_complexity,
            bugs=review_payload.bugs,
            error_explanation=review_payload.error_explanation,
            edge_cases=review_payload.edge_cases,
            language_practices=review_payload.language_practices,
            optimization_suggestions=review_payload.optimization_suggestions,
            improvement_suggestions=review_payload.improvement_suggestions,
            optimized_solution=review_payload.optimized_solution,
            recommended_followup=review_payload.recommended_followup.model_dump(),
            generated_via=via,
        )
    )

    if exec_result["status"] == "passed":
        _update_streak(user)
        db.add(
            StudySession(
                user_id=user.id,
                date=datetime.now(timezone.utc).date().isoformat(),
                subject="Python" if lang == "python" else "C",
                duration_minutes=20,
                problems_solved=1,
                difficulty_medium=1,
                score=float(review_payload.score),
                notes=f"Solved '{problem_title}' in {lang.upper()} ({exec_result['passed_cases']}/{exec_result['total_cases']} passed)",
            )
        )

    db.add(
        Notification(
            user_id=user.id,
            title=f"Code Review Ready: {problem_title}",
            message=f"{review_payload.correctness_verdict} · Score {review_payload.score}/100 ({lang.upper()})",
            category="ai_engine",
        )
    )

    db.commit()
    db.refresh(submission)
    return submission
