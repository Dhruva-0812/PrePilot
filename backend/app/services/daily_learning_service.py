import json
import logging
import re
from datetime import datetime
from typing import Any, Dict, List, Optional, Set, Tuple
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.learning import DailyTask, LearningPath, Topic, TopicProgress, VideoPrompt
from app.models.pipeline import (
    CurriculumWeek,
    LearningPlan,
    LessonExplanation,
    MasterCurriculumItem,
    ProjectMilestone,
)
from app.services.week_service import get_unlocked_week_limit, get_user_active_week_number, migrate_existing_users_to_one_week
from app.models.user import User, UserPreferences
from app.models.workspace import Notification, Project
from app.schemas.pipeline1 import DailyLearningPackagePayload
from app.services.gemini_service import (
    _fallback_aiml_prompt,
    _fallback_c_prompt,
    _fallback_python_prompt,
    generate_video_prompt_text,
)
from app.services.master_curriculum import seed_master_curriculum, sync_user_project_milestones

logger = logging.getLogger(__name__)
settings = get_settings()
IST = ZoneInfo("Asia/Kolkata")

CORE_TRACK_ORDER = [
    ("GATE", "gate_cs_2027", "gate"),
    ("DSA", "dsa", "dsa"),
    ("Python", "python", "python"),
    ("C", "c", "c"),
    ("AI/ML", "aiml", "aiml"),
]


def today_ist_str() -> str:
    return datetime.now(IST).date().isoformat()


def _completed_slugs_for_user(db: Session, user_id: int) -> Tuple[Set[str], Set[int], Set[str]]:
    """Returns (completed_curriculum_slugs, completed_topic_ids, weak_topic_titles)."""
    completed_topic_ids: Set[int] = set()
    weak_titles: Set[str] = set()

    progress_rows = db.query(TopicProgress).filter(TopicProgress.user_id == user_id).all()
    topics_by_id = {t.id: t for t in db.query(Topic).all()}

    for pr in progress_rows:
        if pr.status == "completed":
            completed_topic_ids.add(pr.topic_id)
        elif pr.status == "needs_revision" or (pr.assessment_score is not None and pr.assessment_score < 60):
            t = topics_by_id.get(pr.topic_id)
            if t:
                weak_titles.add(t.title)

    completed_slugs: Set[str] = {
        topics_by_id[tid].slug for tid in completed_topic_ids if tid in topics_by_id
    }

    # Also include completed DailyTasks tied to curriculum items
    done_tasks = (
        db.query(DailyTask)
        .filter(DailyTask.user_id == user_id, DailyTask.status == "completed", DailyTask.curriculum_item_id.isnot(None))
        .all()
    )
    items_by_id = {m.id: m for m in db.query(MasterCurriculumItem).all()}
    for dt in done_tasks:
        item = items_by_id.get(dt.curriculum_item_id)
        if item:
            completed_slugs.add(item.topic_slug)

    # Also include completed projects
    done_projects = (
        db.query(Project)
        .filter(Project.user_id == user_id, Project.status == "completed")
        .all()
    )
    for p in done_projects:
        completed_slugs.add(p.slug)
        completed_slugs.add(f"mini-{p.slug}")

    # Weak areas from incomplete / needs_revision daily tasks
    weak_tasks = (
        db.query(DailyTask)
        .filter(DailyTask.user_id == user_id, DailyTask.status == "needs_revision")
        .order_by(DailyTask.updated_at.desc())
        .limit(5)
        .all()
    )
    for wt in weak_tasks:
        weak_titles.add(wt.topic_name)

    return completed_slugs, completed_topic_ids, weak_titles


