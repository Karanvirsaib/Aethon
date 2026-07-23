import tempfile
import unittest
from pathlib import Path

from aethon.models import StepStatus, Task, TaskStatus, TaskStep
from aethon.planner import ChecklistPlanner
from aethon.runner import TaskRunner
from aethon.store import JsonTaskStore
from aethon.tools import ToolRegistry, UnknownToolError


class TaskSystemTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.store = JsonTaskStore(
            Path(self.temporary_directory.name) / "tasks.json"
        )
        tools = ToolRegistry()
        tools.register("capture", lambda value: value.upper())
        self.runner = TaskRunner(self.store, tools)

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def test_runner_completes_registered_steps(self) -> None:
        task = Task(
            goal="Process text",
            steps=[TaskStep("Uppercase", "capture", {"value": "aethon"})],
        )

        result = self.runner.run(task)

        self.assertIs(result.status, TaskStatus.COMPLETED)
        self.assertEqual(result.steps[0].result, "AETHON")
        self.assertIs(self.store.get(task.id).status, TaskStatus.COMPLETED)

    def test_runner_pauses_until_step_is_approved(self) -> None:
        task = Task(
            goal="Sensitive action",
            steps=[
                TaskStep(
                    "Publish",
                    "capture",
                    {"value": "approved"},
                    requires_approval=True,
                )
            ],
        )

        waiting = self.runner.run(task)
        self.assertIs(waiting.status, TaskStatus.WAITING_APPROVAL)
        self.assertIs(
            waiting.steps[0].status,
            StepStatus.WAITING_APPROVAL,
        )

        self.runner.approve(waiting, waiting.steps[0].id)
        completed = self.runner.run(self.store.get(task.id))
        self.assertIs(completed.status, TaskStatus.COMPLETED)
        self.assertEqual(completed.steps[0].result, "APPROVED")

    def test_runner_records_unknown_tool_failure(self) -> None:
        task = Task(
            goal="Fail safely",
            steps=[TaskStep("No tool", "missing")],
        )

        result = self.runner.run(task)

        self.assertIs(result.status, TaskStatus.FAILED)
        self.assertIn("UnknownToolError", result.steps[0].error)

    def test_registry_rejects_unregistered_tools(self) -> None:
        registry = ToolRegistry()

        with self.assertRaisesRegex(UnknownToolError, "shell"):
            registry.execute("shell", {})

    def test_planner_marks_risky_language_for_approval(self) -> None:
        steps = ChecklistPlanner().plan(
            "Summarize notes; delete old notes"
        )

        self.assertEqual(len(steps), 2)
        self.assertFalse(steps[0].requires_approval)
        self.assertTrue(steps[1].requires_approval)


if __name__ == "__main__":
    unittest.main()
