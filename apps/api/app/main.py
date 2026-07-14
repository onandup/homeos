from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import UTC, date, datetime
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import Select, desc, select
from sqlalchemy.orm import Session, selectinload

from app import models, schemas
from app.briefing import generate_brief_for_date, local_date_for_timezone
from app.db import Base, engine, get_db
from app.seed import seed_sample_data

Base.metadata.create_all(bind=engine)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    with Session(engine) as session:
        seed_sample_data(session)
    yield


app = FastAPI(title="HomeOS API", version="0.1.0", lifespan=lifespan)
DbSession = Annotated[Session, Depends(get_db)]


def _household_query(household_id: int) -> Select[tuple[models.Household]]:
    return (
        select(models.Household)
        .where(models.Household.id == household_id)
        .options(selectinload(models.Household.members))
    )


def _get_household(session: Session, household_id: int) -> models.Household:
    household = session.scalar(_household_query(household_id))
    if household is None:
        raise HTTPException(status_code=404, detail="Household not found")
    return household


def _get_member(session: Session, household_id: int, member_id: int) -> models.Member:
    statement = select(models.Member).where(
        models.Member.id == member_id,
        models.Member.household_id == household_id,
    )
    member = session.scalar(statement)
    if member is None:
        raise HTTPException(status_code=400, detail="Member does not belong to household")
    return member


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/households", response_model=schemas.HouseholdRead, status_code=201)
def create_household(payload: schemas.HouseholdCreate, db: DbSession) -> models.Household:
    household = models.Household(name=payload.name, timezone=payload.timezone)
    db.add(household)
    db.commit()
    db.refresh(household)
    return household


@app.get("/households/{household_id}", response_model=schemas.HouseholdRead)
def read_household(household_id: int, db: DbSession) -> models.Household:
    return _get_household(db, household_id)


@app.post("/households/{household_id}/members", response_model=schemas.MemberRead, status_code=201)
def add_member(household_id: int, payload: schemas.MemberCreate, db: DbSession) -> models.Member:
    _get_household(db, household_id)
    member = models.Member(household_id=household_id, **payload.model_dump())
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


@app.get("/households/{household_id}/members", response_model=list[schemas.MemberRead])
def list_members(household_id: int, db: DbSession) -> list[models.Member]:
    _get_household(db, household_id)
    statement = select(models.Member).where(models.Member.household_id == household_id)
    return list(db.scalars(statement))


@app.post(
    "/households/{household_id}/calendar-events",
    response_model=schemas.CalendarEventRead,
    status_code=201,
)
def add_calendar_event(
    household_id: int, payload: schemas.CalendarEventCreate, db: DbSession
) -> models.CalendarEvent:
    _get_household(db, household_id)
    _get_member(db, household_id, payload.member_id)
    event = models.CalendarEvent(household_id=household_id, **payload.model_dump())
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


@app.get(
    "/households/{household_id}/calendar-events",
    response_model=list[schemas.CalendarEventRead],
)
def list_calendar_events(household_id: int, db: DbSession) -> list[models.CalendarEvent]:
    _get_household(db, household_id)
    statement = (
        select(models.CalendarEvent)
        .where(models.CalendarEvent.household_id == household_id)
        .order_by(models.CalendarEvent.start_time.asc())
    )
    return list(db.scalars(statement))


@app.post("/households/{household_id}/tasks", response_model=schemas.TaskRead, status_code=201)
def add_task(household_id: int, payload: schemas.TaskCreate, db: DbSession) -> models.Task:
    _get_household(db, household_id)
    if payload.assignee_id is not None:
        _get_member(db, household_id, payload.assignee_id)
    task = models.Task(household_id=household_id, **payload.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@app.get("/households/{household_id}/tasks", response_model=list[schemas.TaskRead])
def list_tasks(household_id: int, db: DbSession) -> list[models.Task]:
    _get_household(db, household_id)
    statement = select(models.Task).where(models.Task.household_id == household_id)
    return list(db.scalars(statement))


@app.post(
    "/households/{household_id}/morning-briefs/generate",
    response_model=schemas.MorningBriefRead,
    status_code=201,
)
def generate_morning_brief(
    household_id: int,
    db: DbSession,
    brief_date: Annotated[date | None, Query()] = None,
) -> models.MorningBrief:
    household = _get_household(db, household_id)
    requested_date = brief_date or local_date_for_timezone(datetime.now(UTC), household.timezone)
    run = models.AgentRun(household_id=household_id, status="running", started_at=datetime.now(UTC))
    db.add(run)
    db.flush()

    result = generate_brief_for_date(db, household, requested_date)
    brief = models.MorningBrief(
        household_id=household_id,
        brief_date=result.brief_date,
        content=result.content,
        generated_at=datetime.now(UTC),
    )
    db.add(brief)
    run.status = "completed"
    run.completed_at = datetime.now(UTC)
    db.commit()
    db.refresh(brief)
    return brief


@app.get(
    "/households/{household_id}/morning-briefs/latest",
    response_model=schemas.MorningBriefRead,
)
def latest_morning_brief(household_id: int, db: DbSession) -> models.MorningBrief:
    _get_household(db, household_id)
    statement = (
        select(models.MorningBrief)
        .where(models.MorningBrief.household_id == household_id)
        .order_by(desc(models.MorningBrief.generated_at))
    )
    brief = db.scalars(statement).first()
    if brief is None:
        raise HTTPException(status_code=404, detail="Morning brief not found")
    return brief