def get_curriculum_with_status(db: Session, user: User) -> List[Dict[str, Any]]:
    seed_master_curriculum(db)
    migrate_existing_users_to_one_week(db)
    completed_slugs, completed_topic_ids, weak_titles = _completed_slugs_for_user(db, user.id)
    active_week_no = get_user_active_week_number(db, user.id)

    prog_by_topic = {
        p.topic_id: p
        for p in db.query(TopicProgress).filter(TopicProgress.user_id == user.id).all()
    }
    paths_by_cat = {p.category: p.id for p in db.query(LearningPath).all()}
    track_to_cat = {"gate_cs_2027": "gate", "python": "python", "c": "c", "dsa": "dsa", "aiml": "aiml"}

    items = (
        db.query(MasterCurriculumItem)
        .filter(MasterCurriculumItem.is_active == True)
        .order_by(MasterCurriculumItem.track_slug.asc(), MasterCurriculumItem.order_index.asc())
        .all()
    )

    result: List[Dict[str, Any]] = []
    for item in items:
        item_wk = item.week_number or 1
        cat_key = track_to_cat.get(item.track_slug)
        if cat_key and cat_key in paths_by_cat:
            wk_limit = get_unlocked_week_limit(db, user.id, paths_by_cat[cat_key])
        else:
            wk_limit = active_week_no

        week_locked = item_wk > wk_limit
        deps = item.dependency_slugs or []
        unmet = [d for d in deps if d not in completed_slugs]
        if week_locked:
            unmet = [f"Week {item_wk} locked (active: Week {wk_limit})"] + unmet
            status = "LOCKED"
        elif item.topic_slug in completed_slugs or (item.linked_topic_id and item.linked_topic_id in completed_topic_ids):
            status = "completed"
        elif item.linked_topic_id and item.linked_topic_id in prog_by_topic:
            status = prog_by_topic[item.linked_topic_id].status
        elif item.title in weak_titles:
            status = "needs_revision"
        else:
            status = "not_started"

        result.append(
            {
                "id": item.id,
                "track_slug": item.track_slug,
                "track_title": item.track_title,
                "category": item.category,
                "topic_slug": item.topic_slug,
                "title": item.title,
                "description": item.description if not week_locked else f"Locked until Week {item_wk} is unlocked.",
                "week_number": item_wk,
                "order_index": item.order_index,
                "difficulty": item.difficulty,
                "estimated_minutes": item.estimated_minutes,
                "dependency_slugs": deps,
                "linked_topic_id": item.linked_topic_id,
                "linked_project_slug": item.linked_project_slug,
                "status": status,
                "unlocked": (not week_locked) and len(unmet) == 0,
                "unmet_dependencies": unmet,
            }
        )
    return result


def _pick_next_curriculum_item(
    items: List[MasterCurriculumItem],
    completed_slugs: Set[str],
    recent_plan_item_ids: List[int],
) -> Optional[MasterCurriculumItem]:
    """Selects the next dependency-satisfied uncompleted curriculum item."""
    pending = [it for it in items if it.topic_slug not in completed_slugs]
    if not pending:
        return items[0] if items else None

    unlocked = [
        it for it in pending if all(dep in completed_slugs for dep in (it.dependency_slugs or []))
    ]
    candidates = unlocked or pending

    # Prefer not repeating yesterday's primary item if multiple candidates exist
    for c in candidates:
        if c.id not in recent_plan_item_ids[:2]:
            return c
    return candidates[0]


def _build_major_project_task(db: Session, user_id: int) -> Dict[str, Any]:
    sync_user_project_milestones(db, user_id)
    milestone = (
        db.query(ProjectMilestone)
        .filter(ProjectMilestone.user_id == user_id, ProjectMilestone.status != "completed")
        .order_by(ProjectMilestone.order_index.asc(), ProjectMilestone.id.asc())
        .first()
    )
    if milestone:
        proj = db.query(Project).filter(Project.user_id == user_id, Project.slug == milestone.project_slug).first()
        return {
            "project_name": proj.title if proj else milestone.project_slug,
            "project_slug": milestone.project_slug,
            "module": milestone.module_name,
            "task_title": f"Implement {milestone.title}",
            "description": (
                f"Advance {proj.title if proj else milestone.project_slug} ({milestone.due_label}): "
                f"complete module '{milestone.module_name}' with unit tests and clean git commit."
            ),
            "deliverables": [
                f"Working implementation for {milestone.module_name}",
                "Edge-case tests passing locally",
                "Update project milestone progress in PrepPilot",
            ],
        }
    return {
        "project_name": "PrepPilot — AI-Powered Personal Learning Platform",
        "project_slug": "major-preppilot",
        "module": "Daily AI Learning Engine",
        "task_title": "Verify Daily Learning Package & Milestone Sync",
        "description": "Review daily learning pipeline outputs, verify API integration, and document architecture notes.",
        "deliverables": ["Verified API response", "Updated documentation"],
    }


