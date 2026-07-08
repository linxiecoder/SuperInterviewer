from __future__ import annotations

import json
from pathlib import Path
from typing import Final, Protocol, TypeAlias, assert_never

from superinterviewer.contracts.skill_contract_validate import JsonObject
from superinterviewer.skills.loader import SkillLoader


SkillContract: TypeAlias = JsonObject
SKILL_CONTENT_DIR: Final = Path(__file__).resolve().parents[1] / "skills" / "fixtures" / "skill_content"


class SkillContractLoader(Protocol):
    def load(self, skill_id: str) -> SkillContract: ...


class _ContractJsonSkillLoader(SkillLoader):
    def __init__(self, contract_path: Path) -> None:
        super().__init__(contract_path.parent)
        self._contract_path = contract_path

    def _contracts(self) -> list[JsonObject]:
        with self._contract_path.open("r", encoding="utf-8") as handle:
            value = json.load(handle)
        match value:
            case dict() as data:
                return [data]
            case None | bool() | int() | float() | str() | list():
                return []
            case unreachable:
                assert_never(unreachable)


class AuthoritativeSkillContractLoader:
    def __init__(self, skill_content_dir: Path = SKILL_CONTENT_DIR) -> None:
        self._skill_content_dir = skill_content_dir

    def load(self, skill_id: str) -> SkillContract:
        return _ContractJsonSkillLoader(self._skill_content_dir / skill_id / "contract.json").load(skill_id)
