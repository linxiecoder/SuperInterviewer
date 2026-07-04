from __future__ import annotations

import json
import subprocess
import sys
import unittest

from tests.test_skill_contract import BUILT_IN_SKILL_IDS, CONTRACTS_DIR, ROOT, require_object, require_sequence, require_string


class SkillContractValidationEntrypointTests(unittest.TestCase):
    def test_validate_entrypoint_when_run_against_skill_contract_fixtures(self) -> None:
        # Given
        script = CONTRACTS_DIR / "validate.py"

        # When
        result = subprocess.run(
            [sys.executable, str(script)],
            cwd=ROOT,
            capture_output=True,
            check=False,
            text=True,
        )

        # Then
        self.assertEqual(0, result.returncode, msg=f"stdout={result.stdout}\nstderr={result.stderr}")
        report = require_object(self, json.loads(result.stdout), "validation report")
        self.assertEqual(True, report["ok"])
        rows = require_sequence(self, report["results"], "results")
        actual_by_fixture = {
            require_string(self, require_object(self, row, "row")["fixture"], "fixture"): require_string(
                self, require_object(self, row, "row")["actual"], "actual"
            )
            for row in rows
        }
        for skill_id in BUILT_IN_SKILL_IDS:
            self.assertEqual("accepted", actual_by_fixture[f"skill_contract/{skill_id}.json"])
        self.assertEqual("rejected", actual_by_fixture["skill_contract/_invalid_missing_reviewer_requirement.json"])
        self.assertEqual("rejected", actual_by_fixture["skill_contract/_invalid_unknown_skill_id.json"])


if __name__ == "__main__":
    unittest.main()
