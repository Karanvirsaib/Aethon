from __future__ import annotations

from collections.abc import Callable
from typing import Any

Tool = Callable[..., Any]


class UnknownToolError(LookupError):
    pass


class ToolRegistry:
    """Allow agents to call only tools explicitly registered by the host."""

    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, name: str, tool: Tool) -> None:
        if not name.strip():
            raise ValueError("Tool names cannot be empty.")
        if name in self._tools:
            raise ValueError(f"Tool already registered: {name}")
        self._tools[name] = tool

    def execute(self, name: str, arguments: dict[str, Any]) -> Any:
        try:
            tool = self._tools[name]
        except KeyError as exc:
            raise UnknownToolError(f"Tool is not registered: {name}") from exc
        return tool(**arguments)

    @property
    def names(self) -> tuple[str, ...]:
        return tuple(sorted(self._tools))


def create_default_registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register("report", lambda message: message)
    return registry
