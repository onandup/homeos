from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app import models


def seed_sample_data(session: Session) -> None:
    existing = session.query(models.Household).filter_by(name="Patel Family").first()
    if existing is not None:
        return

    household = models.Household(name="Patel Family", timezone="America/Los_Angeles")
    session.add(household)
    session.flush()

    members = [
        models.Member(
            household_id=household.id,
            name="Maya Patel",
            role="adult",
            preferences={"brief_style": "concise"},
        ),
        models.Member(
            household_id=household.id,
            name="Arjun Patel",
            role="adult",
            preferences={"brief_style": "detailed"},
        ),
        models.Member(
            household_id=household.id,
            name="Riya Patel",
            role="child",
            preferences={"school_pickup": "soccer_field"},
        ),
        models.Member(
            household_id=household.id,
            name="Noah Patel",
            role="child",
            preferences={"school_pickup": "main_gate"},
        ),
    ]
    session.add_all(members)
    session.flush()

    member_ids = {member.name: member.id for member in members}

    events = [
        models.CalendarEvent(
            household_id=household.id,
            member_id=member_ids["Maya Patel"],
            title="Product review",
            start_time=datetime(2026, 7, 15, 16, 0, tzinfo=UTC),
            end_time=datetime(2026, 7, 15, 17, 0, tzinfo=UTC),
            location="Downtown Office",
            source="work_calendar",
        ),
        models.CalendarEvent(
            household_id=household.id,
            member_id=member_ids["Maya Patel"],
            title="Design sync",
            start_time=datetime(2026, 7, 15, 16, 30, tzinfo=UTC),
            end_time=datetime(2026, 7, 15, 17, 30, tzinfo=UTC),
            location="Zoom",
            source="work_calendar",
        ),
        models.CalendarEvent(
            household_id=household.id,
            member_id=member_ids["Arjun Patel"],
            title="Quarterly planning",
            start_time=datetime(2026, 7, 15, 18, 0, tzinfo=UTC),
            end_time=datetime(2026, 7, 15, 19, 0, tzinfo=UTC),
            location="HQ Boardroom",
            source="work_calendar",
        ),
        models.CalendarEvent(
            household_id=household.id,
            member_id=member_ids["Riya Patel"],
            title="Pediatric appointment",
            start_time=datetime(2026, 7, 15, 22, 0, tzinfo=UTC),
            end_time=datetime(2026, 7, 15, 23, 0, tzinfo=UTC),
            location="Bay Health Clinic",
            source="medical_calendar",
        ),
        models.CalendarEvent(
            household_id=household.id,
            member_id=member_ids["Noah Patel"],
            title="Summer coding camp",
            start_time=datetime(2026, 7, 15, 17, 0, tzinfo=UTC),
            end_time=datetime(2026, 7, 15, 20, 0, tzinfo=UTC),
            location="Roosevelt Middle School",
            source="school_calendar",
        ),
        models.CalendarEvent(
            household_id=household.id,
            member_id=member_ids["Riya Patel"],
            title="School assembly",
            start_time=datetime(2026, 7, 15, 15, 0, tzinfo=UTC),
            end_time=datetime(2026, 7, 15, 16, 0, tzinfo=UTC),
            location="Lincoln Elementary",
            source="school_calendar",
        ),
        models.CalendarEvent(
            household_id=household.id,
            member_id=member_ids["Riya Patel"],
            title="Soccer practice",
            start_time=datetime(2026, 7, 16, 1, 30, tzinfo=UTC),
            end_time=datetime(2026, 7, 16, 3, 0, tzinfo=UTC),
            location="West Field",
            source="school_calendar",
        ),
    ]
    session.add_all(events)

    tasks = [
        models.Task(
            household_id=household.id,
            assignee_id=member_ids["Arjun Patel"],
            title="Pay pediatric invoice",
            due_at=datetime(2026, 7, 14, 20, 0, tzinfo=UTC),
            priority="high",
            status="open",
        ),
        models.Task(
            household_id=household.id,
            assignee_id=member_ids["Maya Patel"],
            title="Pack soccer gear",
            due_at=datetime(2026, 7, 15, 23, 0, tzinfo=UTC),
            priority="medium",
            status="open",
        ),
        models.Task(
            household_id=household.id,
            assignee_id=member_ids["Riya Patel"],
            title="Finish reading log",
            due_at=datetime(2026, 7, 15, 18, 0, tzinfo=UTC),
            priority="low",
            status="open",
        ),
        models.Task(
            household_id=household.id,
            assignee_id=member_ids["Noah Patel"],
            title="Return library books",
            due_at=datetime(2026, 7, 16, 1, 0, tzinfo=UTC),
            priority="high",
            status="open",
        ),
        models.Task(
            household_id=household.id,
            assignee_id=member_ids["Maya Patel"],
            title="Review camp waiver",
            due_at=None,
            priority="medium",
            status="in_progress",
        ),
    ]
    session.add_all(tasks)
    session.commit()
