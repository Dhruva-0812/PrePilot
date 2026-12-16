import json
import logging
import re
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.code_review import AICodeReview, CodeSubmission
from app.models.dsa_weekly import (
    DSAAttempt,
    DSAProblem,
    WeeklyDSAAssignment,
    WeeklyProgressReport,
)
from app.models.learning import DailyTask, Topic, TopicProgress
from app.models.pipeline import CurriculumWeek, ScheduledJobLog
from app.models.user import User
from app.models.workspace import Notification, StudySession
from app.schemas.pipeline3 import WeeklyDSAGenerationPayload
from app.services.dsa_bank_seed import seed_dsa_problem_bank
from app.services.week_service import get_user_active_week_number

logger = logging.getLogger(__name__)
settings = get_settings()
IST = ZoneInfo("Asia/Kolkata")


def current_week_bounds_ist(ref_date: Optional[str] = None) -> Tuple[str, str]:
    """Returns (week_start Monday ISO, week_end Sunday ISO) in Asia/Kolkata."""
    if ref_date:
        d = datetime.fromisoformat(ref_date).date()
    else:
        d = datetime.now(IST).date()
    monday = d - timedelta(days=d.weekday())
    sunday = monday + timedelta(days=6)
    return monday.isoformat(), sunday.isoformat()


def _extract_json_block(raw: str) -> str:
    cleaned = raw.strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned)
    if fence:
        return fence.group(1).strip()
    return cleaned


def _compute_weak_patterns_and_distribution(
    db: Session,
    user_id: int,
) -> Tuple[List[str], Dict[str, int], str, float]:
    """
    Analyses DSA attempts + CodeSubmissions to identify weak patterns
    and adapt the initial 30/50/20 Easy/Medium/Hard distribution.
    """
    past_attempts = db.query(DSAAttempt).filter(DSAAttempt.user_id == user_id).all()
    past_subs = db.query(CodeSubmission).filter(CodeSubmission.user_id == user_id).all()

    pattern_stats: Dict[str, Dict[str, int]] = defaultdict(lambda: {"total": 0, "accepted": 0, "hints": 0})
    for att in past_attempts:
        pat = att.pattern or att.topic
        pattern_stats[pat]["total"] += max(1, att.attempts)
        if att.accepted:
            pattern_stats[pat]["accepted"] += 1
        pattern_stats[pat]["hints"] += att.hints_used

    # Include failed code submissions in pattern weakness detection
    for sub in past_subs:
        pat = "Arrays" if "array" in sub.problem_title.lower() else "Stack" if "paren" in sub.problem_title.lower() else "Binary Search" if "search" in sub.problem_title.lower() else "DSA"
        pattern_stats[pat]["total"] += 1
        if sub.status == "passed":
            pattern_stats[pat]["accepted"] += 1

    weak_patterns: List[str] = []
    for pat, st in pattern_stats.items():
        rate = st["accepted"] / max(1, st["total"])
        if rate < 0.6 or st["hints"] >= 3:
            weak_patterns.append(pat)

    total_solved_or_tried = len(past_attempts) + len(past_subs)
    total_accepted = sum(1 for a in past_attempts if a.accepted) + sum(1 for s in past_subs if s.status == "passed")
    acceptance_rate = (total_accepted / total_solved_or_tried) if total_solved_or_tried > 0 else 0.5

    if total_solved_or_tried == 0:
        dist = {"easy": 30, "medium": 50, "hard": 20}
        note = "Initial balanced calibration: 30% Easy, 50% Medium, 20% Hard."
    elif acceptance_rate >= 0.8:
        dist = {"easy": 20, "medium": 50, "hard": 30}
        note = (
            f"High recent acceptance ({int(acceptance_rate * 100)}%). "
            f"Adapted upward to 20% Easy, 50% Medium, 30% Hard."
        )
    elif acceptance_rate < 0.45:
        dist = {"easy": 40, "medium": 50, "hard": 10}
        note = (
            f"Acceptance was {int(acceptance_rate * 100)}%. "
            f"Adapted to 40% Easy, 50% Medium, 10% Hard to reinforce weak patterns."
        )
    else:
        dist = {"easy": 30, "medium": 50, "hard": 20}
        note = (
            f"Steady {int(acceptance_rate * 100)}% acceptance. "
            f"Maintaining 30% Easy, 50% Medium, 20% Hard distribution."
        )

    if not weak_patterns:
        weak_patterns = ["Sliding Window", "Dynamic Programming", "BFS/DFS"]

    return weak_patterns[:4], dist, note, round(acceptance_rate * 100, 1)


