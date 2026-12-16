from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import (
    create_access_token,
    generate_token,
    get_current_user,
    hash_password,
    hash_token,
    verify_password,
)
from app.models.user import User, UserPreferences
from app.schemas.all_schemas import (
    ForgotPasswordRequest,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
    TokenResponse,
    UserOut,
    VerifyEmailRequest,
)
from app.services.seed_projects import seed_user_workspace
from app.services.week_service import migrate_existing_users_to_one_week

router = APIRouter(prefix="/api/auth", tags=["auth"])
settings = get_settings()


@router.get("/config")
def auth_config():
    return {
        "google_enabled": bool(settings.GOOGLE_CLIENT_ID),
        "google_client_id": settings.GOOGLE_CLIENT_ID or None,
    }


@router.post("/register")
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    email_lower = payload.email.lower().strip()
    existing = db.query(User).filter(User.email == email_lower).first()
    if existing:
        raise HTTPException(status_code=400, detail="An account with this email already exists.")

    raw_verify_token = generate_token(24)
    user = User(
        full_name=payload.full_name.strip(),
        email=email_lower,
        hashed_password=hash_password(payload.password),
        education_level=payload.education_level,
        learning_goals=payload.learning_goals,
        preferred_languages=payload.preferred_languages,
        email_verified=False,
        verification_token_hash=hash_token(raw_verify_token),
        verification_expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
    )
    db.add(user)
    db.flush()

    prefs = UserPreferences(
        user_id=user.id,
        preferred_languages=payload.preferred_languages,
        onboarding_completed=False,
    )
    db.add(prefs)
    db.commit()
    db.refresh(user)

    # Initialize user's project workspace, starter assignments, calendar, and Week 1 ONLY
    seed_user_workspace(db, user.id)
    migrate_existing_users_to_one_week(db)

    token = create_access_token(str(user.id))
    resp = {
        "access_token": token,
        "token_type": "bearer",
        "user": UserOut.model_validate(user),
    }
    if settings.ENVIRONMENT == "development":
        resp["dev_verification_token"] = raw_verify_token
    return resp


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    email_lower = payload.email.lower().strip()
    user = db.query(User).filter(User.email == email_lower).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    expires = timedelta(days=14) if payload.remember_me else timedelta(hours=12)
    token = create_access_token(str(user.id), expires_delta=expires)
    return TokenResponse(access_token=token, user=UserOut.model_validate(user))


@router.post("/forgot-password")
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    email_lower = payload.email.lower().strip()
    user = db.query(User).filter(User.email == email_lower).first()
    dev_token = None
    if user:
        raw_reset = generate_token(24)
        user.reset_token_hash = hash_token(raw_reset)
        user.reset_expires_at = datetime.now(timezone.utc) + timedelta(hours=1)
        db.commit()
        if settings.ENVIRONMENT == "development":
            dev_token = raw_reset

    result = {"message": "If an account exists for that email, password reset instructions have been issued."}
    if dev_token:
        result["dev_reset_token"] = dev_token
    return result


@router.post("/reset-password")
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    token_hash = hash_token(payload.token.strip())
    user = db.query(User).filter(User.reset_token_hash == token_hash).first()
    if not user or not user.reset_expires_at:
        raise HTTPException(status_code=400, detail="Invalid or expired reset token.")

    exp = user.reset_expires_at
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    if exp < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Reset token has expired.")

    user.hashed_password = hash_password(payload.new_password)
    user.reset_token_hash = None
    user.reset_expires_at = None
    db.commit()
    return {"message": "Password has been reset successfully. You can now log in."}


@router.post("/verify-email")
def verify_email(payload: VerifyEmailRequest, db: Session = Depends(get_db)):
    token_hash = hash_token(payload.token.strip())
    user = db.query(User).filter(User.verification_token_hash == token_hash).first()
    if not user or not user.verification_expires_at:
        raise HTTPException(status_code=400, detail="Invalid or expired verification token.")

    exp = user.verification_expires_at
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    if exp < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Verification token has expired.")

    user.email_verified = True
    user.verification_token_hash = None
    user.verification_expires_at = None
    db.commit()
    return {"message": "Email verified successfully.", "email_verified": True}


@router.post("/resend-verification")
def resend_verification(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.email_verified:
        return {"message": "Email is already verified."}
    raw_token = generate_token(24)
    current_user.verification_token_hash = hash_token(raw_token)
    current_user.verification_expires_at = datetime.now(timezone.utc) + timedelta(hours=24)
    db.commit()
    resp = {"message": "Verification token generated."}
    if settings.ENVIRONMENT == "development":
        resp["dev_verification_token"] = raw_token
    return resp


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return UserOut.model_validate(current_user)
