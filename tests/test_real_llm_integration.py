from __future__ import annotations

import unittest
from typing import Final

from superinterviewer.agents.provider_config import (
    TEST_ENV,
    llm_integration_enabled,
    load_test_provider_config,
)
from superinterviewer.agents.sdk_runner import OpenAIAgentsSdkRunner, SdkRunRequest


SKIP_REASON: Final = "set SUPERINTERVIEWER_RUN_LLM_INTEGRATION=1 in .env.test to run real LLM integration"


@unittest.skipUnless(llm_integration_enabled(TEST_ENV), SKIP_REASON)
class RealLlmIntegrationTests(unittest.TestCase):
    def test_runner_when_flag_enabled_returns_minimal_structured_output(self) -> None:
        # Given
        config = load_test_provider_config(TEST_ENV)
        expected_provider = config.provider.value
        request = SdkRunRequest(
            agent_name="SuperInterviewerIntegrationSmoke",
            prompt=(
                "Return a structured output object. Its content field must contain exactly "
                '{"integration_status":"ok","configured_provider":"'
                f"{expected_provider}"
                '"}. Do not add extra keys.'
            ),
            output_schema={
                "type": "object",
                "required": ["integration_status", "configured_provider"],
                "properties": {
                    "integration_status": {"type": "string"},
                    "configured_provider": {"type": "string"},
                },
            },
            trace_metadata={"test_name": "real_llm_integration_smoke"},
            model=config.model,
            base_url=config.base_url,
            api_key=config.api_key,
        )

        # When
        output = OpenAIAgentsSdkRunner().run(request)

        # Then
        self.assertEqual("ok", output.get("integration_status"))
        self.assertEqual(expected_provider, output.get("configured_provider"))


if __name__ == "__main__":
    unittest.main()
