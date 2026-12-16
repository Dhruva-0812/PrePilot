from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine


def _add_column_if_missing(engine: Engine, inspector, table: str, col: str, ddl_type: str) -> None:
    if table not in inspector.get_table_names():
        return
    existing = {c["name"] for c in inspector.get_columns(table)}
    if col not in existing:
        with engine.begin() as conn:
            conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {col} {ddl_type}"))


def run_schema_migrations(engine: Engine) -> None:
    """
    Idempotent schema migration helper for existing SQLite/PostgreSQL databases.
    Adds new columns/indexes to pre-existing tables without deleting user data.
    """
    inspector = inspect(engine)
    tables = set(inspector.get_table_names())

    if "daily_tasks" in tables:
        _add_column_if_missing(engine, inspector, "daily_tasks", "plan_id", "INTEGER")
        _add_column_if_missing(engine, inspector, "daily_tasks", "curriculum_item_id", "INTEGER")
        _add_column_if_missing(engine, inspector, "daily_tasks", "task_key", "VARCHAR(120)")
        existing_indexes = {idx["name"] for idx in inspector.get_indexes("daily_tasks")}
        if "uq_user_date_task_key" not in existing_indexes:
            with engine.begin() as conn:
                conn.execute(
                    text(
                        "CREATE UNIQUE INDEX IF NOT EXISTS uq_user_date_task_key "
                        "ON daily_tasks (user_id, scheduled_date, task_key)"
                    )
                )

    _add_column_if_missing(engine, inspector, "master_curriculum_items", "week_number", "INTEGER DEFAULT 1")
    _add_column_if_missing(engine, inspector, "learning_plans", "week_number", "INTEGER DEFAULT 1")
    _add_column_if_missing(engine, inspector, "learning_plans", "curriculum_week_id", "INTEGER")
    _add_column_if_missing(engine, inspector, "lesson_explanations", "week_number", "INTEGER DEFAULT 1")
    _add_column_if_missing(engine, inspector, "assignments", "week_number", "INTEGER DEFAULT 1")
    _add_column_if_missing(engine, inspector, "assignments", "curriculum_week_id", "INTEGER")
    _add_column_if_missing(engine, inspector, "weekly_dsa_assignments", "week_number", "INTEGER DEFAULT 1")
    _add_column_if_missing(engine, inspector, "weekly_dsa_assignments", "curriculum_week_id", "INTEGER")

    if "curriculum_weeks" in tables:
        existing_cw_idx = {idx["name"] for idx in inspector.get_indexes("curriculum_weeks")}
        if "uq_one_active_week_per_user_course" not in existing_cw_idx:
            with engine.begin() as conn:
                conn.execute(
                    text(
                        "CREATE UNIQUE INDEX IF NOT EXISTS uq_one_active_week_per_user_course "
                        "ON curriculum_weeks (user_id, course_id) "
                        "WHERE status IN ('GENERATING', 'PUBLISHED', 'IN_PROGRESS', 'REVIEW_PENDING')"
                    )
                )
