import json
import os
import tempfile
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError

_tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp.close()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp.name}"
os.environ["ENVIRONMENT"] = "development"

from app.core.database import Base, SessionLocal, engine  # noqa: E402
from app.core.migrations import run_schema_migrations  # noqa: E402
from app.main import app  # noqa: E402
from app.models.learning import LearningPath, Topic, TopicProgress  # noqa: E402
from app.models.pipeline import CurriculumWeek  # noqa: E402
from app.models.user import User  # noqa: E402
from app.models.workspace import Assignment  # noqa: E402
from app.services.daily_learning_service import generate_daily_learning_plan_for_user  # noqa: E402
from app.services.master_curriculum import seed_master_curriculum  # noqa: E402
from app.services.seed_curriculum import archive_unstarted_future_weeks, seed_curriculum  # noqa: E402
from app.services.week_service import generate_current_week, migrate_existing_users_to_one_week  # noqa: E402


@pytest.fixture(scope="module")
def client():
    Base.metadata.create_all(bind=engine)
    run_schema_migrations(engine)
    db = SessionLocal()
    seed_curriculum(db)
    seed_master_curriculum(db)
    db.close()
    with TestClient(app) as c:
        yield c


def _register(client: TestClient, email: str) -> dict:
    r = client.post(
        "/api/auth/register",
        json={
            "full_name": "One Week Tester",
            "email": email,
            "password": "StrongPassword123!",
            "education_level": "B.E. CSE",
            "learning_goals": ["DSA", "GATE CS 2027"],
            "preferred_languages": ["Python", "C"],
        },
    )
    assert r.status_code == 200, r.text
    return r.json()


def test_one_week_rule_and_future_weeks_locked(client: TestClient):
    auth = _register(client, "oneweek1@preppilot.dev")
    headers = {"Authorization": f"Bearer {auth['access_token']}"}
    user_id = auth["user"]["id"]

    # 1. Seeded Week 2+ topics must NOT contain pre-generated lesson content
    db = SessionLocal()
    try:
        w2_topics = db.query(Topic).filter(Topic.week_number >= 2).all()
        assert len(w2_topics) > 0
        assert all((t.explanation or "") == "" and (t.python_code or "") == "" for t in w2_topics)
        python_path = db.query(LearningPath).filter(LearningPath.slug == "python").first()
        py_course_id = python_path.id
    finally:
        db.close()

    # 2. Learning paths show Week 1 active and Week 2+ locked
    paths = client.get("/api/learning/paths", headers=headers).json()
    py_path = next(p for p in paths if p["slug"] == "python")
    assert py_path["active_week_number"] == 1
    w1_topics = [t for t in py_path["topics"] if t["week_number"] == 1]
    w2_plus = [t for t in py_path["topics"] if t["week_number"] >= 2]
    assert all(t["locked"] is False for t in w1_topics)
    assert all(t["locked"] is True and t["week_status"] == "LOCKED" for t in w2_plus)

    # 3. Accessing Week 1 topic succeeds; accessing Week 2 topic is blocked (403)
    ok_t = client.get(f"/api/learning/topics/{w1_topics[0]['slug']}", headers=headers)
    assert ok_t.status_code == 200
    locked_t = client.get(f"/api/learning/topics/{w2_plus[0]['slug']}", headers=headers)
    assert locked_t.status_code == 403

    # 4. History endpoint returns active Week 1 and LOCKED placeholders for Weeks 2+
    hist = client.get(f"/api/courses/{py_course_id}/weeks/history", headers=headers)
    assert hist.status_code == 200
    hjson = hist.json()
    assert hjson["active_week"]["week_number"] == 1
    assert len(hjson["completed_weeks"]) == 0
    assert len(hjson["locked_weeks"]) >= 3
    assert all(lw["status"] == "LOCKED" for lw in hjson["locked_weeks"])

    # 5. Repeated generate-current returns the SAME Week 1 and creates NO duplicates
    g1 = client.post(f"/api/courses/{py_course_id}/weeks/generate-current", headers=headers, json={"max_weeks": 1})
    assert g1.status_code == 200
    g2 = client.post(f"/api/courses/{py_course_id}/weeks/generate-current", headers=headers, json={"max_weeks": 1})
    assert g2.status_code == 200
    assert g1.json()["id"] == g2.json()["id"]
    assert g1.json()["week_number"] == 1

    # 6. Client passing weeks=4 or max_weeks=4 is rejected with 400
    bad_w = client.post(f"/api/courses/{py_course_id}/weeks/generate-current", headers=headers, json={"weeks": 4, "max_weeks": 4})
    assert bad_w.status_code == 400

    # 7. Cannot release Week 2 before completing review of Week 1
    wk1_id = g1.json()["id"]
    premature = client.post(f"/api/weeks/{wk1_id}/release-next", headers=headers)
    assert premature.status_code == 409

    # 8. Complete review -> release Week 2 -> Week 2 unlocks with assignment & LeetCode picks; Week 3 stays locked
    rev = client.post(f"/api/weeks/{wk1_id}/complete-review", headers=headers, json={"review_notes": "Week 1 mastered"})
    assert rev.status_code == 200
    assert rev.json()["status"] == "COMPLETED"

    with patch("app.services.week_service.settings.GEMINI_API_KEY", ""):
        rel = client.post(f"/api/weeks/{wk1_id}/release-next", headers=headers)
        assert rel.status_code == 200
        assert rel.json()["week_number"] == 2
        assert rel.json()["status"] == "PUBLISHED"
        assert rel.json()["weekly_additions"].get("assignment_title")

    # Week 2 topic is now accessible, Week 3 is still 403
    w2_topic_slug = next(t["slug"] for t in py_path["topics"] if t["week_number"] == 2)
    w3_topic_slug = next(t["slug"] for t in py_path["topics"] if t["week_number"] == 3)
    assert client.get(f"/api/learning/topics/{w2_topic_slug}", headers=headers).status_code == 200
    assert client.get(f"/api/learning/topics/{w3_topic_slug}", headers=headers).status_code == 403

    # Verify DB-level partial unique index rejects inserting a second active week for the same (user, course)
    db = SessionLocal()
    try:
        dup_wk = CurriculumWeek(
            user_id=user_id,
            course_id=py_course_id,
            course_slug="python",
            week_number=99,
            title="Illegal Extra Active Week",
            outline_topics=[],
            status="PUBLISHED",
            generation_version=1,
            idempotency_key=f"u{user_id}:c{py_course_id}:w99:v1",
        )
        db.add(dup_wk)
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()
    finally:
        db.close()


