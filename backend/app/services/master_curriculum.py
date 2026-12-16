from typing import Dict, List
from sqlalchemy.orm import Session

from app.models.learning import LearningPath, Topic
from app.models.pipeline import MasterCurriculumItem, ProjectMilestone
from app.models.workspace import Project
from app.services.seed_curriculum import PATHS_AND_TOPICS
from app.services.seed_projects import MINI_PROJECT_BLUEPRINTS


PATH_TO_TRACK = {
    "gate": ("gate_cs_2027", "GATE CS 2027", "GATE"),
    "python": ("python", "Python Programming", "Python"),
    "c": ("c", "C Programming", "C"),
    "dsa": ("dsa", "Data Structures & Algorithms", "DSA"),
    "aiml": ("aiml", "AI / ML Engineering", "AI/ML"),
}

# Explicit prerequisite slug chains across core topics
TOPIC_DEPENDENCY_SLUGS: Dict[str, List[str]] = {
    "py-data-structures": ["py-fundamentals"],
    "py-functions": ["py-data-structures"],
    "py-oop": ["py-functions"],
    "py-file-handling": ["py-functions"],
    "py-modules": ["py-file-handling"],
    "py-libraries": ["py-modules"],
    "py-backend": ["py-oop", "py-libraries"],
    "c-operators": ["c-fundamentals"],
    "c-arrays": ["c-operators"],
    "c-strings": ["c-arrays"],
    "c-functions": ["c-strings"],
    "c-pointers": ["c-functions", "c-arrays"],
    "c-structures": ["c-pointers"],
    "c-dma": ["c-pointers"],
    "c-data-structures": ["c-structures", "c-dma"],
    "c-file-handling": ["c-structures"],
    "dsa-arrays": ["dsa-complexity"],
    "dsa-strings": ["dsa-arrays"],
    "dsa-hashing": ["dsa-arrays"],
    "dsa-searching": ["dsa-arrays"],
    "dsa-sorting": ["dsa-complexity"],
    "dsa-linked-lists": ["dsa-arrays"],
    "dsa-stacks": ["dsa-linked-lists"],
    "dsa-queues": ["dsa-stacks"],
    "dsa-trees": ["dsa-queues"],
    "dsa-graphs": ["dsa-trees"],
    "dsa-greedy": ["dsa-sorting"],
    "dsa-dp": ["dsa-greedy"],
    "dsa-advanced": ["dsa-trees", "dsa-graphs"],
    "gate-prog-ds": ["c-pointers"],
    "gate-algorithms": ["gate-prog-ds"],
    "gate-coa": ["gate-digital-logic"],
    "gate-os": ["gate-coa"],
    "gate-compiler": ["gate-toc"],
    "aiml-py-ds": ["py-fundamentals"],
    "aiml-numpy": ["aiml-py-ds"],
    "aiml-pandas": ["aiml-numpy"],
    "aiml-matplotlib": ["aiml-pandas"],
    "aiml-linear-algebra": ["aiml-numpy"],
    "aiml-preprocessing": ["aiml-pandas", "aiml-statistics"],
    "aiml-supervised": ["aiml-preprocessing"],
    "aiml-unsupervised": ["aiml-linear-algebra"],
    "aiml-deep-learning": ["aiml-supervised"],
    "aiml-evaluation": ["aiml-supervised"],
    "aiml-deployment": ["aiml-evaluation", "py-backend"],
}

