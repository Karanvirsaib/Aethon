from __future__ import annotations

import json
import os
from pathlib import Path

from .models import Task


class TaskNotFoundError(LookupError):
    pass


class JsonTaskStore:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def _read(self) -> dict[str, dict]:
        if not self.path.exists():
            return {}
        with self.path.open("r", encoding="utf-8") as handle:
            return json.load(handle)

    def _write(self, tasks: dict[str, dict]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(f"{self.path.suffix}.tmp")
        with temporary.open("w", encoding="utf-8") as handle:
            json.dump(tasks, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
        os.replace(temporary, self.path)

    def save(self, task: Task) -> None:
        tasks = self._read()
        tasks[task.id] = task.to_dict()
        self._write(tasks)

    def get(self, task_id: str) -> Task:
        try:
            payload = self._read()[task_id]
        except KeyError as exc:
            raise TaskNotFoundError(f"Task not found: {task_id}") from exc
        return Task.from_dict(payload)

    def list(self) -> list[Task]:
        return [
            Task.from_dict(payload)
            for payload in sorted(
                self._read().values(),
                key=lambda item: item["created_at"],
                reverse=True,
            )
        ]