def _build_fallback_package(
    db: Session,
    user: User,
    item: MasterCurriculumItem,
    topic: Optional[Topic],
    major_task: Dict[str, Any],
    weak_areas: List[str],
) -> DailyLearningPackagePayload:
    if topic:
        py_prompt = _fallback_python_prompt(topic)
        c_prompt = _fallback_c_prompt(topic)
        aiml_prompt = _fallback_aiml_prompt(topic)
        return DailyLearningPackagePayload(
            subject=item.category,
            topic=item.title,
            learning_objectives=topic.learning_objectives or [
                f"Understand core theory and invariants of {item.title}.",
                f"Implement {item.title} in Python and C with complexity analysis.",
            ],
            detailed_explanation=(
                f"{topic.introduction}\n\n{topic.explanation}"
                + (
                    f"\n\n### Revision Focus\nRecent weak areas noted: {', '.join(weak_areas)}."
                    if weak_areas
                    else ""
                )
            ),
            examples=topic.examples or [
                {
                    "title": f"Worked Example: {item.title}",
                    "steps": ["Define input and state invariant", "Trace iteration step-by-step", "Verify output"],
                    "output": "Deterministic verified result",
                }
            ],
            important_formulas=topic.formulas or [
                {"title": "Asymptotic Bound", "expression": f"Time: {topic.time_complexity} | Space: {topic.space_complexity}", "note": "Worst-case bound"}
            ],
            python_implementation=topic.python_code or f"def solve():\n    return '{item.title}'\n\nprint(solve())",
            c_implementation=topic.c_code or '#include <stdio.h>\nint main(void){ printf("Ready\\n"); return 0; }',
            python_c_comparison=topic.py_vs_c_comparison or [
                {"aspect": "Memory Management", "python": "Automatic GC", "c": "Manual stack/heap"},
                {"aspect": "Execution", "python": "Bytecode VM", "c": "Native machine code"},
            ],
            practice_questions=topic.practice_questions or [
                {"question": f"Solve a boundary test case for {item.title}.", "hint": "Check empty and single-item inputs.", "solution": "Guard base cases before loop execution."}
            ],
            gate_questions=topic.gate_pyqs or [
                {
                    "year": "GATE CS Practice",
                    "question": f"Which metric dominates worst-case scalability for {item.title}?",
                    "options": ["Asymptotic time and auxiliary space", "Source file length", "Comment style", "Editor theme"],
                    "answer": "Asymptotic time and auxiliary space",
                    "explanation": "GATE CS evaluates asymptotic upper bounds and memory overhead.",
                }
            ],
            interview_questions=topic.interview_questions or [
                {"question": f"How do you optimize {item.title} under tight memory constraints?", "answer": "Eliminate redundant allocations and use in-place state updates."}
            ],
            major_project_task=major_task,
            video_prompts={"python": py_prompt, "c": c_prompt, "aiml": aiml_prompt},
            daily_assessment=topic.assessment or [
                {
                    "question": f"What is the first invariant to verify in {item.title}?",
                    "options": ["Boundary conditions and complexity bounds", "Skipping edge cases", "Ignoring memory limits", "Hardcoding inputs"],
                    "correct_index": 0,
                    "explanation": "Boundary conditions and invariants prevent subtle failures.",
                }
            ],
        )

    # Non-Topic track item (Major Project, Mini-Project, B.E. Honours)
    slug_fn = re.sub(r"[^a-zA-Z0-9_]", "_", item.topic_slug)
    return DailyLearningPackagePayload(
        subject=item.category,
        topic=item.title,
        learning_objectives=[
            f"Break down the architecture and requirements of {item.title}.",
            f"Implement modular Python and C components for {item.title} with clean error handling.",
            "Connect today's implementation directly to portfolio & GATE/interview concepts.",
        ],
        detailed_explanation=(
            f"### {item.title}\n\n{item.description}\n\n"
            f"This curriculum module belongs to **{item.track_title}** ({item.category}). "
            f"Approach the session in three phases: (1) formal design & invariant definition, "
            f"(2) clean implementation with explicit boundary checks, and (3) verification with automated tests.\n\n"
            + (f"Prioritize revisiting weak areas: {', '.join(weak_areas)}." if weak_areas else "")
        ),
        examples=[
            {
                "title": f"Architecture Walkthrough: {item.title}",
                "steps": [
                    "Step 1: Define input/output contracts and edge cases.",
                    "Step 2: Build minimal working vertical slice.",
                    "Step 3: Add deterministic validation and unit tests.",
                ],
                "output": f"Verified deliverable for {item.title}.",
            }
        ],
        important_formulas=[
            {"title": "Reliability Target", "expression": "Throughput = Completed Units / Time; Error Rate -> 0", "note": "Measure latency and correctness"},
            {"title": "Complexity Budget", "expression": "T(n) <= O(n log n), S(n) <= O(n)", "note": "Keep memory bounded"},
        ],
        python_implementation=(
            f'def execute_{slug_fn}(inputs: list[int]) -> dict:\n'
            f'    """Structured Python prototype for {item.title}."""\n'
            f'    if not inputs:\n'
            f'        return {{"status": "empty", "count": 0, "sum": 0}}\n'
            f'    return {{"status": "ok", "count": len(inputs), "sum": sum(inputs)}}\n\n'
            f'if __name__ == "__main__":\n'
            f'    print(execute_{slug_fn}([10, 20, 30]))'
        ),
        c_implementation=(
            f'#include <stdio.h>\n\n'
            f'int process_{slug_fn}(const int *arr, int n) {{\n'
            f'    int sum = 0;\n'
            f'    for (int i = 0; i < n; i++) sum += arr[i];\n'
            f'    return sum;\n'
            f'}}\n\n'
            f'int main(void) {{\n'
            f'    int sample[] = {{10, 20, 30}};\n'
            f'    printf("Sum = %d\\n", process_{slug_fn}(sample, 3));\n'
            f'    return 0;\n'
            f'}}'
        ),
        python_c_comparison=[
            {"aspect": "Development Velocity", "python": "Rapid prototyping & rich ecosystem", "c": "Explicit control & minimal footprint"},
            {"aspect": "Memory Safety", "python": "Managed heap & bounds checking", "c": "Manual pointers & explicit length args"},
        ],
        practice_questions=[
            {
                "question": f"Design 3 edge-case tests for {item.title}.",
                "hint": "Test empty inputs, maximum bounds, and invalid state transitions.",
                "solution": "Assert graceful validation errors on invalid inputs and deterministic output on empty/max cases.",
            }
        ],
        gate_questions=[
            {
                "year": "GATE CS Systems Practice",
                "question": "Which synchronization or design principle prevents race conditions and inconsistent state updates?",
                "options": ["Atomic state transitions & invariants", "Unbounded global mutable state", "Skipping error checks", "Ignoring timeouts"],
                "answer": "Atomic state transitions & invariants",
                "explanation": "Deterministic state transitions with explicit invariants prevent corruption under concurrency.",
            }
        ],
        interview_questions=[
            {
                "question": f"How would you test and scale {item.title} in production?",
                "answer": "Isolate core logic behind clean interfaces, enforce schema validation, log failures idempotently, and measure p95 latency.",
            }
        ],
        major_project_task=major_task,
        video_prompts={
            "python": f"[GEMINI VIDEO PROMPT — PYTHON EDITION: {item.title}]\nVisualize the Python architecture, clean typing, and test-driven execution for {item.title}.",
            "c": f"[GEMINI VIDEO PROMPT — C SYSTEMS EDITION: {item.title}]\nVisualize stack/heap memory layout, pointer safety, and compiled execution for {item.title}.",
            "aiml": f"[GEMINI VIDEO PROMPT — AI/ML PIPELINE EDITION: {item.title}]\nVisualize data flow, validation gates, and evaluation metrics applied to {item.title}.",
        },
        daily_assessment=[
            {
                "question": f"What is the primary engineering goal of {item.title}?",
                "options": [
                    "Deliver modular, verified functionality grounded in invariants",
                    "Skip testing and deploy unvalidated outputs",
                    "Hardcode credentials inside source files",
                    "Ignore edge cases",
                ],
                "correct_index": 0,
                "explanation": "Modular design, strict validation, and verification ensure reliability.",
            },
            {
                "question": "Why does PrepPilot validate AI outputs with Pydantic before persistence?",
                "options": [
                    "To guarantee schema completeness and prevent malformed data from reaching the UI",
                    "To slow down requests",
                    "To disable database constraints",
                    "To expose API keys",
                ],
                "correct_index": 0,
                "explanation": "Pydantic enforces strict types and required fields before saving to SQLAlchemy.",
            },
        ],
    )


