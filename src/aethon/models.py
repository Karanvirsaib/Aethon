from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any
from uuid import uuid4


def utc_now() -> str:
    return datetime.now(UTC).isoformat()


class TaskStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    WAITING_APPROVAL = "waiting_approval"
    COMPLETED = "completed"
    FAILED = "failed"


class StepStatus(StrEnum):
    PENDING = "pending"
    WAITING_APPROVAL = "waiting_approval"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass(slots=True)
class TaskStep:
    title: str
    tool: str
    arguments: dict[str, Any] = field(default_factory=dict)
    requires_approval: bool = False
    id: str = field(default_factory=lambda: uuid4().hex)
    status: StepStatus = StepStatus.PENDING
    approved: bool = False
    result: Any = None
    error: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> TaskStep:
        payload = dict(data)
        payload["status"] = StepStatus(payload["status"])
        return cls(**payload)


@dataclass(slots=True)
class Task:
    goal: str
    steps: list[TaskStep]
    id: str = field(default_factory=lambda: uuid4().hex)
    status: TaskStatus = TaskStatus.PENDING
    created_at: str = field(default_factory=utc_now)
    updated_at: str = field(default_factory=utc_now)

    def touch(self) -> None:
        self.updated_at = utc_now()

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Task:
        payload = dict(data)
        payload["status"] = TaskStatus(payload["status"])
        payload["steps"] = [TaskStep.from_dict(step) for step in payload["steps"]]
        return cls(**payload)
