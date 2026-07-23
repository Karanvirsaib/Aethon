from __future__ import annotations

import re
from typing import Protocol

from .models import TaskStep


class Planner(Protocol):
    def plan(self, goal: str) -> list[TaskStep]: ...


class ChecklistPlanner:
    """Create a conservative plan without invoking an external model."""

    _approval_words = re.compile(
        r"\b(delete|remove|overwrite|send|publish|purchase|install|execute|run)\b",
        re.IGNORECASE,
    )

    def plan(self, goal: str) -> list[TaskStep]:
        items = [
            item.strip(" -\t")
            for item in re.split(r"(?:\r?\n|;)+", goal)
            if item.strip(" -\t")
        ]
        if not items:
            raise ValueError("A task goal cannot be empty.")

        return [
            TaskStep(
                title=item,
                tool="report",
                arguments={"message": item},
                requires_approval=bool(self._approval_words.search(item)),
            )
            for item in items
        ]
