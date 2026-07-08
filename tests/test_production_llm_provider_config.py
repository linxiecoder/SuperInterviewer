from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from typing import Final

from superinterviewer.agents.model_provider import agent_harness_for, reviewer_harness_for
from superinterviewer.agents.harness import (
    ConflictAgentRealHarness,
    EvaluatorAgentRealHarness,
    PlannerAgentRealHarness,
    ReportAgentRealHarness,
    ReviewerAgentRealHarness,
    StoryAgentRealHarness,
    WriterAgentRealHarness,
)
from superinterviewer.agents.provider_config import (
    ProviderConfigError,
    load_provider_config,
    load_test_provider_config,
    llm_integration_enabled,
)


ROOT: Final = Path(__file__).resolve().parents[1]


class ProductionLlmProviderConfigTests(unittest.TestCase):
    def test_load_provider_config_when_env_file_is_missing_fails_without_key_leak(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            env_file = Path(tmpdir) / ".env"

            # When / Then
            with self.assertRaises(ProviderConfigError) as raised:
                load_provider_config(env_file)
            self.assertIn(".env", str(raised.exception))
            self.assertNotIn("sk-secret", str(raised.exception))

    def test_load_provider_config_when_three_providers_are_configured_parses_explicit_keys(self) -> None:
        for provider in ("openai", "deepseek", "openai_compatible"):
            with self.subTest(provider=provider), tempfile.TemporaryDirectory() as tmpdir:
                # Given
                env_file = Path(tmpdir) / ".env"
                env_file.write_text(
                    "\n".join(
                        (
                            f"SUPERINTERVIEWER_PROVIDER={provider}",
                            "SUPERINTERVIEWER_MODEL=gpt-test",
                            "SUPERINTERVIEWER_BASE_URL=https://llm.example/v1",
                            "SUPERINTERVIEWER_API_KEY=sk-secret",
                        )
                    ),
                    encoding="utf-8",
                )

                # When
                config = load_provider_config(env_file)

                # Then
                self.assertEqual(provider, config.provider.value)
                self.assertEqual("gpt-test", config.model)
                self.assertEqual("https://llm.example/v1", config.base_url)
                self.assertEqual("sk-***", config.redacted_api_key)

    def test_load_provider_config_when_only_legacy_openai_key_exists_fails_closed(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            env_file = Path(tmpdir) / ".env"
            env_file.write_text("OPENAI_API_KEY=sk-secret\n", encoding="utf-8")

            # When / Then
            with self.assertRaises(ProviderConfigError) as raised:
                load_provider_config(env_file)
            self.assertIn("SUPERINTERVIEWER_PROVIDER", str(raised.exception))
            self.assertNotIn("sk-secret", str(raised.exception))

    def test_load_provider_config_accepts_utf8_bom_from_windows_editors(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            env_file = Path(tmpdir) / ".env"
            env_file.write_text(
                "\ufeff"
                + "\n".join(
                    (
                        "SUPERINTERVIEWER_PROVIDER=openai_compatible",
                        "SUPERINTERVIEWER_MODEL=test-model",
                        "SUPERINTERVIEWER_BASE_URL=https://llm.example/v1",
                        "SUPERINTERVIEWER_API_KEY=sk-secret",
                    )
                ),
                encoding="utf-8",
            )

            # When
            config = load_provider_config(env_file)

            # Then
            self.assertEqual("openai_compatible", config.provider.value)
            self.assertEqual("test-model", config.model)

    def test_load_test_provider_config_uses_env_test_and_explicit_integration_flag(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            env_file = Path(tmpdir) / ".env.test"
            env_file.write_text(
                "\n".join(
                    (
                        "SUPERINTERVIEWER_TEST_PROVIDER=openai_compatible",
                        "SUPERINTERVIEWER_TEST_MODEL=test-model",
                        "SUPERINTERVIEWER_TEST_BASE_URL=https://test-llm.example/v1",
                        "SUPERINTERVIEWER_TEST_API_KEY=sk-test",
                        "SUPERINTERVIEWER_RUN_LLM_INTEGRATION=1",
                    )
                ),
                encoding="utf-8",
            )

            # When
            config = load_test_provider_config(env_file)

            # Then
            self.assertEqual("openai_compatible", config.provider.value)
            self.assertTrue(llm_integration_enabled(env_file))

    def test_agent_provider_routes_every_agent_to_real_harness_when_config_is_explicit(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            env_file = Path(tmpdir) / ".env"
            env_file.write_text(
                "\n".join(
                    (
                        "SUPERINTERVIEWER_PROVIDER=deepseek",
                        "SUPERINTERVIEWER_MODEL=deepseek-chat",
                        "SUPERINTERVIEWER_BASE_URL=https://api.deepseek.com/v1",
                        "SUPERINTERVIEWER_API_KEY=sk-secret",
                    )
                ),
                encoding="utf-8",
            )
            config = load_provider_config(env_file)

            # When / Then
            self.assertIsInstance(agent_harness_for("PlannerAgent", config), PlannerAgentRealHarness)
            self.assertIsInstance(agent_harness_for("WriterAgent", config), WriterAgentRealHarness)
            self.assertIsInstance(agent_harness_for("EvaluatorAgent", config), EvaluatorAgentRealHarness)
            self.assertIsInstance(agent_harness_for("ConflictAgent", config), ConflictAgentRealHarness)
            self.assertIsInstance(agent_harness_for("ReportAgent", config), ReportAgentRealHarness)
            self.assertIsInstance(agent_harness_for("StoryAgent", config), StoryAgentRealHarness)
            self.assertIsInstance(reviewer_harness_for(config), ReviewerAgentRealHarness)

    def test_production_provider_boundary_has_no_fake_fallback_or_legacy_keys(self) -> None:
        # Given
        checked_paths = tuple((ROOT / "superinterviewer").rglob("*.py"))
        forbidden = (
            "FakeAgentHarness",
            "ReviewerAgentFakeHarness",
            "FakeRuntime",
            "fake_runtime",
            "reviewer_json",
            "from tests.support",
            "tests.support",
            "superinterviewer.cli.fake_runtime",
            "superinterviewer.agents.reviewer_json",
            "SUPERINTERVIEWER_AGENT_PROVIDER",
            "OPENAI_API_KEY",
        )

        # When / Then
        for path in checked_paths:
            source = path.read_text(encoding="utf-8")
            for token in forbidden:
                with self.subTest(path=path.name, token=token):
                    self.assertNotIn(token, source)


if __name__ == "__main__":
    unittest.main()
