from __future__ import annotations

import unittest
from pathlib import Path
from typing import Final

from tests.test_skill_contract import (
    BUILT_IN_SKILL_IDS,
    CONTRACTS_DIR,
    FIXTURES_DIR,
    REVIEWER_OUTPUT_TYPES,
    JsonValue,
    load_json,
    require_object,
    require_sequence,
    require_string,
    require_string_list,
)


EXPECTED_FIXTURE_FILES: Final = {
    "coverage_plan_v1.json",
    "question_generation_v1.json",
    "backend_feedback_v1.json",
    "fact_conflict_v1.json",
    "report_generation_v1.json",
    "story_card_v1.json",
    "review_contract_v1.json",
}
INVALID_FIXTURE_FILES: Final = {
    "_invalid_missing_reviewer_requirement.json",
    "_invalid_unknown_skill_id.json",
}


def load_fixture(path: Path) -> JsonValue:
    return load_json(path)


class SkillContractFixtureTests(unittest.TestCase):
    def test_builtin_skill_contract_fixtures_when_loaded(self) -> None:
        # Given
        schema = require_object(self, load_json(CONTRACTS_DIR / "skill_contract.schema.json"), "skill_contract.schema")

        # When
        fixture_files = {path.name for path in FIXTURES_DIR.glob("*.json") if not path.name.startswith("_invalid_")}
        fixtures = [require_object(self, load_fixture(FIXTURES_DIR / f"{skill_id}.json"), skill_id) for skill_id in BUILT_IN_SKILL_IDS]

        # Then
        self.assertEqual(EXPECTED_FIXTURE_FILES, fixture_files)
        self.assertEqual(BUILT_IN_SKILL_IDS, require_string_list(self, schema["x-built-in-skill-contracts"], "built-ins"))
        self.assertEqual(BUILT_IN_SKILL_IDS, [fixture["skill_id"] for fixture in fixtures])
        for fixture in fixtures:
            self.assertEqual("skill_contract.v1", fixture["version"])
            self.assertIn("PLACEHOLDER_ONLY", require_string(self, fixture["prompt_template"], "prompt_template"))
            reviewer_rows = require_sequence(self, fixture["reviewer_requirement"], "reviewer_requirement")
            output_types = [
                require_object(self, row, "reviewer row")["output_type"]
                for row in reviewer_rows
            ]
            self.assertEqual(REVIEWER_OUTPUT_TYPES, output_types)

    def test_invalid_skill_contract_fixtures_when_loaded(self) -> None:
        # Given
        fixture_files = {path.name for path in FIXTURES_DIR.glob("_invalid_*.json")}

        # When
        missing_reviewer = require_object(
            self,
            load_fixture(FIXTURES_DIR / "_invalid_missing_reviewer_requirement.json"),
            "missing reviewer fixture",
        )
        unknown_skill = require_object(
            self,
            load_fixture(FIXTURES_DIR / "_invalid_unknown_skill_id.json"),
            "unknown skill fixture",
        )

        # Then
        self.assertEqual(INVALID_FIXTURE_FILES, fixture_files)
        self.assertEqual("reviewer_requirement is required", missing_reviewer["expected_error"])
        self.assertEqual("skill_id is not a built-in SkillContract", unknown_skill["expected_error"])


if __name__ == "__main__":
    unittest.main()