def _generate_supplementary_problems(
    completed_topics: List[str],
    weak_patterns: List[str],
    dist: Dict[str, int],
    week_start: str,
) -> Tuple[WeeklyDSAGenerationPayload, str]:
    fallback = WeeklyDSAGenerationPayload(
        title=f"Weekly DSA Challenge ({week_start})",
        adaptation_notes=(
            f"Targeting weak patterns ({', '.join(weak_patterns)}) and reinforcing "
            f"weekly topics ({', '.join(completed_topics[:3]) or 'Core DSA'})."
        ),
        supplementary_problems=[
            {
                "title": f"Original Drill: {weak_patterns[0]} State Invariant",
                "topic": "Arrays" if "Window" in weak_patterns[0] or "Pointer" in weak_patterns[0] else "DSA",
                "pattern": weak_patterns[0],
                "difficulty": "Medium",
                "summary": f"Original PrepPilot exercise: implement an O(n) invariant tracker for {weak_patterns[0]} with boundary validation.",
                "hints": [
                    "Define the window or recurrence invariant before writing loops.",
                    "Test empty, single-element, and all-equal edge cases.",
                ],
            },
            {
                "title": f"Original Drill: {weak_patterns[-1]} Complexity Cut",
                "topic": "Dynamic Programming" if "DP" in weak_patterns[-1] or "Dynamic" in weak_patterns[-1] else "Graphs",
                "pattern": weak_patterns[-1],
                "difficulty": "Hard" if dist["hard"] >= 20 else "Easy",
                "summary": f"Original PrepPilot exercise: optimize a brute-force {weak_patterns[-1]} solver down to polynomial/linear auxiliary space.",
                "hints": [
                    "Identify overlapping subproblems or redundant traversals.",
                    "Track state transitions explicitly.",
                ],
            },
        ],
    )

    if not settings.GEMINI_API_KEY:
        return fallback, "structured_engine"

    schema_hint = json.dumps(WeeklyDSAGenerationPayload.model_json_schema(), indent=2)
    prompt = (
        f"You are PrepPilot's DSA Coach.\n"
        f"Generate 2 ORIGINAL supplementary practice problems (never copy LeetCode/HackerRank statements).\n"
        f"Week start: {week_start}\n"
        f"Completed topics this week: {completed_topics}\n"
        f"Weak patterns to target: {weak_patterns}\n"
        f"Difficulty distribution: {dist}\n\n"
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
        validated = WeeklyDSAGenerationPayload.model_validate(data)
        return validated, "gemini_api"
    except Exception as exc:
        logger.warning("Gemini weekly DSA supplementary generation fallback: %s", exc)
        return fallback, "structured_engine"


def generate_weekly_dsa_for_user(
    db: Session,
    user: User,
    week_start: Optional[str] = None,
    force: bool = False,
) -> WeeklyDSAAssignment:
    seed_dsa_problem_bank(db)
    w_start, w_end = current_week_bounds_ist(week_start)
    active_week_no = get_user_active_week_number(db, user.id)
    dsa_cw = (
        db.query(CurriculumWeek)
        .filter(
            CurriculumWeek.user_id == user.id,
            CurriculumWeek.course_slug == "dsa",
            CurriculumWeek.status.in_(("PUBLISHED", "IN_PROGRESS", "REVIEW_PENDING")),
        )
        .first()
    )

    existing = (
        db.query(WeeklyDSAAssignment)
        .filter(WeeklyDSAAssignment.user_id == user.id, WeeklyDSAAssignment.week_start == w_start)
        .first()
    )
    if existing and not force:
        return existing

    # 1. Fetch topics completed during the week (constrained to unlocked weeks <= active_week_no)
    week_tasks = (
        db.query(DailyTask)
        .filter(
            DailyTask.user_id == user.id,
            DailyTask.scheduled_date >= w_start,
            DailyTask.scheduled_date <= w_end,
            DailyTask.status == "completed",
        )
        .all()
    )
    completed_topics = list({t.topic_name for t in week_tasks})
    if not completed_topics:
        recent_prog = (
            db.query(TopicProgress, Topic)
            .join(Topic, TopicProgress.topic_id == Topic.id)
            .filter(
                TopicProgress.user_id == user.id,
                TopicProgress.status == "completed",
                Topic.week_number <= active_week_no,
            )
            .limit(5)
            .all()
        )
        completed_topics = [tp.title for _pr, tp in recent_prog]
    if not completed_topics and dsa_cw and dsa_cw.outline_topics:
        completed_topics = [ot.get("title", "") for ot in dsa_cw.outline_topics if ot.get("title")]

    # 2-4. Analyse history, identify weak patterns, adapt difficulty distribution
    weak_patterns, dist, dist_note, _acc = _compute_weak_patterns_and_distribution(db, user.id)

    # 5-8. Match curated bank + generate original supplementary problems
    gen_payload, via = _generate_supplementary_problems(completed_topics, weak_patterns, dist, w_start)

    # Create original supplementary problems in DSAProblem bank (deduplicated by slug)
    supplementary_objs: List[DSAProblem] = []
    for idx, sp in enumerate(gen_payload.supplementary_problems, start=1):
        orig_slug = f"orig-{w_start}-u{user.id}-{idx}"
        prob = db.query(DSAProblem).filter(DSAProblem.slug == orig_slug).first()
        if not prob:
            prob = DSAProblem(
                slug=orig_slug,
                title=sp.title,
                platform="PrepPilot Original",
                url="",
                topic=sp.topic,
                pattern=sp.pattern,
                difficulty=sp.difficulty,
                summary=sp.summary,
                hints=sp.hints,
                is_original=True,
            )
            db.add(prob)
            db.flush()
        supplementary_objs.append(prob)

    # Pick 10 total problems (8 from verified curated bank + 2 original) honoring difficulty distribution
    total_target = 10
    target_counts = {
        "Easy": max(1, round(total_target * dist["easy"] / 100)),
        "Hard": max(1, round(total_target * dist["hard"] / 100)),
    }
    target_counts["Medium"] = max(1, total_target - target_counts["Easy"] - target_counts["Hard"])

    previously_accepted_ids = {
        a.problem_id
        for a in db.query(DSAAttempt).filter(DSAAttempt.user_id == user.id, DSAAttempt.accepted == True).all()
    }

    curated_pool = db.query(DSAProblem).filter(DSAProblem.is_original == False).all()
    selected_problems: List[DSAProblem] = list(supplementary_objs)
    selected_ids = {p.id for p in selected_problems}

    # Count already filled by supplementary problems
    filled = defaultdict(int)
    for sp in supplementary_objs:
        filled[sp.difficulty] += 1

    for diff in ("Easy", "Medium", "Hard"):
        needed = max(0, target_counts[diff] - filled[diff])
        candidates = [p for p in curated_pool if p.difficulty == diff and p.id not in selected_ids]
        # Prioritize weak patterns and unsolved problems
        candidates.sort(
            key=lambda p: (
                0 if p.id not in previously_accepted_ids else 1,
                0 if p.pattern in weak_patterns else 1,
                p.id,
            )
        )
        for c in candidates[:needed]:
            selected_problems.append(c)
            selected_ids.add(c.id)

    if existing:
        assignment = existing
        assignment.week_number = active_week_no
        assignment.curriculum_week_id = dsa_cw.id if dsa_cw else None
        assignment.title = gen_payload.title
        assignment.completed_topics = completed_topics
        assignment.weak_patterns = weak_patterns
        assignment.difficulty_distribution = dist
        assignment.adaptation_notes = f"{dist_note} {gen_payload.adaptation_notes}"
        assignment.generated_via = via
    else:
        assignment = WeeklyDSAAssignment(
            user_id=user.id,
            week_number=active_week_no,
            curriculum_week_id=dsa_cw.id if dsa_cw else None,
            week_start=w_start,
            week_end=w_end,
            title=gen_payload.title,
            completed_topics=completed_topics,
            weak_patterns=weak_patterns,
            difficulty_distribution=dist,
            adaptation_notes=f"{dist_note} {gen_payload.adaptation_notes}",
            generated_via=via,
            status="active",
        )
        db.add(assignment)
        db.flush()

    existing_prob_ids = {
        a.problem_id
        for a in db.query(DSAAttempt).filter(DSAAttempt.weekly_assignment_id == assignment.id).all()
    }
    for prob in selected_problems:
        if prob.id in existing_prob_ids:
            continue
        db.add(
            DSAAttempt(
                user_id=user.id,
                weekly_assignment_id=assignment.id,
                problem_id=prob.id,
                problem_name=prob.title,
                platform=prob.platform,
                url=prob.url,
                topic=prob.topic,
                pattern=prob.pattern,
                difficulty=prob.difficulty,
                attempts=0,
                accepted=False,
                time_taken_minutes=0,
                hints_used=0,
                review_status="not_reviewed",
            )
        )

    db.add(
        Notification(
            user_id=user.id,
            title=f"Weekly DSA Challenge Published ({w_start})",
            message=f"{len(selected_problems)} problems ({dist['easy']}% Easy / {dist['medium']}% Medium / {dist['hard']}% Hard) targeting {', '.join(weak_patterns[:2])}.",
            category="ai_engine",
        )
    )
    db.commit()
    db.refresh(assignment)
    return assignment


def generate_weekly_report_for_user(
    db: Session,
    user: User,
    week_start: Optional[str] = None,
    force: bool = False,
) -> WeeklyProgressReport:
    w_start, w_end = current_week_bounds_ist(week_start)
    existing = (
        db.query(WeeklyProgressReport)
        .filter(WeeklyProgressReport.user_id == user.id, WeeklyProgressReport.week_start == w_start)
        .first()
    )
    if existing and not force:
        return existing

    tasks = (
        db.query(DailyTask)
        .filter(DailyTask.user_id == user.id, DailyTask.scheduled_date >= w_start, DailyTask.scheduled_date <= w_end)
        .all()
    )
    tasks_done = sum(1 for t in tasks if t.status == "completed")

    sessions = (
        db.query(StudySession)
        .filter(StudySession.user_id == user.id, StudySession.date >= w_start, StudySession.date <= w_end)
        .all()
    )
    study_minutes = sum(s.duration_minutes for s in sessions)

    attempts = (
        db.query(DSAAttempt)
        .join(WeeklyDSAAssignment, DSAAttempt.weekly_assignment_id == WeeklyDSAAssignment.id)
        .filter(DSAAttempt.user_id == user.id, WeeklyDSAAssignment.week_start == w_start)
        .all()
    )
    dsa_accepted = sum(1 for a in attempts if a.accepted)
    dsa_total = len(attempts)
    acceptance_rate = round((dsa_accepted / dsa_total) * 100, 1) if dsa_total else 0.0

    reviews = db.query(AICodeReview).filter(AICodeReview.user_id == user.id).all()
    avg_review = round(sum(r.score for r in reviews) / len(reviews), 1) if reviews else 0.0

    weak_patterns, dist, _note, _acc = _compute_weak_patterns_and_distribution(db, user.id)

    metrics = {
        "tasks_completed": tasks_done,
        "tasks_total": len(tasks),
        "study_hours": round(study_minutes / 60.0, 1),
        "dsa_accepted": dsa_accepted,
        "dsa_total": dsa_total,
        "code_reviews_count": len(reviews),
        "difficulty_distribution": dist,
    }

    recommendations = [
        f"Focus extra drills on weak patterns: {', '.join(weak_patterns)}.",
        "Submit at least 3 solutions in Code Lab (Python + C) to lift average code quality score.",
        "Review incomplete daily tasks manually before Monday's 5 AM cycle.",
    ]

    summary_md = (
        f"### Weekly Progress Report ({w_start} to {w_end})\n\n"
        f"- **Daily Tasks Completed:** {tasks_done} / {len(tasks)}\n"
        f"- **Logged Study Time:** {metrics['study_hours']} hours\n"
        f"- **Weekly DSA Acceptance:** {dsa_accepted} / {dsa_total} ({acceptance_rate}%)\n"
        f"- **Average AI Code Review Score:** {avg_review}/100 ({len(reviews)} submissions)\n"
        f"- **Weak Patterns Identified:** {', '.join(weak_patterns)}"
    )

    if existing:
        report = existing
        report.summary_markdown = summary_md
        report.metrics = metrics
        report.weak_patterns = weak_patterns
        report.recommendations = recommendations
        report.acceptance_rate = acceptance_rate
        report.avg_review_score = avg_review
    else:
        report = WeeklyProgressReport(
            user_id=user.id,
            week_start=w_start,
            week_end=w_end,
            summary_markdown=summary_md,
            metrics=metrics,
            weak_patterns=weak_patterns,
            recommendations=recommendations,
            acceptance_rate=acceptance_rate,
            avg_review_score=avg_review,
            generated_via="structured_engine",
        )
        db.add(report)

    db.add(
        Notification(
            user_id=user.id,
            title=f"Weekly Progress Report Ready ({w_start})",
            message=f"Tasks: {tasks_done}/{len(tasks)} · DSA Acceptance: {acceptance_rate}% · Avg Code Score: {avg_review}/100.",
            category="ai_engine",
        )
    )
    db.commit()
    db.refresh(report)
    return report


def run_weekly_dsa_for_all_users(
    db: Session,
    user_id: Optional[int] = None,
    force: bool = False,
) -> dict:
    from app.services.scheduler_service import _execute_idempotent_job

    w_start, _ = current_week_bounds_ist()
    users_q = db.query(User).filter(User.is_active == True)
    if user_id is not None:
        users_q = users_q.filter(User.id == user_id)
    users = users_q.all()

    processed = 0
    skipped = 0
    for u in users:
        jkey = f"{w_start}:user:{u.id}"
        existing = (
            db.query(ScheduledJobLog)
            .filter(ScheduledJobLog.job_name == "weekly_dsa_generator", ScheduledJobLog.job_key == jkey)
            .first()
        )
        if existing and existing.status == "success" and not force:
            skipped += 1
            continue
        log_row = _execute_idempotent_job(
            db,
            job_name="weekly_dsa_generator",
            job_key=jkey,
            user_id=u.id,
            force=force,
            fn=lambda usr=u: {
                "assignment_id": generate_weekly_dsa_for_user(db, usr, week_start=w_start, force=force).id,
                "week_start": w_start,
            },
        )
        if log_row.status == "success":
            processed += 1

    return {"job": "weekly_dsa_generator", "week_start": w_start, "processed": processed, "skipped": skipped}


def run_weekly_report_for_all_users(
    db: Session,
    user_id: Optional[int] = None,
    force: bool = False,
) -> dict:
    from app.services.scheduler_service import _execute_idempotent_job

    w_start, _ = current_week_bounds_ist()
    users_q = db.query(User).filter(User.is_active == True)
    if user_id is not None:
        users_q = users_q.filter(User.id == user_id)
    users = users_q.all()

    processed = 0
    skipped = 0
    for u in users:
        jkey = f"{w_start}:user:{u.id}"
        existing = (
            db.query(ScheduledJobLog)
            .filter(ScheduledJobLog.job_name == "weekly_progress_report", ScheduledJobLog.job_key == jkey)
            .first()
        )
        if existing and existing.status == "success" and not force:
            skipped += 1
            continue
        log_row = _execute_idempotent_job(
            db,
            job_name="weekly_progress_report",
            job_key=jkey,
            user_id=u.id,
            force=force,
            fn=lambda usr=u: {
                "report_id": generate_weekly_report_for_user(db, usr, week_start=w_start, force=force).id,
                "week_start": w_start,
            },
        )
        if log_row.status == "success":
            processed += 1

    return {"job": "weekly_progress_report", "week_start": w_start, "processed": processed, "skipped": skipped}