MAJOR_PROJECT_CURRICULUM = [
    (
        "major_preppilot",
        "PrepPilot Major Project",
        "Major Project",
        "preppilot-m1-schema-auth",
        "PrepPilot: Core Schema, JWT Auth & Onboarding",
        "Design SQLAlchemy models, JWT authentication, and user preference persistence.",
        1,
        "Medium",
        60,
        ["py-backend"],
        "major-preppilot",
    ),
    (
        "major_preppilot",
        "PrepPilot Major Project",
        "Major Project",
        "preppilot-m2-daily-pipeline",
        "PrepPilot: Daily AI Learning Generator & Scheduler",
        "Implement curriculum-grounded Gemini lesson generation, APScheduler cron jobs, and daily mission dashboard.",
        2,
        "Hard",
        75,
        ["preppilot-m1-schema-auth"],
        "major-preppilot",
    ),
    (
        "major_preppilot",
        "PrepPilot Major Project",
        "Major Project",
        "preppilot-m3-code-sandbox",
        "PrepPilot: Isolated Code Sandbox & AI Reviewer",
        "Build Python/C isolated test execution, Monaco editor workspace, and structured Gemini code review.",
        3,
        "Hard",
        75,
        ["preppilot-m2-daily-pipeline"],
        "major-preppilot",
    ),
    (
        "major_preppilot",
        "PrepPilot Major Project",
        "Major Project",
        "preppilot-m4-weekly-dsa",
        "PrepPilot: Weekly DSA Engine & Analytics Reports",
        "Implement adaptive weekly DSA assignment generation, curated problem bank, and weekly progress reports.",
        4,
        "Hard",
        65,
        ["preppilot-m3-code-sandbox", "dsa-graphs"],
        "major-preppilot",
    ),
    (
        "major_gridsense",
        "GridSense Major Project",
        "Major Project",
        "gridsense-m1-eda-ingestion",
        "GridSense: Smart-Grid Time-Series Ingestion & Validation",
        "Ingest hourly substation load and weather streams with schema validation and missing-value imputation.",
        1,
        "Medium",
        55,
        ["aiml-pandas"],
        "major-gridsense",
    ),
    (
        "major_gridsense",
        "GridSense Major Project",
        "Major Project",
        "gridsense-m2-lag-pipeline",
        "GridSense: Leak-Free Lag & Calendar Feature Pipeline",
        "Engineer 24h/168h rolling lags, holiday indicators, and strict time-series validation splits.",
        2,
        "Hard",
        70,
        ["gridsense-m1-eda-ingestion", "aiml-preprocessing"],
        "major-gridsense",
    ),
    (
        "major_gridsense",
        "GridSense Major Project",
        "Major Project",
        "gridsense-m3-forecast-anomaly",
        "GridSense: Demand Forecaster & Anomaly Detection",
        "Train Gradient Boosting demand forecaster (<4% MAPE) and Isolation Forest load-spike detector.",
        3,
        "Hard",
        75,
        ["gridsense-m2-lag-pipeline", "aiml-supervised", "aiml-unsupervised"],
        "major-gridsense",
    ),
    (
        "major_gridsense",
        "GridSense Major Project",
        "Major Project",
        "gridsense-m4-serving-drift",
        "GridSense: FastAPI Inference Serving & Drift Alerts",
        "Expose /predict and /anomalies APIs with PSI drift monitoring and containerized deployment.",
        4,
        "Hard",
        65,
        ["gridsense-m3-forecast-anomaly", "aiml-deployment"],
        "major-gridsense",
    ),
]

BE_HONOURS_CURRICULUM = [
    (
        "honours-research-methods",
        "B.E. Honours: Engineering Research & Technical Writing",
        "Literature review synthesis, reproducible experiment design, and IEEE architecture documentation.",
        1,
        "Medium",
        45,
        [],
    ),
    (
        "honours-distributed-systems",
        "B.E. Honours: Distributed Systems & Fault Tolerance",
        "Consensus basics, replication, consistent hashing, and observability for scalable AI backends.",
        2,
        "Hard",
        65,
        ["honours-research-methods", "gate-os", "gate-cn"],
    ),
    (
        "honours-cyber-physical-grids",
        "B.E. Honours: Smart Grid Cyber-Physical Systems",
        "Telemetry pipelines, SCADA anomaly modeling, and real-time demand forecasting reliability.",
        3,
        "Hard",
        65,
        ["honours-distributed-systems", "aiml-supervised"],
    ),
    (
        "honours-applied-dl-capstone",
        "B.E. Honours: Applied Deep Learning & MLOps Capstone",
        "Transformer architectures, model calibration, inference optimization, and honours defense prep.",
        4,
        "Hard",
        75,
        ["honours-cyber-physical-grids", "aiml-deep-learning"],
    ),
]


