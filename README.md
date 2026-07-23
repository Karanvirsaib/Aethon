# Aethon

Aethon is a local-first, JARVIS-inspired AI assistant project.

It is designed to become a calm, capable, always-available assistant that can:

- answer questions conversationally;
- help write and explain code;
- control supported desktop apps and workflows;
- plan and coordinate multi-step tasks; and
- keep data and memory local whenever possible.

## Starter repository contents

This starter repo includes:

- a project vision and usage overview;
- a step-by-step build plan;
- a layered architecture outline;
- safety and privacy guidance; and
- task-agent expectations.

## Recommended next steps

1. Set up the local model runtime.
2. Build the chat core.
3. Add memory.
4. Add safe code assistance.
5. Add app control tools.
6. Add task planning and agent execution.
7. Add reusable workflow skills.

## Agent/task system MVP

The first implementation includes a local task store, a conservative checklist
planner, an allowlisted tool registry, sequential task execution, approval
checkpoints, failure recording, and a command-line interface.

```powershell
python -m pip install -e .
aethon create "Summarize project notes; publish the summary"
aethon list
aethon run <task-id>
aethon approve <task-id> <step-id>
aethon run <task-id>
```

Steps containing risky action words pause for explicit approval. The default
tool registry cannot execute shell commands or control applications; those
capabilities must be deliberately registered by the host application.

## Repository structure

```text
Aethon/
├── README.md
├── ARCHITECTURE.md
├── SAFETY.md
├── TASK_AGENTS.md
├── pyproject.toml
├── src/
│   └── aethon/
├── tests/
└── docs/
    └── BUILD_PLAN.md
```
