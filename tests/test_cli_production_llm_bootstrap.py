from __future__ import annotations

import os
import tempfile
import unittest
from io import StringIO
from pathlib import Path

from superinterviewer.__main__ import DEFAULT_WORKSPACE_DIRNAME, main


class CliProductionLlmBootstrapTests(unittest.TestCase):
    def test_main_when_env_is_missing_fails_before_workspace_or_session_creation(self) -> None:
        # Given
        original_cwd = Path.cwd()
        with tempfile.TemporaryDirectory() as tmpdir:
            os.chdir(tmpdir)
            try:
                output = StringIO()

                # When
                exit_code = main([], input_stream=StringIO("/exit\n"), output_stream=output)

                # Then
                self.assertNotEqual(0, exit_code)
                self.assertIn(".env", output.getvalue())
                self.assertFalse((Path(tmpdir) / DEFAULT_WORKSPACE_DIRNAME).exists())
            finally:
                os.chdir(original_cwd)

    def test_main_when_env_is_valid_prints_redacted_bootstrap_summary(self) -> None:
        # Given
        original_cwd = Path.cwd()
        with tempfile.TemporaryDirectory() as tmpdir:
            os.chdir(tmpdir)
            try:
                Path(".env").write_text(
                    "\n".join(
                        (
                            "SUPERINTERVIEWER_PROVIDER=openai_compatible",
                            "SUPERINTERVIEWER_MODEL=test-model",
                            "SUPERINTERVIEWER_BASE_URL=https://llm.example/v1",
                            "SUPERINTERVIEWER_API_KEY=sk-secret",
                        )
                    ),
                    encoding="utf-8",
                )
                output = StringIO()

                # When
                exit_code = main([], input_stream=StringIO("/exit\n"), output_stream=output)

                # Then
                rendered = output.getvalue()
                self.assertEqual(0, exit_code)
                self.assertIn("Provider: openai_compatible", rendered)
                self.assertIn("Base URL: https://llm.example/v1", rendered)
                self.assertNotIn("sk-secret", rendered)
            finally:
                os.chdir(original_cwd)


if __name__ == "__main__":
    unittest.main()