def _extract_json_block(raw: str) -> str:
    cleaned = raw.strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned)
    if fence:
        return fence.group(1).strip()
    return cleaned


def _call_gemini_daily_package(
    user: User,
    item: MasterCurriculumItem,
    topic: Optional[Topic],
    major_task: Dict[str, Any],
    weak_areas: List[str],
    pending_titles: List[str],
    fallback: DailyLearningPackagePayload,
) -> Tuple[DailyLearningPackagePayload, str]:
    """
    Calls Gemini API with strict curriculum grounding + Pydantic validation (up to 2 attempts).
    Falls back deterministically if API key is missing or Gemini fails.
    """
    if not settings.GEMINI_API_KEY:
        return fallback, "structured_engine"

    schema_hint = json.dumps(DailyLearningPackagePayload.model_json_schema(), indent=2)
    prompt = (
        "You are generating learning content for ONE week only.\n"
        f"Generate strictly today's learning package inside active week_number: {item.week_number or 1}.\n"
        f"Never generate week_number + 1 ({(item.week_number or 1) + 1}) or any later week.\n"
        "Do not create future-week lessons, tasks, assignments, explanations, code exercises or video prompts.\n"
        "Follow the supplied curriculum outline and prerequisites.\n"
        "If the student is behind, adapt pacing within this week.\n"
        "The backend decides whether a later week is unlocked.\n\n"
        f"CRITICAL RULE: You MUST NOT invent a random topic. Generate the daily learning package strictly for:\n"
        f"- Active Week: Week {item.week_number or 1}\n"
        f"- Track: {item.track_title} ({item.category})\n"
        f"- Topic: {item.title} (slug: {item.topic_slug})\n"
        f"- Difficulty: {item.difficulty}\n"
        f"- Dependencies satisfied: {item.dependency_slugs}\n"
        f"- Learner goals: {user.learning_goals}\n"
        f"- Weak areas to reinforce: {weak_areas}\n"
        f"- Upcoming pending topics in active week: {pending_titles[:5]}\n"
        f"- Mandatory Major-Project task context: {json.dumps(major_task)}\n\n"
        f"Return ONLY valid JSON matching this JSON schema:\n{schema_hint}\n"
        f"Ensure python_implementation and c_implementation are complete runnable code snippets, "
        f"video_prompts has keys 'python', 'c', and 'aiml', and daily_assessment has at least 2 MCQs."
    )

    try:
        from google import genai

        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=settings.GEMINI_MODEL,
                    contents=prompt,
                    config={"response_mime_type": "application/json"},
                )
                raw = (response.text or "").strip()
                data = json.loads(_extract_json_block(raw))
                # Enforce exact curriculum subject & topic so Gemini cannot drift
                data["subject"] = item.category
                data["topic"] = item.title
                validated = DailyLearningPackagePayload.model_validate(data)
                return validated, "gemini_api"
            except Exception as exc:
                logger.warning("Gemini Pipeline 1 attempt %d failed for %s: %s", attempt + 1, item.topic_slug, exc)
    except Exception as exc:
        logger.warning("Gemini client init failed in Pipeline 1: %s", exc)

    return fallback, "structured_engine"


