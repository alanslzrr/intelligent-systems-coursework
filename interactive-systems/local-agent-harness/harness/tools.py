"""What the agent knows about a tool, and the check of a call before it runs."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

JSON_TYPES = {
    "string": str, "integer": int, "number": (int, float), "boolean": bool, "object": dict, "array": list,
}


class ToolError(Exception):
    """A problem that the model can understand and correct. Its text goes back to the model."""


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    run: Callable[..., str]
    properties: dict[str, dict] = field(default_factory=dict)
    changes_state: bool = False
    # Returns a question when this particular call would destroy something, or None.
    needs_approval: Callable[..., str | None] = lambda **_: None

    @property
    def schema(self) -> dict:
        """Definition in the format that the chat template of the model expects."""
        parameters = {"type": "object", "properties": self.properties, "required": list(self.properties)}
        return {
            "type": "function",
            "function": {"name": self.name, "description": self.description, "parameters": parameters},
        }

    def check(self, arguments: dict) -> None:
        """Reject missing, unknown or badly typed arguments, with every problem in one message."""
        problems = [f"missing argument '{name}'" for name in self.properties if name not in arguments]
        for name, value in arguments.items():
            if name not in self.properties:
                problems.append(f"unknown argument '{name}'")
                continue
            kind = self.properties[name]["type"]
            # In Python a bool is also an int, but in JSON it is not.
            if not isinstance(value, JSON_TYPES[kind]) or (isinstance(value, bool) and kind != "boolean"):
                problems.append(f"argument '{name}' must be a {kind}")
        if problems:
            raise ToolError(f"{self.name}: " + "; ".join(problems))