def test_gemini_wrong_week_rejected_and_daily_stays_in_active_week(client: TestClient):
    auth = _register(client, "oneweek_gemini@preppilot.dev")
    headers = {"Authorization": f"Bearer {auth['access_token']}"}
    user_id = auth["user"]["id"]

    # Daily plan stays inside active Week 1
    with patch("app.services.daily_learning_service.settings.GEMINI_API_KEY", ""):
        today_plan = client.get("/api/plans/today?date=2026-12-15", headers=headers)
        assert today_plan.status_code == 200
        assert today_plan.json()["plan"]["week_number"] == 1
        assert today_plan.json()["lesson"]["week_number"] == 1

    # Mock Gemini returning wrong week_number (2 instead of 1) during release/generation -> must be rejected!
    db = SessionLocal()
    try:
        usr = db.query(User).filter(User.id == user_id).first()
        dsa_path = db.query(LearningPath).filter(LearningPath.slug == "dsa").first()
        wk1 = (
            db.query(CurriculumWeek)
            .filter(CurriculumWeek.user_id == user_id, CurriculumWeek.course_id == dsa_path.id, CurriculumWeek.week_number == 1)
            .first()
        )
        # Complete Week 1 so Week 2 is next, then mock Gemini returning week_number=4
        wk1.status = "COMPLETED"
        wk1.reviewed_at = wk1.created_at
        db.commit()

        class FakeWrongWeekResp:
            text = json.dumps(
                {
                    "week_number": 4,
                    "title": "Wrong Week 4",
                    "weekly_goal": "Should be rejected by backend validator.",
                    "topics": [{"slug": "dsa-strings", "title": "Strings", "objective": "Obj 123"}],
                    "weekly_assignment": {
                        "title": "Bad Assignment",
                        "description": "Invalid future assignment",
                        "instructions": "Do not save",
                        "difficulty": "Medium",
                    },
                    "leetcode_recommendations": [],
                }
            )

        class FakeModels:
            @staticmethod
            def generate_content(**_kwargs):
                return FakeWrongWeekResp()

        class FakeClient:
            def __init__(self, api_key=None):
                self.models = FakeModels()

        with patch("app.services.week_service.settings.GEMINI_API_KEY", "fake-key"), patch(
            "google.genai.Client", FakeClient
        ):
            with pytest.raises(ValueError, match="wrong week_number"):
                generate_current_week(db, usr, str(dsa_path.id), max_weeks=1, include_future_weeks=False, use_gemini=True)

        # Ensure Week 2 was NOT published after failed validation
        wk2 = (
            db.query(CurriculumWeek)
            .filter(CurriculumWeek.user_id == user_id, CurriculumWeek.course_id == dsa_path.id, CurriculumWeek.week_number == 2)
            .first()
        )
        assert wk2.status == "LOCKED"
    finally:
        db.close()


def test_existing_progress_survives_cleanup(client: TestClient):
    auth = _register(client, "oneweek_preserve@preppilot.dev")
    headers = {"Authorization": f"Bearer {auth['access_token']}"}
    user_id = auth["user"]["id"]

    # Complete a Week 1 topic & confirm progress survives archive_unstarted_future_weeks + migration
    done = client.patch(
        "/api/learning/topics/dsa-arrays/progress",
        headers=headers,
        json={"status": "completed", "completion_percent": 100, "notes": "Keep my notes"},
    )
    assert done.status_code == 200

    db = SessionLocal()
    try:
        archive_unstarted_future_weeks(db)
        migrate_existing_users_to_one_week(db)
        tp = (
            db.query(TopicProgress)
            .join(Topic, TopicProgress.topic_id == Topic.id)
            .filter(TopicProgress.user_id == user_id, Topic.slug == "dsa-arrays")
            .first()
        )
        assert tp is not None
        assert tp.status == "completed"
        assert tp.notes == "Keep my notes"
    finally:
        db.close()

