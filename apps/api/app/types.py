from __future__ import annotations

from typing import Literal

type MemberRole = Literal["adult", "child"]
type TaskPriority = Literal["low", "medium", "high"]
type TaskStatus = Literal["open", "in_progress", "done"]
type AgentRunStatus = Literal["running", "completed", "failed"]
