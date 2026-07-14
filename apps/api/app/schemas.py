from __future__ import annotations

from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.types import AgentRunStatus, MemberRole, TaskPriority, TaskStatus


class HouseholdCreate(BaseModel):
    name: str
    timezone: str

    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, value: str) -> str:
        from zoneinfo import ZoneInfo

        ZoneInfo(value)
        return value


class HouseholdRead(HouseholdCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class MemberCreate(BaseModel):
    name: str
    role: MemberRole
    preferences: dict[str, Any] = Field(default_factory=dict)


class MemberRead(MemberCreate):
    id: int
    household_id: int

    model_config = ConfigDict(from_attributes=True)


class CalendarEventCreate(BaseModel):
    member_id: int
    title: str
    start_time: datetime
    end_time: datetime
    location: str | None = None
    source: str

    @field_validator("start_time", "end_time")
    @classmethod
    def validate_aware_datetimes(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            msg = "Timezone-aware datetimes are required"
            raise ValueError(msg)
        return value

    @model_validator(mode="after")
    def validate_window(self) -> CalendarEventCreate:
        if self.end_time <= self.start_time:
            msg = "end_time must be after start_time"
            raise ValueError(msg)
        return self


class CalendarEventRead(CalendarEventCreate):
    id: int
    household_id: int

    model_config = ConfigDict(from_attributes=True)


class TaskCreate(BaseModel):
    assignee_id: int | None = None
    title: str
    due_at: datetime | None = None
    priority: TaskPriority
    status: TaskStatus

    @field_validator("due_at")
    @classmethod
    def validate_due_at(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.tzinfo is None:
            msg = "Timezone-aware datetimes are required"
            raise ValueError(msg)
        return value


class TaskRead(TaskCreate):
    id: int
    household_id: int

    model_config = ConfigDict(from_attributes=True)


class BriefSourceReference(BaseModel):
    kind: str
    id: int


class BriefScheduleItem(BaseModel):
    summary: str
    start_time: datetime
    end_time: datetime
    member_id: int
    source_refs: list[BriefSourceReference]


class BriefConflictItem(BaseModel):
    summary: str
    member_id: int
    source_refs: list[BriefSourceReference]


class BriefAttentionItem(BaseModel):
    summary: str
    reason: str
    source_refs: list[BriefSourceReference]


class BriefActionItem(BaseModel):
    summary: str
    rationale: str
    source_refs: list[BriefSourceReference]


class MorningBriefContent(BaseModel):
    date: date
    schedule: list[BriefScheduleItem]
    conflicts: list[BriefConflictItem]
    needs_attention: list[BriefAttentionItem]
    suggested_actions: list[BriefActionItem]
    source_references: list[BriefSourceReference]


class MorningBriefRead(BaseModel):
    id: int
    household_id: int
    brief_date: date
    content: MorningBriefContent
    generated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AgentRunRead(BaseModel):
    id: int
    household_id: int
    status: AgentRunStatus
    started_at: datetime
    completed_at: datetime | None

    model_config = ConfigDict(from_attributes=True)
