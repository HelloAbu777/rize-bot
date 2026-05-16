"""Tool registry for Gemini function calling."""

import logging
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class Tool:
    name: str
    description: str
    parameters: dict  # JSON schema-like
    fn: Callable[..., Awaitable[Any]]
    required: list[str]


class ToolRegistry:
    def __init__(self):
        self._tools: dict[str, Tool] = {}

    def register(
        self,
        name: str,
        description: str,
        parameters: dict,
        fn: Callable[..., Awaitable[Any]],
        required: list[str] | None = None,
    ) -> None:
        if name in self._tools:
            raise ValueError(f"Tool already registered: {name}")
        self._tools[name] = Tool(
            name=name,
            description=description,
            parameters=parameters,
            fn=fn,
            required=required or [],
        )

    def names(self) -> list[str]:
        return list(self._tools.keys())

    def get(self, name: str) -> Tool | None:
        return self._tools.get(name)

    def to_gemini_declarations(self) -> list[dict]:
        """Convert to Gemini function declarations format."""
        return [
            {
                "name": t.name,
                "description": t.description,
                "parameters": {
                    "type": "object",
                    "properties": t.parameters,
                    "required": t.required,
                },
            }
            for t in self._tools.values()
        ]

    async def execute(self, name: str, args: dict, **context) -> Any:
        tool = self.get(name)
        if tool is None:
            raise KeyError(f"Unknown tool: {name}")
        logger.info("Executing tool %s with args=%s", name, args)
        return await tool.fn(**{**context, **args})
