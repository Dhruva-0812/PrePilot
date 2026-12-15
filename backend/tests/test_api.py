import os
import tempfile
import pytest
from fastapi.testclient import TestClient

# Use isolated temp SQLite DB for tests
_tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp.close()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp.name}"
os.environ["ENVIRONMENT"] = "development"

from app.main import app  # noqa: E402
from app.core.database import Base, engine, SessionLocal  # noqa: E402
from app.services.seed_curriculum import seed_curriculum  # noqa: E402


@pytest.fixture(scope="module")
def client():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    seed_curriculum(db)
    db.close()
    with TestClient(app) as c:
        yield c


def test_health_and_auth_flow(client: TestClient):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

    # Register
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Aarav Sharma",
            "email": "aarav@preppilot.dev",
            "password": "StrongPassword123!",
            "education_level": "B.E. CSE Honours",
            "learning_goals": ["GATE CS 2027", "AI/ML"],
            "preferred_languages": ["Python", "C"],
        },
    )
    assert reg.status_code == 200, reg.text
    data = reg.json()
    token = data["access_token"]
    verify_tok = data["dev_verification_token"]

    # Verify email
    v = client.post("/api/auth/verify-email", json={"token": verify_tok})
    assert v.status_code == 200
    assert v.json()["email_verified"] is True

    headers = {"Authorization": f"Bearer {token}"}

    # Onboarding
    onb = client.post(
        "/api/profile/onboarding",
        headers=headers,
        json={
            "programming_experience": "Intermediate",
            "preferred_languages": ["Python", "C"],
            "dsa_level": "Intermediate",
            "gate_status": "Preparing for GATE 2027 CS",
            "placement_goals": "Product Engineering & AI/ML",
            "learning_preferences": ["Visual Explanations", "Code-First Labs"],
            "daily_study_hours": 4,
        },
    )
    assert onb.status_code == 200
    assert onb.json()["preferences"]["onboarding_completed"] is True

    # Learning paths (5 paths, 55 topics)
    paths = client.get("/api/learning/paths", headers=headers)
    assert paths.status_code == 200
    paths_json = paths.json()
    assert len(paths_json) == 5
    total_topics = sum(len(p["topics"]) for p in paths_json)
    assert total_topics == 55

    # Topic Studio + 3 Gemini Video Prompts
    topic = client.get("/api/learning/topics/dsa-arrays", headers=headers)
    assert topic.status_code == 200
    t_json = topic.json()
    assert len(t_json["python_code"]) > 20
    assert len(t_json["c_code"]) > 20
    assert len(t_json["gate_pyqs"]) >= 1

    prompts = client.get(f"/api/video-prompts/topic/{t_json['id']}", headers=headers)
    assert prompts.status_code == 200
    assert {p["prompt_type"] for p in prompts.json()} == {"python", "c", "aiml"}

    # Projects: 2 Major + 36 Mini = 38
    projs = client.get("/api/projects", headers=headers)
    assert projs.status_code == 200
    projs_json = projs.json()
    assert len(projs_json) == 38
    assert sum(1 for p in projs_json if p["category"] == "major") == 2
    assert sum(1 for p in projs_json if p["category"] == "python_mini") == 12
    assert sum(1 for p in projs_json if p["category"] == "c_mini") == 12
    assert sum(1 for p in projs_json if p["category"] == "aiml_mini") == 12

    # Daily tasks & manual review
    tasks_resp = client.get("/api/tasks/today", headers=headers)
    assert tasks_resp.status_code == 200
    tasks = tasks_resp.json()["tasks"]
    assert len(tasks) >= 5

    rev = client.post(
        "/api/tasks/manual-review",
        headers=headers,
        json={"task_id": tasks[0]["id"], "status": "completed", "notes": "Reviewed and solved!", "log_minutes": 45},
    )
    assert rev.status_code == 200
    assert rev.json()["status"] == "completed"
    assert rev.json()["reviewed_manually"] is True

    # Real analytics reflect the completed task
    an = client.get("/api/analytics/overview?days=30", headers=headers)
    assert an.status_code == 200
    assert an.json()["summary"]["total_study_hours"] > 0

    # Video prompt regenerate & save toggle
    first_prompt = prompts.json()[0]
    regen = client.post(
        "/api/video-prompts/regenerate",
        headers=headers,
        json={"topic_id": t_json["id"], "prompt_type": first_prompt["prompt_type"], "custom_focus": "Edge cases"},
    )
    assert regen.status_code == 200
    assert regen.json()["regenerated_count"] >= 1
    patch_pr = client.patch(
        f"/api/video-prompts/{first_prompt['id']}",
        headers=headers,
        json={"saved": True, "video_generated": True},
    )
    assert patch_pr.status_code == 200
    assert patch_pr.json()["saved"] is True
    assert patch_pr.json()["video_generated"] is True

    # Assignments CRUD
    asgn_list = client.get("/api/assignments", headers=headers)
    assert asgn_list.status_code == 200
    assert len(asgn_list.json()) >= 4
    upd_a = client.patch(
        f"/api/assignments/{asgn_list.json()[0]['id']}",
        headers=headers,
        json={"status": "submitted", "submission_code": "print('ok')", "submission_link": "https://github.com/example"},
    )
    assert upd_a.status_code == 200
    assert upd_a.json()["status"] == "submitted"

    # Calendar reschedule + data export
    cal = client.get("/api/calendar", headers=headers)
    assert cal.status_code == 200
    cal_id = cal.json()[0]["id"]
    moved = client.patch(f"/api/calendar/{cal_id}", headers=headers, json={"date": "2027-01-15"})
    assert moved.status_code == 200
    assert moved.json()["date"] == "2027-01-15"

    exp = client.get("/api/profile/export", headers=headers)
    assert exp.status_code == 200
    assert "projects" in exp.json() and len(exp.json()["projects"]) == 38

    # Forgot & Reset password
    fp = client.post("/api/auth/forgot-password", json={"email": "aarav@preppilot.dev"})
    assert fp.status_code == 200
    rtok = fp.json()["dev_reset_token"]
    rp = client.post("/api/auth/reset-password", json={"token": rtok, "new_password": "NewStrongPassword99!"})
    assert rp.status_code == 200

    # Login with new password
    lg = client.post("/api/auth/login", json={"email": "aarav@preppilot.dev", "password": "NewStrongPassword99!"})
    assert lg.status_code == 200
