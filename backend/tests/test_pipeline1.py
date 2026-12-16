import json
import os
import tempfile
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

_tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp.close()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp.name}"
os.environ["ENVIRONMENT"] = "development"

from app.core.database import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models.learning import DailyTask  # noqa: E402
from app.models.pipeline import MasterCurriculumItem, ScheduledJobLog  # noqa: E402
from app.models.user import User  # noqa: E402
from app.services.daily_learning_service import generate_daily_learning_plan_for_user  # noqa: E402
from app.services.master_curriculum import seed_master_curriculum  # noqa: E402
from app.services.scheduler_service import get_scheduler, run_daily_learning_job, start_scheduler, stop_scheduler  # noqa: E402
from app.services.seed_curriculum import seed_curriculum  # noqa: E402


@pytest.fixture(scope="module")
def client():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    seed_curriculum(db)
    seed_master_curriculum(db)
    db.close()
    with TestClient(app) as c:
        yield c


def _register_user(client: TestClient, email: str = "p1@preppilot.dev") -> dict:
    r = client.post(
        "/api/auth/register",
        json={
            "full_name": "Pipeline One Tester",
            "email": email,
            "password": "StrongPassword123!",
            "education_level": "B.E. CSE Honours",
            "learning_goals": ["GATE CS 2027", "AI/ML"],
            "preferred_languages": ["Python", "C"],
        },
    )
    assert r.status_code == 200, r.text
    return r.json()


def test_pipeline1_master_curriculum_and_daily_plan(client: TestClient):
    auth = _register_user(client)
    headers = {"Authorization": f"Bearer {auth['access_token']}"}

    # 1. Master curriculum covers all 9 required tracks
    curr = client.get("/api/plans/curriculum", headers=headers)
    assert curr.status_code == 200
    items = curr.json()
    tracks = {it["track_slug"] for it in items}
    assert tracks == {
        "gate_cs_2027",
        "python",
        "c",
        "dsa",
        "aiml",
        "major_preppilot",
        "major_gridsense",
        "mini_projects",
        "be_honours",
    }
    mini_count = sum(1 for it in items if it["track_slug"] == "mini_projects")
    assert mini_count == 36

    # Dependency enforcement: py-functions depends on py-data-structures -> locked initially
    py_fn = next(it for it in items if it["topic_slug"] == "py-functions")
    assert py_fn["unlocked"] is False
    assert "py-data-structures" in py_fn["unmet_dependencies"]

    # 2. Generate today's daily plan & verify all 15 required sections
    with patch("app.services.daily_learning_service.settings.GEMINI_API_KEY", ""):
        today_res = client.get("/api/plans/today?date=2026-12-15", headers=headers)
        assert today_res.status_code == 200, today_res.text
        data = today_res.json()

    plan = data["plan"]
    lesson = data["lesson"]
    tasks = data["tasks"]

    assert plan["plan_date"] == "2026-12-15"
    assert len(tasks) >= 5
    assert lesson is not None
    assert lesson["subject"]
    assert lesson["topic"]
    assert len(lesson["learning_objectives"]) >= 2
    assert len(lesson["detailed_explanation"]) >= 40
    assert len(lesson["examples"]) >= 1
    assert len(lesson["important_formulas"]) >= 1
    assert len(lesson["python_implementation"]) >= 15
    assert len(lesson["c_implementation"]) >= 15
    assert len(lesson["python_c_comparison"]) >= 2
    assert len(lesson["practice_questions"]) >= 1
    assert isinstance(lesson["gate_questions"], list)
    assert len(lesson["interview_questions"]) >= 1
    assert lesson["major_project_task"]["task_title"]
    assert set(lesson["video_prompts"].keys()) == {"python", "c", "aiml"}
    assert len(lesson["daily_assessment"]) >= 1

    # 3. Idempotency: requesting same date again does not create duplicate tasks or plans
    with patch("app.services.daily_learning_service.settings.GEMINI_API_KEY", ""):
        again = client.get("/api/plans/today?date=2026-12-15", headers=headers)
        assert again.status_code == 200
        assert again.json()["plan"]["id"] == plan["id"]
        assert len(again.json()["tasks"]) == len(tasks)

    # 4. Submit daily assessment & verify score + plan history
    ans = [q["correct_index"] for q in lesson["daily_assessment"]]
    sub = client.post(f"/api/plans/{plan['id']}/assessment", headers=headers, json={"answers": ans})
    assert sub.status_code == 200
    assert sub.json()["score"] == 100
    assert sub.json()["plan_status"] == "completed"

    hist = client.get("/api/plans/history", headers=headers)
    assert hist.status_code == 200
    assert any(h["id"] == plan["id"] for h in hist.json())


