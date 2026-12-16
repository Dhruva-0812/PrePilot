import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.database import Base, SessionLocal, engine
from app.core.migrations import run_schema_migrations
from app.models import *  # noqa: F401, F403
from app.routers import analytics, auth, code_review, dsa_weekly, learning, plans, profile, tasks, video_prompts, weeks, workspace
from app.services.dsa_bank_seed import seed_dsa_problem_bank
from app.services.master_curriculum import seed_master_curriculum
from app.services.scheduler_service import start_scheduler, stop_scheduler
from app.services.seed_curriculum import seed_curriculum
from app.services.week_service import migrate_existing_users_to_one_week

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    run_schema_migrations(engine)
    db = SessionLocal()
    try:
        seed_curriculum(db)
        seed_master_curriculum(db)
        seed_dsa_problem_bank(db)
        migrate_existing_users_to_one_week(db)
    finally:
        db.close()
    if os.environ.get("PREPPILOT_DISABLE_SCHEDULER") != "1":
        start_scheduler()
    try:
        yield
    finally:
        stop_scheduler()


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="PrepPilot AI-Powered Personal Learning Platform API",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(learning.router)
app.include_router(video_prompts.router)
app.include_router(tasks.router)
app.include_router(plans.router)
app.include_router(weeks.router)
app.include_router(code_review.router)
app.include_router(dsa_weekly.router)
app.include_router(workspace.router)
app.include_router(analytics.router)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "service": "preppilot-api"}
