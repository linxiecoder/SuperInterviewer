from __future__ import annotations

import json
from pathlib import Path
from typing import Final

from superinterviewer.contracts.skill_contract_validate import JsonObject, JsonValue, SKILL_CONTRACT_FIELDS
from superinterviewer.skills.errors import (
    SkillContractIncompleteError,
    SkillNotFoundError,
    SkillVersionMismatchError,
)


# 6-1 defaults to the local fake registry; real skill content stories must pass registry_dir explicitly.
DEFAULT_REGISTRY_DIR: Final = Path(__file__).resolve().parent / "fixtures" / "registry"
DEFAULT_SKILL_CONTRACT_VERSION: Final = "skill_contract.v1"


class SkillLoader:
    def __init__(
        self,
        registry_dir: Path | str = DEFAULT_REGISTRY_DIR,
        expected_version: str = DEFAULT_SKILL_CONTRACT_VERSION,
    ) -> None:
        self._registry_dir = Path(registry_dir)
        self._expected_version = expected_version

    def load(self, skill_id: str) -> JsonObject:
        matches = [contract for contract in self._contracts() if contract.get("skill_id") == skill_id]
        if not matches:
            raise SkillNotFoundError(skill_id)
        if len(matches) > 1:
            raise SkillContractIncompleteError(skill_id, ("duplicate skill_id",))

        contract = matches[0]
        missing_fields = _missing_fields(contract)
        if missing_fields:
            raise SkillContractIncompleteError(skill_id, missing_fields)
        version = _string(contract.get("version"))
        if version != self._expected_version:
            raise SkillVersionMismatchError(skill_id, self._expected_version, version)
        return contract

    def _contracts(self) -> list[JsonObject]:
        contracts: list[JsonObject] = []
        for path in sorted(self._registry_dir.glob("*.json")):
            contract = _as_object(_load_json(path))
            if contract is not None:
                contracts.append(contract)
        return contracts


def _load_json(path: Path) -> JsonValue:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _as_object(value: JsonValue) -> JsonObject | None:
    match value:  # noqa: MATCH_OK - JSON boundary parser intentionally accepts non-object values.
        case dict() as data:
            return data
        case _:
            return None


def _string(value: JsonValue | None) -> str | None:
    match value:  # noqa: MATCH_OK - JSON boundary parser intentionally accepts non-string values.
        case str() as text:
            return text
        case _:
            return None


def _missing_fields(contract: JsonObject) -> tuple[str, ...]:
    return tuple(sorted(field for field in SKILL_CONTRACT_FIELDS if field not in contract))
