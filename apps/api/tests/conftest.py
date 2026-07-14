from __future__ import annotations

from collections.abc import Generator
from datetime import UTC, datetime

import pytest
from app.db import Base, get_db
from app.main import app
from app.models import CalendarEvent, Household, Member, Task
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool


@pytest.fixture
def session() -> Generator[Session, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(session: Session) -> Generator[TestClient, None, None]:
    def override_get_db() -> Generator[Session, None, None]:
        yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def sample_household(session: Session) -> Household:
    household = Household(name="Patel Family", timezone="America/Los_Angeles")
    session.add(household)
    session.flush()

    members = [
        Member(
            household_id=household.id,
            name="Maya Patel",
            role="adult",
            preferences={"brief_style": "concise"},
        ),
        Member(
            household_id=household.id,
            name="Arjun Patel",
            role="adult",
            preferences={"brief_style": "detailed"},
        ),
        Member(
            household_id=household.id,
            name="Riya Patel",
            role="child",
            preferences={"school_pickup": "soccer_field"},
        ),
        Member(
            household_id=household.id,
            name="Noah Patel",
            role="child",
            preferences={"school_pickup": "main_gate"},
        ),
    ]
    session.add_all(members)
    session.flush()

    member_ids = {member.name: member.id for member in members}

    session.add_all(
        [
            CalendarEvent(
                household_id=household.id,
                member_id=member_ids["Riya Patel"],
                title="School assembly",
                start_time=datetime(2026, 7, 15, 15, 0, tzinfo=UTC),
                end_time=datetime(2026, 7, 15, 16, 0, tzinfo=UTC),
                location="Lincoln Elementary",
                source="school_calendar",
            ),
            CalendarEvent(
                household_id=household.id,
                member_id=member_ids["Maya Patel"],
                title="Product review",
                start_time=datetime(2026, 7, 15, 16, 0, tzinfo=UTC),
                end_time=datetime(2026, 7, 15, 17, 0, tzinfo=UTC),
                location="Downtown Office",
                source="work_calendar",
            ),
            CalendarEvent(
                household_id=household.id,
                member_id=member_ids["Maya Patel"],
                title="Design sync",
                start_time=datetime(2026, 7, 15, 16, 30, tzinfo=UTC),
                end_time=datetime(2026, 7, 15, 17, 30, tzinfo=UTC),
                location="Zoom",
                source="work_calendar",
            ),
            CalendarEvent(
                household_id=household.id,
                member_id=member_ids["Noah Patel"],
                title="Summer coding camp",
                start_time=datetime(2026, 7, 15, 17, 0, tzinfo=UTC),
                end_time=datetime(2026, 7, 15, 20, 0, tzinfo=UTC),
                location="Roosevelt Middle School",
                source="school_calendar",
            ),
            CalendarEvent(
                household_id=household.id,
                member_id=member_ids["Arjun Patel"],
                title="Quarterly planning",
                start_time=datetime(2026, 7, 15, 18, 0, tzinfo=UTC),
                end_time=datetime(2026, 7, 15, 19, 0, tzinfo=UTC),
                location="HQ Boardroom",
                source="work_calendar",
            ),
            CalendarEvent(
                household_id=household.id,
                member_id=member_ids["Riya Patel"],
                title="Pediatric appointment",
                start_time=datetime(2026, 7, 15, 22, 0, tzinfo=UTC),
                end_time=datetime(2026, 7, 15, 23, 0, tzinfo=UTC),
                location="Bay Health Clinic",
                source="medical_calendar",
            ),
            CalendarEvent(
                household_id=household.id,
                member_id=member_ids["Riya Patel"],
                title="Soccer practice",
                start_time=datetime(2026, 7, 16, 1, 30, tzinfo=UTC),
                end_time=datetime(2026, 7, 16, 3, 0, tzinfo=UTC),
                location="West Field",
                source="school_calendar",
            ),
        ]
    )
    session.add_all(
        [
            Task(
                household_id=household.id,
                assignee_id=member_ids["Arjun Patel"],
                title="Pay pediatric invoice",
                due_at=datetime(2026, 7, 14, 20, 0, tzinfo=UTC),
                priority="high",
                status="open",
            ),
            Task(
                household_id=household.id,
                assignee_id=member_ids["Maya Patel"],
                title="Pack soccer gear",
                due_at=datetime(2026, 7, 15, 23, 0, tzinfo=UTC),
                priority="medium",
                status="open",
            ),
            Task(
                household_id=household.id,
                assignee_id=member_ids["Riya Patel"],
                title="Finish reading log",
                due_at=datetime(2026, 7, 15, 18, 0, tzinfo=UTC),
                priority="low",
                status="open",
            ),
            Task(
                household_id=household.id,
                assignee_id=member_ids["Noah Patel"],
                title="Return library books",
                due_at=datetime(2026, 7, 16, 1, 0, tzinfo=UTC),
                priority="high",
                status="open",
            ),
        ]
    )
    session.commit()
    session.refresh(household)
    return household
