from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SkillNotFoundError(Exception):
    skill_id: str

    def __str__(self) -> str:
        return f"SkillContract not found: {self.skill_id}"


@dataclass(frozen=True, slots=True)
class SkillVersionMismatchError(Exception):
    skill_id: str
    expected_version: str
    actual_version: str | None

    def __str__(self) -> str:
        return f"{self.skill_id} version mismatch: expected {self.expected_version}, got {self.actual_version}"


@dataclass(frozen=True, slots=True)
class SkillContractIncompleteError(Exception):
    skill_id: str
    missing_fields: tuple[str, ...]

    def __str__(self) -> str:
        return f"{self.skill_id} missing required fields: {', '.join(self.missing_fields)}"
