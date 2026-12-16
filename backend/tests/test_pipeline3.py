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
from app.services.dsa_bank_seed import seed_dsa_problem_bank  # noqa: E402
from app.services.master_curriculum import seed_master_curriculum  # noqa: E402
from app.services.seed_curriculum import seed_curriculum  # noqa: E402


@pytest.fixture(scope="module")
def client():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    seed_curriculum(db)
    seed_master_curriculum(db)
    seed_dsa_problem_bank(db)
    db.close()
    with TestClient(app) as c:
        yield c


def _auth_headers(client: TestClient, email: str) -> dict:
    r = client.post(
        "/api/auth/register",
        json={
            "full_name": "Weekly DSA Tester",
            "email": email,
            "password": "StrongPassword123!",
            "education_level": "B.E. CSE",
            "learning_goals": ["DSA", "Placements"],
            "preferred_languages": ["Python", "C"],
        },
    )
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_pipeline3_weekly_dsa_generation_and_tracking(client: TestClient):
    headers = _auth_headers(client, "p3_dsa@preppilot.dev")

    # 1. Curated verified problem bank has official LeetCode/HackerRank URLs
    bank = client.get("/api/dsa/problem-bank", headers=headers)
    assert bank.status_code == 200
    bank_items = bank.json()
    assert len(bank_items) >= 30
    assert any("leetcode.com/problems/" in p["url"] for p in bank_items)
    assert any("hackerrank.com/challenges/" in p["url"] for p in bank_items)

    # 2. Initial weekly DSA assignment uses 30% Easy / 50% Medium / 20% Hard
    with patch("app.services.weekly_dsa_service.settings.GEMINI_API_KEY", ""):
        curr = client.get("/api/dsa/weekly/current?week_start=2026-12-14", headers=headers)
        assert curr.status_code == 200, curr.text
        wdata = curr.json()

    assert wdata["difficulty_distribution"] == {"easy": 30, "medium": 50, "hard": 20}
    attempts = wdata["attempts"]
    assert len(attempts) == 10
    assert any(a["platform"] == "PrepPilot Original" for a in attempts)
    assert any(a["platform"] in ("LeetCode", "HackerRank") for a in attempts)

    # 3. Track attempts, accepted status, time taken, hints used, and review status
    for a in attempts:
        upd = client.patch(
            f"/api/dsa/attempts/{a['id']}",
            headers=headers,
            json={
                "attempts": 1,
                "accepted": True,
                "time_taken_minutes": 18,
                "hints_used": 0,
                "review_status": "mastered",
            },
        )
        assert upd.status_code == 200
        assert upd.json()["accepted"] is True
        assert upd.json()["review_status"] == "mastered"

    # 4. Next week adapts difficulty distribution upward (20% Easy / 50% Medium / 30% Hard) on high acceptance
    with patch("app.services.weekly_dsa_service.settings.GEMINI_API_KEY", ""):
        next_w = client.post("/api/dsa/weekly/generate?week_start=2026-12-21", headers=headers)
        assert next_w.status_code == 200
        assert next_w.json()["difficulty_distribution"] == {"easy": 20, "medium": 50, "hard": 30}

    hist = client.get("/api/dsa/weekly/history", headers=headers)
    assert hist.status_code == 200
    assert len(hist.json()) == 2


def test_pipeline3_weekly_reports_and_sunday_scheduler(client: TestClient):
    headers = _auth_headers(client, "p3_rep@preppilot.dev")

    with patch("app.services.weekly_dsa_service.settings.GEMINI_API_KEY", ""):
        # Trigger both Sunday jobs (6 PM DSA + 7 PM Report) idempotently
        run1 = client.post("/api/dsa/jobs/run-weekly", headers=headers)
        assert run1.status_code == 200
        assert run1.json()["weekly_dsa"]["processed"] == 1
        assert run1.json()["weekly_report"]["processed"] == 1

        # Second call skips already succeeded week
        run2 = client.post("/api/dsa/jobs/run-weekly", headers=headers)
        assert run2.status_code == 200
        assert run2.json()["weekly_dsa"]["skipped"] == 1
        assert run2.json()["weekly_report"]["skipped"] == 1

    reports = client.get("/api/dsa/reports/weekly", headers=headers)
    assert reports.status_code == 200
    rep_list = reports.json()
    assert len(rep_list) >= 1
    assert "Weekly Progress Report" in rep_list[0]["summary_markdown"]
    assert len(rep_list[0]["recommendations"]) >= 1
