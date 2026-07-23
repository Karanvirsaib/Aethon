from __future__ import annotations

from .models import StepStatus, Task, TaskStatus
from .store import JsonTaskStore
from .tools import ToolRegistry


class TaskRunner:
    def __init__(self, store: JsonTaskStore, tools: ToolRegistry) -> None:
        self.store = store
        self.tools = tools

    def run(self, task: Task) -> Task:
        task.status = TaskStatus.RUNNING
        self._save(task)

        for step in task.steps:
            if step.status is StepStatus.COMPLETED:
                continue
            if step.requires_approval and not step.approved:
                step.status = StepStatus.WAITING_APPROVAL
                task.status = TaskStatus.WAITING_APPROVAL
                self._save(task)
                return task

            try:
                step.result = self.tools.execute(step.tool, step.arguments)
                step.status = StepStatus.COMPLETED
                step.error = None
            except Exception as exc:
                step.status = StepStatus.FAILED
                step.error = f"{type(exc).__name__}: {exc}"
                task.status = TaskStatus.FAILED
                self._save(task)
                return task
            self._save(task)

        task.status = TaskStatus.COMPLETED
        self._save(task)
        return task

    def approve(self, task: Task, step_id: str) -> Task:
        for step in task.steps:
            if step.id == step_id:
                if not step.requires_approval:
                    raise ValueError("This step does not require approval.")
                step.approved = True
                step.status = StepStatus.PENDING
                task.status = TaskStatus.PENDING
                self._save(task)
                return task
        raise LookupError(f"Step not found: {step_id}")

    def _save(self, task: Task) -> None:
        task.touch()
        self.store.save(task)
