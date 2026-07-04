from __future__ import annotations

import ast
import shutil
import tempfile
import unittest
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from superinterviewer.agents.fake_harness import FakeAgentHarness
from superinterviewer.skills.enforcement import SkillContractEnforcer
from superinterviewer.skills.errors import (
    SkillContractIncompleteError,
    SkillNotFoundError,
    SkillVersionMismatchError,
)
from superinterviewer.skills.loader import SkillLoader
from tests.test_skill_contract import JsonObject, load_json, require_object, require_string


ROOT: Final = Path(__file__).resolve().parents[1]
SKILLS_DIR: Final = ROOT / "superinterviewer" / "skills"
REGISTRY_DIR: Final = SKILLS_DIR / "fixtures" / "registry"
SKILL_LOADER_FIXTURES: Final = SKILLS_DIR / "fixtures" / "skill_loader"


@dataclass(slots=True)  # noqa: MUTABLE_OK
class Task:
    """Mutable test double required by the existing fake harness protocol."""

    task_id: str
    session_id: str
    agent_id: str
    skill_id: str
    output_type: str
    context_pack_id: str
    retry_count: int


def _fixture_object(name: str) -> JsonObject:
    return require_object(unittest.TestCase(), load_json(SKILL_LOADER_FIXTURES / name), name)


def _registry_with(fixture_name: str) -> Path:
    temp = tempfile.TemporaryDirectory()
    registry_dir = Path(temp.name)
    shutil.copy(SKILL_LOADER_FIXTURES / fixture_name, registry_dir / fixture_name)
    _TEMP_REGISTRIES.append(temp)
    return registry_dir


_TEMP_REGISTRIES: list[tempfile.TemporaryDirectory[str]] = []


class SkillLoaderTests(unittest.TestCase):
    def tearDown(self) -> None:
        while _TEMP_REGISTRIES:
            _TEMP_REGISTRIES.pop().cleanup()

    def test_load_skill_contract_when_registered_returns_contract(self) -> None:
        # Given
        loader = SkillLoader(REGISTRY_DIR)

        # When
        contract = loader.load("fixture_skill_v1")

        # Then
        self.assertEqual("fixture_skill_v1", contract["skill_id"])
        self.assertEqual("skill_contract.v1", contract["version"])
        self.assertIn("PLACEHOLDER_ONLY", require_string(self, contract["prompt_template"], "prompt_template"))

    def test_load_skill_contract_when_skill_missing_raises_not_found(self) -> None:
        # Given
        loader = SkillLoader(REGISTRY_DIR)

        # When / Then
        with self.assertRaises(SkillNotFoundError):
            loader.load("missing_skill_v1")

    def test_load_skill_contract_when_version_mismatches_raises_config_error(self) -> None:
        # Given
        loader = SkillLoader(_registry_with("version_mismatch.json"), expected_version="skill_contract.v1")

        # When / Then
        with self.assertRaises(SkillVersionMismatchError):
            loader.load("fixture_skill_v1")

    def test_load_skill_contract_when_required_field_missing_raises_config_error(self) -> None:
        # Given
        loader = SkillLoader(_registry_with("missing_required_field.json"))

        # When / Then
        with self.assertRaises(SkillContractIncompleteError):
            loader.load("fixture_skill_v1")

    def test_load_skill_contract_when_skill_id_is_duplicated_raises_config_error(self) -> None:
        # Given
        temp = tempfile.TemporaryDirectory()
        registry_dir = Path(temp.name)
        _TEMP_REGISTRIES.append(temp)
        shutil.copy(REGISTRY_DIR / "fixture_skill_v1.json", registry_dir / "a.json")
        shutil.copy(REGISTRY_DIR / "fixture_skill_v1.json", registry_dir / "b.json")
        loader = SkillLoader(registry_dir)

        # When / Then
        with self.assertRaises(SkillContractIncompleteError):
            loader.load("fixture_skill_v1")


class SkillContractEnforcerTests(unittest.TestCase):
    def test_check_allowed_agent_when_agent_is_not_authorized_rejects_task(self) -> None:
        # Given
        fixture = _fixture_object("disallowed_agent.json")
        task = _task_from(require_object(self, fixture["task"], "task"))
        contract = require_object(self, fixture["contract"], "contract")

        # When
        result = SkillContractEnforcer.check_allowed_agent(task, contract)

        # Then
        self.assertFalse(result.allowed)
        self.assertEqual("agent_not_allowed", result.reason)

    def test_check_output_schema_when_content_mismatches_returns_retryable_error(self) -> None:
        # Given
        fixture = _fixture_object("output_schema_mismatch.json")
        draft = require_object(self, fixture["draft"], "draft")
        contract = require_object(self, fixture["contract"], "contract")

        # When
        result = SkillContractEnforcer.check_output_schema(draft, contract)

        # Then
        self.assertFalse(result.allowed)
        self.assertEqual("output_schema_mismatch", result.reason)
        self.assertEqual("retryable_error", result.signal)

    def test_fake_agent_output_when_loaded_contract_matches_schema_is_allowed(self) -> None:
        # Given
        task = Task(
            task_id="task_001",
            session_id="session_001",
            agent_id="PlannerAgent",
            skill_id="fixture_skill_v1",
            output_type="coverage_plan",
            context_pack_id="context_001",
            retry_count=0,
        )
        contract = SkillLoader(REGISTRY_DIR).load(task.skill_id)

        # When
        allowed_agent = SkillContractEnforcer.check_allowed_agent(task, contract)
        draft = FakeAgentHarness().run(task, {"context_pack_id": task.context_pack_id}, contract)
        output_schema = SkillContractEnforcer.check_output_schema(draft, contract)

        # Then
        self.assertTrue(allowed_agent.allowed)
        self.assertTrue(output_schema.allowed)


class SkillImportBoundaryTests(unittest.TestCase):
    def test_skill_modules_do_not_import_runtime_storage_or_tools_implementations(self) -> None:
        # Given
        forbidden_roots = {"superinterviewer.runtime", "superinterviewer.storage", "superinterviewer.tools"}
        python_files = [path for path in SKILLS_DIR.glob("*.py") if path.name != "__init__.py"]

        # When
        imported_modules: list[str] = []
        for path in python_files:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in ast.walk(tree):
                match node:  # noqa: MATCH_OK - AST sweep intentionally ignores unrelated node kinds.
                    case ast.Import(names=names):
                        imported_modules.extend(alias.name for alias in names)
                    case ast.ImportFrom(module=str() as module):
                        imported_modules.append(module)
                    case _:
                        continue

        # Then
        self.assertEqual(
            [],
            [module for module in imported_modules if any(module.startswith(root) for root in forbidden_roots)],
        )


def _task_from(data: JsonObject) -> Task:
    return Task(
        task_id=require_string(unittest.TestCase(), data["task_id"], "task_id"),
        session_id=require_string(unittest.TestCase(), data["session_id"], "session_id"),
        agent_id=require_string(unittest.TestCase(), data["agent_id"], "agent_id"),
        skill_id=require_string(unittest.TestCase(), data["skill_id"], "skill_id"),
        output_type=require_string(unittest.TestCase(), data["output_type"], "output_type"),
        context_pack_id=require_string(unittest.TestCase(), data["context_pack_id"], "context_pack_id"),
        retry_count=0,
    )


if __name__ == "__main__":
    unittest.main()
