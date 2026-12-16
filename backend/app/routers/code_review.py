from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.code_review import AICodeReview, CodeSubmission
from app.models.user import User
from app.schemas.pipeline2 import (
    AICodeReviewOut,
    CodeProblemOut,
    CodeSubmissionOut,
    CodeSubmitRequest,
)
from app.services.code_problems import CODING_PROBLEMS
from app.services.code_review_service import submit_and_review_code

router = APIRouter(prefix="/api/code", tags=["code-reviewer"])


@router.get("/problems", response_model=List[CodeProblemOut])
def list_code_problems(current_user: User = Depends(get_current_user)):
    return CODING_PROBLEMS


@router.post("/submit", response_model=CodeSubmissionOut)
def submit_code(
    payload: CodeSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sub = submit_and_review_code(db, current_user, payload)
    loaded = (
        db.query(CodeSubmission)
        .options(joinedload(CodeSubmission.test_results), joinedload(CodeSubmission.ai_review))
        .filter(CodeSubmission.id == sub.id)
        .first()
    )
    return loaded


@router.get("/submissions", response_model=List[CodeSubmissionOut])
def list_submissions(
    limit: int = Query(default=25, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(CodeSubmission)
        .options(joinedload(CodeSubmission.test_results), joinedload(CodeSubmission.ai_review))
        .filter(CodeSubmission.user_id == current_user.id)
        .order_by(CodeSubmission.created_at.desc())
        .limit(limit)
        .all()
    )


@router.get("/submissions/{submission_id}", response_model=CodeSubmissionOut)
def get_submission_detail(
    submission_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sub = (
        db.query(CodeSubmission)
        .options(joinedload(CodeSubmission.test_results), joinedload(CodeSubmission.ai_review))
        .filter(CodeSubmission.id == submission_id, CodeSubmission.user_id == current_user.id)
        .first()
    )
    if not sub:
        raise HTTPException(status_code=404, detail="Submission not found.")
    return sub


@router.get("/reviews", response_model=List[AICodeReviewOut])
def list_code_reviews(
    limit: int = Query(default=25, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(AICodeReview)
        .filter(AICodeReview.user_id == current_user.id)
        .order_by(AICodeReview.created_at.desc())
        .limit(limit)
        .all()
    )
