from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ToolRegistrationError(Exception):
    tool_name: str
    errors: tuple[str, ...]

    def __str__(self) -> str:
        return f"{self.tool_name} registration failed: {', '.join(self.errors)}"


@dataclass(frozen=True, slots=True)
class NativeToolError(Exception):
    reason: str

    def __str__(self) -> str:
        return self.reason
