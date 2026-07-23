from __future__ import annotations

import argparse
from pathlib import Path

from .models import Task
from .planner import ChecklistPlanner
from .runner import TaskRunner
from .store import JsonTaskStore
from .tools import create_default_registry


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="aethon")
    parser.add_argument(
        "--store",
        type=Path,
        default=Path(".aethon/tasks.json"),
        help="Path to the local task database.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    create = commands.add_parser("create", help="Create a task.")
    create.add_argument("goal")

    commands.add_parser("list", help="List tasks.")

    run = commands.add_parser("run", help="Run or resume a task.")
    run.add_argument("task_id")

    approve = commands.add_parser("approve", help="Approve a waiting step.")
    approve.add_argument("task_id")
    approve.add_argument("step_id")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    store = JsonTaskStore(args.store)
    runner = TaskRunner(store, create_default_registry())

    if args.command == "create":
        task = Task(goal=args.goal, steps=ChecklistPlanner().plan(args.goal))
        store.save(task)
        print_task(task)
    elif args.command == "list":
        for task in store.list():
            print(f"{task.id}  {task.status.value:18}  {task.goal}")
    elif args.command == "run":
        print_task(runner.run(store.get(args.task_id)))
    elif args.command == "approve":
        task = runner.approve(store.get(args.task_id), args.step_id)
        print_task(task)
    return 0


def print_task(task: Task) -> None:
    print(f"Task {task.id}: {task.goal}")
    print(f"Status: {task.status.value}")
    for step in task.steps:
        approval = " [approval required]" if step.requires_approval else ""
        print(f"- {step.id} {step.status.value}: {step.title}{approval}")


if __name__ == "__main__":
    raise SystemExit(main())
