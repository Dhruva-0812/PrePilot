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
from app.services.master_curriculum import seed_master_curriculum  # noqa: E402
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


def _auth_headers(client: TestClient, email: str) -> dict:
    r = client.post(
        "/api/auth/register",
        json={
            "full_name": "Code Lab Tester",
            "email": email,
            "password": "StrongPassword123!",
            "education_level": "B.E. CSE",
            "learning_goals": ["DSA"],
            "preferred_languages": ["Python", "C"],
        },
    )
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_pipeline2_python_and_c_sandbox_execution_and_ai_review(client: TestClient):
    headers = _auth_headers(client, "p2_runner@preppilot.dev")

    probs = client.get("/api/code/problems", headers=headers)
    assert probs.status_code == 200
    prob_list = probs.json()
    assert len(prob_list) >= 4
    two_sum = next(p for p in prob_list if p["slug"] == "two-sum-sorted-input")

    # 1. Passing Python submission
    with patch("app.services.code_review_service.settings.GEMINI_API_KEY", ""):
        py_res = client.post(
            "/api/code/submit",
            headers=headers,
            json={
                "language": "python",
                "problem_slug": two_sum["slug"],
                "source_code": two_sum["starter_python"],
            },
        )
        assert py_res.status_code == 200, py_res.text
        py_data = py_res.json()
        assert py_data["status"] == "passed"
        assert py_data["passed_cases"] == len(two_sum["test_cases"])
        assert py_data["total_cases"] == len(two_sum["test_cases"])
        assert py_data["ai_review"] is not None
        assert "Accepted" in py_data["ai_review"]["correctness_verdict"]

    # 2. Passing C submission (compiled & executed via gcc in isolated temp dir)
    with patch("app.services.code_review_service.settings.GEMINI_API_KEY", ""):
        c_res = client.post(
            "/api/code/submit",
            headers=headers,
            json={
                "language": "c",
                "problem_slug": two_sum["slug"],
                "source_code": two_sum["starter_c"],
            },
        )
        assert c_res.status_code == 200, c_res.text
        c_data = c_res.json()
        assert c_data["status"] == "passed"
        assert c_data["passed_cases"] == len(two_sum["test_cases"])
        assert c_data["ai_review"] is not None

    # 3. Failing submission: mocked Gemini claims "Accepted", MUST be overridden by authoritative execution
    class FakeLyingResp:
        text = json.dumps(
            {
                "overall_evaluation": "Mocked evaluation",
                "score": 99,
                "correctness_verdict": "Accepted (all tests passed)",
                "time_complexity": "O(n)",
                "space_complexity": "O(n)",
                "bugs": ["Always prints 999"],
                "error_explanation": "Wrong output on all cases.",
                "edge_cases": ["Empty input"],
                "language_practices": ["Use type hints"],
                "optimization_suggestions": ["Fix logic"],
                "improvement_suggestions": ["Test locally"],
                "optimized_solution": two_sum["starter_python"],
                "recommended_followup": {
                    "title": "3Sum",
                    "difficulty": "Medium",
                    "topic": "Arrays",
                    "reason": "Next step",
                },
            }
        )

    class FakeModels:
        @staticmethod
        def generate_content(**_kwargs):
            return FakeLyingResp()

    class FakeClient:
        def __init__(self, api_key=None):
            self.models = FakeModels()

    with patch("app.services.code_review_service.settings.GEMINI_API_KEY", "fake-key"), patch(
        "google.genai.Client", FakeClient
    ):
        fail_res = client.post(
            "/api/code/submit",
            headers=headers,
            json={
                "language": "python",
                "problem_slug": two_sum["slug"],
                "source_code": "print(999)\n",
            },
        )
        assert fail_res.status_code == 200, fail_res.text
        fail_data = fail_res.json()
        assert fail_data["status"] == "failed"
        assert fail_data["passed_cases"] == 0
        assert "Wrong Answer" in fail_data["ai_review"]["correctness_verdict"]
        assert fail_data["ai_review"]["score"] <= 65


def test_pipeline2_sandbox_security_limits_and_history(client: TestClient):
    headers = _auth_headers(client, "p2_sec@preppilot.dev")

    # 1. Unsupported language rejected
    bad_lang = client.post(
        "/api/code/submit",
        headers=headers,
        json={"language": "javascript", "source_code": "console.log(1)"},
    )
    assert bad_lang.status_code == 400

    # 2. Dangerous module import blocked before execution
    with patch("app.services.code_review_service.settings.GEMINI_API_KEY", ""):
        sec_res = client.post(
            "/api/code/submit",
            headers=headers,
            json={
                "language": "python",
                "problem_title": "Security Test",
                "source_code": "import subprocess\nprint(1)\n",
                "test_cases": [{"name": "T1", "input_data": "", "expected_output": "1"}],
            },
        )
        assert sec_res.status_code == 200
        assert sec_res.json()["status"] == "blocked"
        assert "blocked" in sec_res.json()["stderr"].lower()

        # 3. Infinite loop times out cleanly
        to_res = client.post(
            "/api/code/submit",
            headers=headers,
            json={
                "language": "python",
                "problem_title": "Timeout Test",
                "source_code": "while True:\n    pass\n",
                "test_cases": [{"name": "Loop", "input_data": "", "expected_output": "1"}],
            },
        )
        assert to_res.status_code == 200
        assert to_res.json()["status"] == "timeout"

    # 4. Submission history & reviews endpoints
    hist = client.get("/api/code/submissions", headers=headers)
    assert hist.status_code == 200
    assert len(hist.json()) == 2

    revs = client.get("/api/code/reviews", headers=headers)
    assert revs.status_code == 200
    assert len(revs.json()) == 2
