from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from typing import Any, cast
from zoneinfo import ZoneInfo

from sqlalchemy import Select, select
from sqlalchemy.orm import Session, selectinload

from app import models


@dataclass(frozen=True)
class BriefResult:
    brief_date: date
    content: dict[str, Any]


def _to_local(dt: datetime, timezone: str) -> datetime:
    return dt.astimezone(ZoneInfo(timezone))


def _json_ready(value: object) -> Any:
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, list):
        return [_json_ready(item) for item in value]
    if isinstance(value, dict):
        return {key: _json_ready(item) for key, item in value.items()}
    return value


def _local_day_window(target_date: date, timezone: str) -> tuple[datetime, datetime]:
    tz = ZoneInfo(timezone)
    start_local = datetime.combine(target_date, time.min, tzinfo=tz)
    end_local = start_local + timedelta(days=1)
    return start_local.astimezone(UTC), end_local.astimezone(UTC)


def _event_query(
    household_id: int, start_utc: datetime, end_utc: datetime
) -> Select[tuple[models.CalendarEvent]]:
    return (
        select(models.CalendarEvent)
        .where(models.CalendarEvent.household_id == household_id)
        .where(models.CalendarEvent.start_time < end_utc)
        .where(models.CalendarEvent.end_time > start_utc)
    )


def _task_query(household_id: int) -> Select[tuple[models.Task]]:
    return (
        select(models.Task)
        .where(models.Task.household_id == household_id)
        .options(selectinload(models.Task.assignee))
    )


def local_date_for_timezone(moment: datetime, timezone: str) -> date:
    return moment.astimezone(ZoneInfo(timezone)).date()


def generate_brief_for_date(
    session: Session, household: models.Household, requested_date: date
) -> BriefResult:
    start_utc, end_utc = _local_day_window(requested_date, household.timezone)

    events = list(session.scalars(_event_query(household.id, start_utc, end_utc)))
    tasks = list(session.scalars(_task_query(household.id)))
    members = {member.id: member for member in household.members}

    ordered_events = sorted(
        events, key=lambda event: _to_local(event.start_time, household.timezone)
    )

    schedule: list[dict[str, Any]] = []
    all_refs: list[dict[str, Any]] = []

    for event in ordered_events:
        local_start = _to_local(event.start_time, household.timezone)
        local_end = _to_local(event.end_time, household.timezone)
        member_name = members[event.member_id].name
        summary = f"{member_name}: {event.title}"
        if event.location:
            summary = f"{summary} at {event.location}"
        source_refs = [{"kind": "calendar_event", "id": event.id}]
        schedule.append(
            {
                "summary": summary,
                "start_time": local_start,
                "end_time": local_end,
                "member_id": event.member_id,
                "source_refs": source_refs,
            }
        )
        all_refs.extend(source_refs)

    conflicts: list[dict[str, Any]] = []
    events_by_member: dict[int, list[models.CalendarEvent]] = {}
    for event in ordered_events:
        events_by_member.setdefault(event.member_id, []).append(event)

    for member_id, member_events in events_by_member.items():
        for index in range(len(member_events) - 1):
            current = member_events[index]
            following = member_events[index + 1]
            if current.end_time > following.start_time:
                source_refs = [
                    {"kind": "calendar_event", "id": current.id},
                    {"kind": "calendar_event", "id": following.id},
                ]
                conflicts.append(
                    {
                        "summary": (
                            f"{members[member_id].name} has overlapping events: "
                            f"{current.title} and {following.title}"
                        ),
                        "member_id": member_id,
                        "source_refs": source_refs,
                    }
                )
                all_refs.extend(source_refs)

    needs_attention: list[dict[str, Any]] = []
    suggested_actions: list[dict[str, Any]] = []

    for task in tasks:
        if task.status == "done":
            continue

        due_local = _to_local(task.due_at, household.timezone) if task.due_at else None
        is_overdue = due_local is not None and due_local.date() < requested_date
        due_today = due_local is not None and due_local.date() == requested_date
        is_high_priority = task.priority == "high"

        if not (is_overdue or due_today or is_high_priority):
            continue

        source_refs = [{"kind": "task", "id": task.id}]
        assignee_name = task.assignee.name if task.assignee is not None else "Household"
        if is_overdue:
            needs_attention.append(
                {
                    "summary": f"Overdue task: {task.title}",
                    "reason": (
                        f"{assignee_name} has a task past due as of {requested_date.isoformat()}"
                    ),
                    "source_refs": source_refs,
                }
            )
            suggested_actions.append(
                {
                    "summary": f"Reschedule or complete overdue task: {task.title}",
                    "rationale": "The task is already overdue and should be handled today.",
                    "source_refs": source_refs,
                }
            )
        elif due_today:
            needs_attention.append(
                {
                    "summary": f"Task due today: {task.title}",
                    "reason": f"{assignee_name} has a task due on {requested_date.isoformat()}",
                    "source_refs": source_refs,
                }
            )
            suggested_actions.append(
                {
                    "summary": f"Block time for task due today: {task.title}",
                    "rationale": (
                        "The task is due today and should be scheduled around existing events."
                    ),
                    "source_refs": source_refs,
                }
            )

        if is_high_priority:
            needs_attention.append(
                {
                    "summary": f"High-priority task: {task.title}",
                    "reason": "This task is marked high priority.",
                    "source_refs": source_refs,
                }
            )
            suggested_actions.append(
                {
                    "summary": f"Confirm ownership for high-priority task: {task.title}",
                    "rationale": (
                        "High-priority work should be explicitly owned before the day fills up."
                    ),
                    "source_refs": source_refs,
                }
            )

        all_refs.extend(source_refs)

    for conflict in conflicts:
        member_id = cast(int, conflict["member_id"])
        suggested_actions.append(
            {
                "summary": f"Resolve conflict for {members[member_id].name}",
                "rationale": "Two scheduled events overlap and require a decision or reschedule.",
                "source_refs": conflict["source_refs"],
            }
        )

    unique_refs: list[dict[str, Any]] = []
    seen: set[tuple[str, int]] = set()
    for ref in all_refs:
        key = (str(ref["kind"]), cast(int, ref["id"]))
        if key not in seen:
            seen.add(key)
            unique_refs.append(ref)

    content = _json_ready(
        {
            "date": requested_date,
            "schedule": schedule,
            "conflicts": conflicts,
            "needs_attention": needs_attention,
            "suggested_actions": suggested_actions,
            "source_references": unique_refs,
        }
    )
    return BriefResult(brief_date=requested_date, content=cast(dict[str, Any], content))
