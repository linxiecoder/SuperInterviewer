from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Protocol, assert_never

from superinterviewer.contracts.skill_contract_validate import JsonObject, JsonValue


@dataclass(frozen=True, slots=True)
class SdkRunRequest:
    agent_name: str
    prompt: str
    output_schema: JsonObject
    trace_metadata: JsonObject
    model: str | None = None
    base_url: str | None = None
    api_key: str | None = field(default=None, repr=False)
    tracing_disabled: bool = True


class SdkRunner(Protocol):
    def run(self, request: SdkRunRequest) -> JsonObject: ...


class OpenAIAgentsSdkRunner:
    def run(self, request: SdkRunRequest) -> JsonObject:
        from agents import Agent, RunConfig, Runner, set_default_openai_client
        from openai import AsyncOpenAI
        from pydantic import BaseModel, ConfigDict

        if request.api_key and request.base_url:
            set_default_openai_client(
                AsyncOpenAI(api_key=request.api_key, base_url=request.base_url),
                use_for_tracing=False,
            )

        class StructuredOutput(BaseModel):
            model_config = ConfigDict(frozen=True)
            content: dict[str, JsonValue]

        agent = (
            Agent(name=request.agent_name, instructions=request.prompt, output_type=StructuredOutput)
            if request.model is None
            else Agent(
                name=request.agent_name,
                instructions=request.prompt,
                model=request.model,
                output_type=StructuredOutput,
            )
        )
        output = Runner.run_sync(
            agent,
            request.prompt,
            run_config=RunConfig(
                tracing_disabled=request.tracing_disabled,
                trace_metadata=request.trace_metadata,
            ),
        ).final_output
        return copy_json_object(output.content) if isinstance(output, StructuredOutput) else parse_sdk_output(output)


def parse_sdk_output(value: JsonValue) -> JsonObject:
    match value:
        case dict() as data:
            return copy_json_object(data)
        case str() as text:
            try:
                parsed = json.loads(text)
            except json.JSONDecodeError:
                return {"raw_text": text}
            return parse_sdk_output(parsed)
        case None | bool() | int() | float() | list() as unexpected:
            return {"raw_output": json_text(unexpected)}
        case unreachable:
            assert_never(unreachable)


def copy_json_object(value: JsonObject) -> JsonObject:
    return json.loads(json_text(value))


def json_text(value: JsonValue) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True)
