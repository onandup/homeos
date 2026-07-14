from __future__ import annotations

from datetime import UTC, datetime

from fastapi.testclient import TestClient


def test_household_crud_and_morning_brief_flow(client: TestClient) -> None:
    household_response = client.post(
        "/households",
        json={"name": "Garcia Family", "timezone": "America/New_York"},
    )
    assert household_response.status_code == 201
    household = household_response.json()
    household_id = household["id"]

    member_response = client.post(
        f"/households/{household_id}/members",
        json={
            "name": "Elena Garcia",
            "role": "adult",
            "preferences": {"brief_style": "concise"},
        },
    )
    assert member_response.status_code == 201
    member_id = member_response.json()["id"]

    event_response = client.post(
        f"/households/{household_id}/calendar-events",
        json={
            "member_id": member_id,
            "title": "Dentist visit",
            "start_time": datetime(2026, 7, 15, 13, 0, tzinfo=UTC).isoformat(),
            "end_time": datetime(2026, 7, 15, 14, 0, tzinfo=UTC).isoformat(),
            "location": "Main Street Dental",
            "source": "medical_calendar",
        },
    )
    assert event_response.status_code == 201

    task_response = client.post(
        f"/households/{household_id}/tasks",
        json={
            "assignee_id": member_id,
            "title": "Sign camp forms",
            "due_at": datetime(2026, 7, 15, 22, 0, tzinfo=UTC).isoformat(),
            "priority": "high",
            "status": "open",
        },
    )
    assert task_response.status_code == 201

    brief_response = client.post(
        f"/households/{household_id}/morning-briefs/generate",
        params={"brief_date": "2026-07-15"},
    )
    assert brief_response.status_code == 201
    brief = brief_response.json()

    assert brief["brief_date"] == "2026-07-15"
    assert (
        brief["content"]["schedule"][0]["summary"]
        == "Elena Garcia: Dentist visit at Main Street Dental"
    )
    assert brief["content"]["needs_attention"][0]["summary"] == "Task due today: Sign camp forms"
    assert (
        brief["content"]["needs_attention"][1]["summary"] == "High-priority task: Sign camp forms"
    )

    latest_response = client.get(f"/households/{household_id}/morning-briefs/latest")
    assert latest_response.status_code == 200
    assert latest_response.json()["id"] == brief["id"]
