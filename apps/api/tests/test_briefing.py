from __future__ import annotations

from datetime import UTC, date, datetime
from typing import cast

from app.briefing import generate_brief_for_date
from app.models import CalendarEvent, Household, Member
from sqlalchemy.orm import Session


def test_correct_local_date_handling(session: Session, sample_household: Household) -> None:
    session.add(
        CalendarEvent(
            household_id=sample_household.id,
            member_id=sample_household.members[0].id,
            title="Late-night deployment",
            start_time=datetime(2026, 7, 16, 8, 30, tzinfo=UTC),
            end_time=datetime(2026, 7, 16, 9, 0, tzinfo=UTC),
            location="Zoom",
            source="work_calendar",
        )
    )
    session.commit()

    result = generate_brief_for_date(session, sample_household, date(2026, 7, 15))

    schedule_titles = [item["summary"] for item in result.content["schedule"]]

    assert any("Soccer practice" in title for title in schedule_titles)
    assert all("Late-night deployment" not in title for title in schedule_titles)


def test_event_ordering(session: Session, sample_household: Household) -> None:
    result = generate_brief_for_date(session, sample_household, date(2026, 7, 15))

    starts = [item["start_time"] for item in result.content["schedule"]]

    assert starts == sorted(starts)
    assert result.content["schedule"][0]["summary"].startswith("Riya Patel: School assembly")


def test_conflict_detection(session: Session, sample_household: Household) -> None:
    result = generate_brief_for_date(session, sample_household, date(2026, 7, 15))

    conflicts = result.content["conflicts"]

    assert len(conflicts) == 1
    assert "Maya Patel has overlapping events" in conflicts[0]["summary"]
    assert conflicts[0]["source_refs"] == [
        {"kind": "calendar_event", "id": 2},
        {"kind": "calendar_event", "id": 3},
    ]


def test_overdue_and_high_priority_task_detection(
    session: Session, sample_household: Household
) -> None:
    result = generate_brief_for_date(session, sample_household, date(2026, 7, 15))

    attention_summaries = [item["summary"] for item in result.content["needs_attention"]]

    assert "Overdue task: Pay pediatric invoice" in attention_summaries
    assert "High-priority task: Pay pediatric invoice" in attention_summaries
    assert "High-priority task: Return library books" in attention_summaries


def test_source_references_cover_every_fact(session: Session, sample_household: Household) -> None:
    result = generate_brief_for_date(session, sample_household, date(2026, 7, 15))

    top_level_refs = {(ref["kind"], ref["id"]) for ref in result.content["source_references"]}

    for section in cast(
        tuple[str, ...], ("schedule", "conflicts", "needs_attention", "suggested_actions")
    ):
        for item in result.content[section]:
            item_refs = {(ref["kind"], ref["id"]) for ref in item["source_refs"]}
            assert item_refs
            assert item_refs.issubset(top_level_refs)


def test_empty_schedule(session: Session) -> None:
    household = Household(name="Quiet Home", timezone="America/Los_Angeles")
    session.add(household)
    session.commit()
    session.refresh(household)

    result = generate_brief_for_date(session, household, date(2026, 7, 15))

    assert result.content["schedule"] == []
    assert result.content["conflicts"] == []
    assert result.content["needs_attention"] == []
    assert result.content["suggested_actions"] == []
    assert result.content["source_references"] == []


def test_households_in_different_time_zones(session: Session) -> None:
    household = Household(name="Singh Family", timezone="Asia/Kolkata")
    session.add(household)
    session.flush()
    member = Member(
        household_id=household.id,
        name="Asha Singh",
        role="adult",
        preferences={},
    )
    session.add(member)
    session.flush()
    session.add(
        CalendarEvent(
            household_id=household.id,
            member_id=member.id,
            title="Breakfast meeting",
            start_time=datetime(2026, 7, 14, 23, 30, tzinfo=UTC),
            end_time=datetime(2026, 7, 15, 0, 30, tzinfo=UTC),
            location="BKC",
            source="work_calendar",
        )
    )
    session.commit()
    session.refresh(household)

    result = generate_brief_for_date(session, household, date(2026, 7, 15))

    assert len(result.content["schedule"]) == 1
    assert result.content["schedule"][0]["start_time"].startswith("2026-07-15T05:00:00+05:30")
