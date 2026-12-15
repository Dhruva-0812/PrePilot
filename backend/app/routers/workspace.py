from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.workspace import Assignment, CalendarEvent, Notification, Project
from app.schemas.all_schemas import (
    AssignmentCreate,
    AssignmentOut,
    AssignmentUpdate,
    CalendarEventCreate,
    CalendarEventOut,
    CalendarEventUpdate,
    NotificationOut,
    ProjectOut,
    ProjectUpdate,
)

router = APIRouter(prefix="/api", tags=["workspace"])


# ---------- Assignments ----------
@router.get("/assignments", response_model=List[AssignmentOut])
def list_assignments(
    status: Optional[str] = None,
    subject: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(Assignment).filter(Assignment.user_id == current_user.id)
    if status:
        q = q.filter(Assignment.status == status)
    if subject:
        q = q.filter(Assignment.subject == subject)
    return q.order_by(Assignment.due_date.asc(), Assignment.id.desc()).all()


@router.post("/assignments", response_model=AssignmentOut)
def create_assignment(
    payload: AssignmentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = Assignment(user_id=current_user.id, **payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.patch("/assignments/{assignment_id}", response_model=AssignmentOut)
def update_assignment(
    assignment_id: int,
    payload: AssignmentUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = (
        db.query(Assignment)
        .filter(Assignment.id == assignment_id, Assignment.user_id == current_user.id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Assignment not found.")

    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(item, k, v)
    if payload.status in ("submitted", "completed") and not item.submitted_at:
        item.submitted_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(item)
    return item


@router.delete("/assignments/{assignment_id}")
def delete_assignment(
    assignment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = (
        db.query(Assignment)
        .filter(Assignment.id == assignment_id, Assignment.user_id == current_user.id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Assignment not found.")
    db.delete(item)
    db.commit()
    return {"deleted": True}


# ---------- Projects ----------
@router.get("/projects", response_model=List[ProjectOut])
def list_projects(
    category: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(Project).filter(Project.user_id == current_user.id)
    if category:
        q = q.filter(Project.category == category)
    return q.order_by(Project.id.asc()).all()


@router.get("/projects/{slug}", response_model=ProjectOut)
def get_project(
    slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    proj = db.query(Project).filter(Project.slug == slug, Project.user_id == current_user.id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found.")
    return proj


@router.patch("/projects/{project_id}", response_model=ProjectOut)
def update_project(
    project_id: int,
    payload: ProjectUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    proj = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found.")

    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(proj, k, v)

    # Recompute completion percentage automatically if tasks were updated without explicit completion_percent
    if "tasks" in data and "completion_percent" not in data and proj.tasks:
        done_count = sum(1 for t in proj.tasks if t.get("done"))
        proj.completion_percent = int((done_count / len(proj.tasks)) * 100)
        if proj.completion_percent == 100:
            proj.status = "completed"
        elif proj.completion_percent > 0 and proj.status == "not_started":
            proj.status = "in_progress"

    db.commit()
    db.refresh(proj)
    return proj


# ---------- Calendar ----------
@router.get("/calendar", response_model=List[CalendarEventOut])
def list_calendar_events(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(CalendarEvent)
        .filter(CalendarEvent.user_id == current_user.id)
        .order_by(CalendarEvent.date.asc(), CalendarEvent.start_time.asc())
        .all()
    )


@router.post("/calendar", response_model=CalendarEventOut)
def create_calendar_event(
    payload: CalendarEventCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ev = CalendarEvent(user_id=current_user.id, **payload.model_dump())
    db.add(ev)
    db.commit()
    db.refresh(ev)
    return ev


@router.patch("/calendar/{event_id}", response_model=CalendarEventOut)
def update_calendar_event(
    event_id: int,
    payload: CalendarEventUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ev = (
        db.query(CalendarEvent)
        .filter(CalendarEvent.id == event_id, CalendarEvent.user_id == current_user.id)
        .first()
    )
    if not ev:
        raise HTTPException(status_code=404, detail="Calendar event not found.")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(ev, k, v)
    db.commit()
    db.refresh(ev)
    return ev


@router.delete("/calendar/{event_id}")
def delete_calendar_event(
    event_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ev = (
        db.query(CalendarEvent)
        .filter(CalendarEvent.id == event_id, CalendarEvent.user_id == current_user.id)
        .first()
    )
    if not ev:
        raise HTTPException(status_code=404, detail="Calendar event not found.")
    db.delete(ev)
    db.commit()
    return {"deleted": True}


# ---------- Notifications ----------
@router.get("/notifications", response_model=List[NotificationOut])
def list_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(Notification)
        .filter(Notification.user_id == current_user.id)
        .order_by(Notification.created_at.desc())
        .limit(20)
        .all()
    )


@router.post("/notifications/read-all")
def mark_all_notifications_read(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    db.query(Notification).filter(Notification.user_id == current_user.id, Notification.is_read == False).update(
        {"is_read": True}
    )
    db.commit()
    return {"ok": True}