def seed_master_curriculum(db: Session) -> None:
    """
    Seeds the persistent MasterCurriculumItem table across all 9 required tracks:
    GATE CS 2027, Python, C, DSA, AI/ML, PrepPilot Major Project, GridSense Major Project,
    36 Mini-Projects, and B.E. Honours courses.
    """
    topics_by_slug = {t.slug: t for t in db.query(Topic).all()}
    paths_by_id = {p.id: p for p in db.query(LearningPath).all()}

    def _upsert(
        *,
        track_slug: str,
        track_title: str,
        category: str,
        topic_slug: str,
        title: str,
        description: str,
        week_number: int,
        order_index: int,
        difficulty: str,
        estimated_minutes: int,
        dependency_slugs: List[str],
        linked_topic_id=None,
        linked_project_slug=None,
    ) -> None:
        item = db.query(MasterCurriculumItem).filter(MasterCurriculumItem.topic_slug == topic_slug).first()
        if item:
            item.week_number = week_number
            if linked_topic_id and not item.linked_topic_id:
                item.linked_topic_id = linked_topic_id
            if not item.dependency_slugs and dependency_slugs:
                item.dependency_slugs = dependency_slugs
            return
        db.add(
            MasterCurriculumItem(
                track_slug=track_slug,
                track_title=track_title,
                category=category,
                topic_slug=topic_slug,
                title=title,
                description=description,
                week_number=week_number,
                order_index=order_index,
                difficulty=difficulty,
                estimated_minutes=estimated_minutes,
                dependency_slugs=dependency_slugs,
                linked_topic_id=linked_topic_id,
                linked_project_slug=linked_project_slug,
                is_active=True,
            )
        )

    # 1-5: Core 55 topics (GATE CS 2027, Python, C, DSA, AI/ML)
    for path_def in PATHS_AND_TOPICS:
        p_cat = path_def["category"]
        track_slug, track_title, category_label = PATH_TO_TRACK[p_cat]
        for idx, (t_slug, t_title, week, diff, mins, _prereqs) in enumerate(path_def["topics"], start=1):
            topic_obj = topics_by_slug.get(t_slug)
            deps = TOPIC_DEPENDENCY_SLUGS.get(t_slug, [])
            _upsert(
                track_slug=track_slug,
                track_title=track_title,
                category=category_label,
                topic_slug=t_slug,
                title=t_title,
                description=topic_obj.introduction if topic_obj and topic_obj.introduction else f"{t_title} in {track_title}",
                week_number=week,
                order_index=idx,
                difficulty=diff,
                estimated_minutes=mins,
                dependency_slugs=deps,
                linked_topic_id=topic_obj.id if topic_obj else None,
            )

    # 6-7: PrepPilot & GridSense Major Projects
    for (
        track_slug,
        track_title,
        category_label,
        slug,
        title,
        desc,
        order_idx,
        diff,
        mins,
        deps,
        proj_slug,
    ) in MAJOR_PROJECT_CURRICULUM:
        _upsert(
            track_slug=track_slug,
            track_title=track_title,
            category=category_label,
            topic_slug=slug,
            title=title,
            description=desc,
            week_number=order_idx,
            order_index=order_idx,
            difficulty=diff,
            estimated_minutes=mins,
            dependency_slugs=deps,
            linked_project_slug=proj_slug,
        )

    # 8: 36 Mini-Projects
    mini_dep_map = {
        "python_mini": ["py-data-structures"],
        "c_mini": ["c-pointers"],
        "aiml_mini": ["aiml-preprocessing"],
    }
    for idx, (slug, title, cat, prob, _concepts, _tools) in enumerate(MINI_PROJECT_BLUEPRINTS, start=1):
        _upsert(
            track_slug="mini_projects",
            track_title="36 Applied Mini-Projects",
            category="Mini Project",
            topic_slug=f"mini-{slug}",
            title=title,
            description=prob,
            week_number=((idx - 1) // 6) + 1,
            order_index=idx,
            difficulty="Medium" if cat != "c_mini" else "Hard",
            estimated_minutes=45,
            dependency_slugs=mini_dep_map.get(cat, []),
            linked_project_slug=slug,
        )

    # 9: B.E. Honours courses
    for idx, (slug, title, desc, order_idx, diff, mins, deps) in enumerate(BE_HONOURS_CURRICULUM, start=1):
        _upsert(
            track_slug="be_honours",
            track_title="B.E. Honours Courses",
            category="B.E. Honours",
            topic_slug=slug,
            title=title,
            description=desc,
            week_number=order_idx,
            order_index=idx,
            difficulty=diff,
            estimated_minutes=mins,
            dependency_slugs=deps,
        )

    db.commit()


def sync_user_project_milestones(db: Session, user_id: int) -> None:
    """Ensures normalized ProjectMilestone rows exist for the user's Major Projects."""
    major_projects = (
        db.query(Project)
        .filter(Project.user_id == user_id, Project.category == "major")
        .all()
    )
    for proj in major_projects:
        milestones = proj.milestones or []
        modules = proj.modules or []
        for idx, m in enumerate(milestones, start=1):
            title = m.get("title", f"Milestone {idx}")
            exists = (
                db.query(ProjectMilestone)
                .filter(
                    ProjectMilestone.user_id == user_id,
                    ProjectMilestone.project_slug == proj.slug,
                    ProjectMilestone.title == title,
                )
                .first()
            )
            if not exists:
                mod_name = modules[min(idx - 1, len(modules) - 1)]["name"] if modules else "Core"
                db.add(
                    ProjectMilestone(
                        user_id=user_id,
                        project_id=proj.id,
                        project_slug=proj.slug,
                        title=title,
                        module_name=mod_name,
                        description=proj.problem_statement,
                        due_label=m.get("due", f"Week {idx}"),
                        status="completed" if m.get("done") else "in_progress" if idx == 1 else "pending",
                        order_index=idx,
                    )
                )
    db.commit()