def generate_daily_learning_plan_for_user(
    db: Session,
    user: User,
    target_date: Optional[str] = None,
    force_regenerate: bool = False,
    use_gemini: bool = True,
) -> Dict[str, Any]:
    """
    Pipeline 1: Daily Learning Generator.
    1. Ensures master curriculum is seeded.
    2. Reads user's curriculum & dependency completion.
    3. Retrieves previous learning plans & task completion status.
    4. Identifies pending topics & weak areas.
    5. Calls Gemini (or deterministic grounded fallback) & validates with Pydantic.
    6. Persists LearningPlan, LessonExplanation, VideoPrompts, DailyTasks, and Notification.
    """
    seed_master_curriculum(db)
    migrate_existing_users_to_one_week(db)
    sync_user_project_milestones(db, user.id)
    active_week_no = get_user_active_week_number(db, user.id)
    active_cw = (
        db.query(CurriculumWeek)
        .filter(
            CurriculumWeek.user_id == user.id,
            CurriculumWeek.week_number == active_week_no,
            CurriculumWeek.status.in_(("PUBLISHED", "IN_PROGRESS", "REVIEW_PENDING")),
        )
        .first()
    )

    date_str = target_date or today_ist_str()
    prefs = db.query(UserPreferences).filter(UserPreferences.user_id == user.id).first()
    daily_hours = prefs.daily_study_hours if prefs else 4
    daily_minutes_budget = max(90, min(daily_hours, 12) * 60)

    existing_plan = (
        db.query(LearningPlan)
        .filter(LearningPlan.user_id == user.id, LearningPlan.plan_date == date_str)
        .first()
    )
    existing_tasks = (
        db.query(DailyTask)
        .filter(DailyTask.user_id == user.id, DailyTask.scheduled_date == date_str)
        .order_by(DailyTask.id.asc())
        .all()
    )

    if existing_plan and existing_plan.lesson and existing_tasks and not force_regenerate:
        return {
            "date": date_str,
            "plan": existing_plan,
            "lesson": existing_plan.lesson,
            "tasks": existing_tasks,
            "adaptation_summary": existing_plan.adaptation_summary,
        }

    # Retrieve previous plans & task completion status (NEVER auto-complete incomplete tasks)
    prev_plans = (
        db.query(LearningPlan)
        .filter(LearningPlan.user_id == user.id, LearningPlan.plan_date < date_str)
        .order_by(LearningPlan.plan_date.desc())
        .limit(7)
        .all()
    )
    recent_item_ids = [p.curriculum_item_id for p in prev_plans if p.curriculum_item_id]

    prev_tasks = (
        db.query(DailyTask)
        .filter(DailyTask.user_id == user.id, DailyTask.scheduled_date < date_str)
        .order_by(DailyTask.scheduled_date.desc())
        .limit(15)
        .all()
    )
    prev_total = len(prev_tasks)
    prev_done = sum(1 for t in prev_tasks if t.status == "completed")
    prev_incomplete = [t for t in prev_tasks if t.status in ("pending", "in_progress", "needs_revision")]

    completion_rate = (prev_done / prev_total) if prev_total > 0 else 1.0
    if prev_total > 0 and completion_rate < 0.6:
        workload_scale = 0.75
        adaptation_note = (
            f"Previous completion was {int(completion_rate * 100)}%. Reduced new load by 25% "
            f"and prioritized revision of unfinished topics."
        )
    elif prev_total > 0 and completion_rate >= 0.85:
        workload_scale = 1.05
        adaptation_note = (
            f"Strong momentum ({int(completion_rate * 100)}% completion). Advancing across core tracks "
            f"plus project implementation."
        )
    else:
        workload_scale = 1.0
        adaptation_note = "Balanced multi-track daily mission calibrated to your daily study target."

    adjusted_budget = int(daily_minutes_budget * workload_scale)

    completed_slugs, completed_topic_ids, weak_titles = _completed_slugs_for_user(db, user.id)
    # Enforce ONE-WEEK-AT-A-TIME: restrict curriculum pool strictly to unlocked weeks <= active_week_no
    all_curriculum = (
        db.query(MasterCurriculumItem)
        .filter(
            MasterCurriculumItem.is_active == True,
            MasterCurriculumItem.week_number <= active_week_no,
        )
        .order_by(MasterCurriculumItem.order_index.asc())
        .all()
    )

    by_track: Dict[str, List[MasterCurriculumItem]] = {}
    for it in all_curriculum:
        by_track.setdefault(it.track_slug, []).append(it)

    # Rotate primary track by day/history so all tracks progress systematically
    track_rotation = ["gate_cs_2027", "dsa", "python", "c", "aiml", "be_honours"]
    chosen_track = track_rotation[len(prev_plans) % len(track_rotation)]
    primary_item = _pick_next_curriculum_item(
        by_track.get(chosen_track, all_curriculum),
        completed_slugs,
        recent_item_ids,
    )
    if not primary_item:
        primary_item = all_curriculum[0]

    primary_topic = (
        db.query(Topic).filter(Topic.id == primary_item.linked_topic_id).first()
        if primary_item.linked_topic_id
        else None
    )

    pending_titles = [
        it.title for it in all_curriculum if it.topic_slug not in completed_slugs
    ][:8]
    weak_list = sorted(weak_titles)[:6]
    major_task_dict = _build_major_project_task(db, user.id)

    fallback_pkg = _build_fallback_package(db, user, primary_item, primary_topic, major_task_dict, weak_list)
    if use_gemini:
        validated_pkg, generated_via = _call_gemini_daily_package(
            user=user,
            item=primary_item,
            topic=primary_topic,
            major_task=major_task_dict,
            weak_areas=weak_list,
            pending_titles=pending_titles,
            fallback=fallback_pkg,
        )
    else:
        validated_pkg, generated_via = fallback_pkg, "structured_engine"

    snapshot = {
        "prev_total_tasks": prev_total,
        "prev_completed_tasks": prev_done,
        "completion_rate": round(completion_rate, 2),
        "completed_curriculum_count": len(completed_slugs),
        "total_curriculum_count": len(all_curriculum),
        "adjusted_budget_minutes": adjusted_budget,
    }

    if existing_plan:
        plan = existing_plan
        plan.week_number = active_week_no
        plan.curriculum_week_id = active_cw.id if active_cw else None
        plan.curriculum_item_id = primary_item.id
        plan.topic_id = primary_topic.id if primary_topic else None
        plan.subject = validated_pkg.subject
        plan.topic_title = validated_pkg.topic
        plan.adaptation_summary = adaptation_note
        plan.weak_areas = weak_list
        plan.pending_topics = pending_titles
        plan.completion_snapshot = snapshot
        plan.generated_via = generated_via
    else:
        plan = LearningPlan(
            user_id=user.id,
            plan_date=date_str,
            week_number=active_week_no,
            curriculum_week_id=active_cw.id if active_cw else None,
            curriculum_item_id=primary_item.id,
            topic_id=primary_topic.id if primary_topic else None,
            subject=validated_pkg.subject,
            topic_title=validated_pkg.topic,
            adaptation_summary=adaptation_note,
            weak_areas=weak_list,
            pending_topics=pending_titles,
            completion_snapshot=snapshot,
            generated_via=generated_via,
            status="active",
        )
        db.add(plan)
        db.flush()

    # Upsert LessonExplanation
    lesson = db.query(LessonExplanation).filter(LessonExplanation.plan_id == plan.id).first()
    pkg_dump = validated_pkg.model_dump()
    if lesson:
        lesson.topic_id = primary_topic.id if primary_topic else None
        lesson.week_number = active_week_no
        lesson.subject = pkg_dump["subject"]
        lesson.topic = pkg_dump["topic"]
        lesson.learning_objectives = pkg_dump["learning_objectives"]
        lesson.detailed_explanation = pkg_dump["detailed_explanation"]
        lesson.examples = pkg_dump["examples"]
        lesson.important_formulas = pkg_dump["important_formulas"]
        lesson.python_implementation = pkg_dump["python_implementation"]
        lesson.c_implementation = pkg_dump["c_implementation"]
        lesson.python_c_comparison = pkg_dump["python_c_comparison"]
        lesson.practice_questions = pkg_dump["practice_questions"]
        lesson.gate_questions = pkg_dump["gate_questions"]
        lesson.interview_questions = pkg_dump["interview_questions"]
        lesson.major_project_task = pkg_dump["major_project_task"]
        lesson.video_prompts = pkg_dump["video_prompts"]
        lesson.daily_assessment = pkg_dump["daily_assessment"]
        lesson.generated_via = generated_via
    else:
        lesson = LessonExplanation(
            plan_id=plan.id,
            user_id=user.id,
            topic_id=primary_topic.id if primary_topic else None,
            week_number=active_week_no,
            subject=pkg_dump["subject"],
            topic=pkg_dump["topic"],
            learning_objectives=pkg_dump["learning_objectives"],
            detailed_explanation=pkg_dump["detailed_explanation"],
            examples=pkg_dump["examples"],
            important_formulas=pkg_dump["important_formulas"],
            python_implementation=pkg_dump["python_implementation"],
            c_implementation=pkg_dump["c_implementation"],
            python_c_comparison=pkg_dump["python_c_comparison"],
            practice_questions=pkg_dump["practice_questions"],
            gate_questions=pkg_dump["gate_questions"],
            interview_questions=pkg_dump["interview_questions"],
            major_project_task=pkg_dump["major_project_task"],
            video_prompts=pkg_dump["video_prompts"],
            daily_assessment=pkg_dump["daily_assessment"],
            generated_via=generated_via,
        )
        db.add(lesson)

    # Sync VideoPrompt rows if linked to Topic (track synced topic IDs to avoid duplicate inserts before flush)
    synced_vp_topic_ids: Set[int] = set()
    if primary_topic:
        for ptype in ("python", "c", "aiml"):
            vp = (
                db.query(VideoPrompt)
                .filter(
                    VideoPrompt.user_id == user.id,
                    VideoPrompt.topic_id == primary_topic.id,
                    VideoPrompt.prompt_type == ptype,
                )
                .first()
            )
            prompt_text = pkg_dump["video_prompts"][ptype]
            if not vp:
                db.add(
                    VideoPrompt(
                        user_id=user.id,
                        topic_id=primary_topic.id,
                        prompt_type=ptype,
                        prompt_text=prompt_text,
                        generated_via=generated_via,
                    )
                )
        synced_vp_topic_ids.add(primary_topic.id)
        db.flush()

    # Manage DailyTasks with unique task_key to prevent duplicate scheduled tasks
    if force_regenerate and existing_tasks:
        for t in existing_tasks:
            if t.status != "completed" and t.is_ai_generated:
                db.delete(t)
        db.flush()

    existing_keys = {
        t.task_key
        for t in db.query(DailyTask)
        .filter(DailyTask.user_id == user.id, DailyTask.scheduled_date == date_str, DailyTask.task_key.isnot(None))
        .all()
    }

    def _add_task_once(task_key: str, **kwargs) -> Optional[DailyTask]:
        if task_key in existing_keys:
            return None
        existing_keys.add(task_key)
        dt = DailyTask(
            user_id=user.id,
            plan_id=plan.id,
            scheduled_date=date_str,
            task_key=task_key,
            is_ai_generated=True,
            **kwargs,
        )
        db.add(dt)
        return dt

    minutes_used = 0
    created_count = 0

    if prev_incomplete:
        carry = prev_incomplete[0]
        if _add_task_once(
            "revision_carry",
            topic_id=carry.topic_id,
            curriculum_item_id=carry.curriculum_item_id,
            subject=carry.subject,
            title=f"Revision & Completion: {carry.topic_name}",
            topic_name=carry.topic_name,
            estimated_minutes=min(45, carry.estimated_minutes),
            difficulty=carry.difficulty,
            status="needs_revision",
            ai_rationale="Carried forward from incomplete previous session for manual review.",
        ):
            minutes_used += min(45, carry.estimated_minutes)
            created_count += 1

    # Core tracks (GATE, DSA, Python, C, AI/ML)
    for subject_label, track_slug, _cat in CORE_TRACK_ORDER:
        if minutes_used >= adjusted_budget and created_count >= 4:
            break
        track_items = by_track.get(track_slug, [])
        picked = _pick_next_curriculum_item(track_items, completed_slugs, recent_item_ids)
        if not picked:
            continue
        topic_obj = db.query(Topic).filter(Topic.id == picked.linked_topic_id).first() if picked.linked_topic_id else None
        if topic_obj:
            prog = (
                db.query(TopicProgress)
                .filter(TopicProgress.user_id == user.id, TopicProgress.topic_id == topic_obj.id)
                .first()
            )
            if not prog:
                db.add(TopicProgress(user_id=user.id, topic_id=topic_obj.id, status="not_started", completion_percent=0))
            if topic_obj.id not in synced_vp_topic_ids:
                fallback_vp_map = {
                    "python": _fallback_python_prompt(topic_obj),
                    "c": _fallback_c_prompt(topic_obj),
                    "aiml": _fallback_aiml_prompt(topic_obj),
                }
                for ptype in ("python", "c", "aiml"):
                    vp_ex = (
                        db.query(VideoPrompt)
                        .filter(VideoPrompt.user_id == user.id, VideoPrompt.topic_id == topic_obj.id, VideoPrompt.prompt_type == ptype)
                        .first()
                    )
                    if not vp_ex:
                        db.add(
                            VideoPrompt(
                                user_id=user.id,
                                topic_id=topic_obj.id,
                                prompt_type=ptype,
                                prompt_text=fallback_vp_map[ptype],
                                generated_via="structured_engine",
                            )
                        )
                synced_vp_topic_ids.add(topic_obj.id)

        if _add_task_once(
            f"track_{track_slug}",
            topic_id=topic_obj.id if topic_obj else None,
            curriculum_item_id=picked.id,
            subject=subject_label,
            title=f"Master {picked.title}",
            topic_name=picked.title,
            estimated_minutes=picked.estimated_minutes,
            difficulty=picked.difficulty,
            status="pending",
            ai_rationale=f"{adaptation_note} Grounded in master curriculum ({picked.topic_slug}).",
        ):
            minutes_used += picked.estimated_minutes
            created_count += 1

    # Major Project task
    if _add_task_once(
        "major_project",
        topic_id=None,
        curriculum_item_id=None,
        subject="Major Project",
        title=major_task_dict["task_title"],
        topic_name=major_task_dict["project_name"],
        estimated_minutes=45,
        difficulty="Hard",
        status="pending",
        ai_rationale=major_task_dict["description"],
    ):
        created_count += 1

    # Mini-Project task
    mini_item = _pick_next_curriculum_item(by_track.get("mini_projects", []), completed_slugs, recent_item_ids)
    if mini_item and _add_task_once(
        "mini_project",
        topic_id=None,
        curriculum_item_id=mini_item.id,
        subject="Mini Project",
        title=f"Build Mini-Project: {mini_item.title}",
        topic_name=mini_item.title,
        estimated_minutes=mini_item.estimated_minutes,
        difficulty=mini_item.difficulty,
        status="pending",
        ai_rationale=mini_item.description,
    ):
        created_count += 1

    # B.E. Honours task
    honours_item = _pick_next_curriculum_item(by_track.get("be_honours", []), completed_slugs, recent_item_ids)
    if honours_item and _add_task_once(
        "be_honours",
        topic_id=None,
        curriculum_item_id=honours_item.id,
        subject="B.E. Honours",
        title=honours_item.title,
        topic_name=honours_item.title,
        estimated_minutes=honours_item.estimated_minutes,
        difficulty=honours_item.difficulty,
        status="pending",
        ai_rationale=honours_item.description,
    ):
        created_count += 1

    if created_count > 0:
        db.add(
            Notification(
                user_id=user.id,
                title=f"Daily Learning Package Ready ({date_str})",
                message=f"Published '{validated_pkg.topic}' ({validated_pkg.subject}) with {created_count} scheduled tasks.",
                category="ai_engine",
            )
        )

    db.commit()
    db.refresh(plan)
    db.refresh(lesson)

    all_today = (
        db.query(DailyTask)
        .filter(DailyTask.user_id == user.id, DailyTask.scheduled_date == date_str)
        .order_by(DailyTask.id.asc())
        .all()
    )
    return {
        "date": date_str,
        "plan": plan,
        "lesson": lesson,
        "tasks": all_today,
        "adaptation_summary": plan.adaptation_summary,
    }