def test_pipeline1_gemini_validation_and_scheduler_idempotency(client: TestClient):
    auth = _register_user(client, email="p1_sched@preppilot.dev")
    headers = {"Authorization": f"Bearer {auth['access_token']}"}
    user_id = auth["user"]["id"]

    # Verify scheduler registers the 3 Asia/Kolkata cron jobs
    sched_res = client.get("/api/plans/jobs/schedule", headers=headers)
    assert sched_res.status_code == 200
    sched_json = sched_res.json()
    assert sched_json["timezone"] == "Asia/Kolkata"
    job_ids = {j["id"] for j in sched_json["jobs"]}
    assert {"daily_learning_generator", "weekly_dsa_generator", "weekly_progress_report"}.issubset(job_ids)

    # Trigger daily job idempotently twice via API
    with patch("app.services.daily_learning_service.settings.GEMINI_API_KEY", ""):
        run1 = client.post("/api/plans/jobs/run-daily?date=2026-12-16", headers=headers)
        assert run1.status_code == 200
        assert run1.json()["processed"] == 1

        run2 = client.post("/api/plans/jobs/run-daily?date=2026-12-16", headers=headers)
        assert run2.status_code == 200
        assert run2.json()["skipped"] == 1
        assert run2.json()["processed"] == 0

    logs = client.get("/api/plans/jobs/logs", headers=headers)
    assert logs.status_code == 200
    assert any(l["job_name"] == "daily_learning_generator" and l["status"] == "success" for l in logs.json())

    # Verify Gemini output validation enforces curriculum topic even if mocked Gemini drifts
    db = SessionLocal()
    try:
        usr = db.query(User).filter(User.id == user_id).first()

        class FakeResp:
            text = json.dumps(
                {
                    "subject": "RANDOM_INVENTED_SUBJECT",
                    "topic": "Random Hallucinated Topic",
                    "learning_objectives": ["Obj 1", "Obj 2"],
                    "detailed_explanation": "Detailed curriculum-grounded explanation exceeding forty characters cleanly.",
                    "examples": [{"title": "Ex1", "steps": ["Step 1"], "output": "Out 1"}],
                    "important_formulas": [{"title": "F1", "expression": "O(n)", "note": "Linear"}],
                    "python_implementation": "def f(x):\n    return x\nprint(f(1))",
                    "c_implementation": "#include <stdio.h>\nint main(void){return 0;}",
                    "python_c_comparison": [
                        {"aspect": "Typing", "python": "Dynamic", "c": "Static"},
                        {"aspect": "Memory", "python": "GC", "c": "Manual"},
                    ],
                    "practice_questions": [{"question": "Practice Q1?", "hint": "Hint", "solution": "Sol 1"}],
                    "gate_questions": [],
                    "interview_questions": [{"question": "Interview Q1?", "answer": "Answer 1"}],
                    "major_project_task": {
                        "project_name": "PrepPilot",
                        "project_slug": "major-preppilot",
                        "module": "Pipeline 1",
                        "task_title": "Verify schema",
                        "description": "Validate Pydantic contract",
                        "deliverables": ["Schema test"],
                    },
                    "video_prompts": {
                        "python": "Python video prompt script with sufficient length.",
                        "c": "C systems video prompt script with sufficient length.",
                        "aiml": "AI/ML pipeline video prompt script with sufficient length.",
                    },
                    "daily_assessment": [
                        {
                            "question": "What enforces output structure?",
                            "options": ["Pydantic", "Nothing"],
                            "correct_index": 0,
                            "explanation": "Pydantic validates schema.",
                        }
                    ],
                }
            )

        class FakeModels:
            @staticmethod
            def generate_content(**_kwargs):
                return FakeResp()

        class FakeClient:
            def __init__(self, api_key=None):
                self.models = FakeModels()

        with patch("app.services.daily_learning_service.settings.GEMINI_API_KEY", "fake-key"), patch(
            "google.genai.Client", FakeClient
        ):
            bundle = generate_daily_learning_plan_for_user(db, usr, target_date="2026-12-17", force_regenerate=True)
            assert bundle["plan"].generated_via == "gemini_api"
            # Must NOT keep hallucinated subject/topic
            assert bundle["lesson"].subject != "RANDOM_INVENTED_SUBJECT"
            assert bundle["lesson"].topic != "Random Hallucinated Topic"
    finally:
        db.close()
