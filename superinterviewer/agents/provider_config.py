from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum, unique
from pathlib import Path
from typing import Final


PRODUCTION_ENV: Final = Path(".env")
TEST_ENV: Final = Path(".env.test")
INTEGRATION_FLAG: Final = "SUPERINTERVIEWER_RUN_LLM_INTEGRATION"


@unique
class LlmProvider(StrEnum):
    OPENAI = "openai"
    DEEPSEEK = "deepseek"
    OPENAI_COMPATIBLE = "openai_compatible"


@dataclass(frozen=True, slots=True)
class ProviderConfigError(Exception):
    field: str
    reason: str

    def __str__(self) -> str:
        return f"{self.field}: {self.reason}"


@dataclass(frozen=True, slots=True)
class ProviderEnvKeys:
    provider: str
    model: str
    base_url: str
    api_key: str


@dataclass(frozen=True, slots=True)
class LlmProviderConfig:
    provider: LlmProvider
    model: str
    base_url: str
    api_key: str

    @property
    def redacted_api_key(self) -> str:
        return _redact_key(self.api_key)


PRODUCTION_KEYS: Final = ProviderEnvKeys(
    provider="SUPERINTERVIEWER_PROVIDER",
    model="SUPERINTERVIEWER_MODEL",
    base_url="SUPERINTERVIEWER_BASE_URL",
    api_key="SUPERINTERVIEWER_API_KEY",
)
TEST_KEYS: Final = ProviderEnvKeys(
    provider="SUPERINTERVIEWER_TEST_PROVIDER",
    model="SUPERINTERVIEWER_TEST_MODEL",
    base_url="SUPERINTERVIEWER_TEST_BASE_URL",
    api_key="SUPERINTERVIEWER_TEST_API_KEY",
)


def load_provider_config(env_file: Path = PRODUCTION_ENV) -> LlmProviderConfig:
    return _config_from(_read_env_file(env_file), PRODUCTION_KEYS, env_file)


def load_test_provider_config(env_file: Path = TEST_ENV) -> LlmProviderConfig:
    return _config_from(_read_env_file(env_file), TEST_KEYS, env_file)


def llm_integration_enabled(env_file: Path = TEST_ENV) -> bool:
    if not env_file.exists():
        return False
    return _read_env_file(env_file).get(INTEGRATION_FLAG, "").strip() == "1"


def _config_from(values: dict[str, str], keys: ProviderEnvKeys, env_file: Path) -> LlmProviderConfig:
    provider_name = _required(values, keys.provider, env_file)
    try:
        provider = LlmProvider(provider_name.lower())
    except ValueError as error:
        raise ProviderConfigError(keys.provider, f"unsupported provider: {provider_name}") from error
    return LlmProviderConfig(
        provider=provider,
        model=_required(values, keys.model, env_file),
        base_url=_required(values, keys.base_url, env_file),
        api_key=_required(values, keys.api_key, env_file),
    )


def _required(values: dict[str, str], key: str, env_file: Path) -> str:
    value = values.get(key, "").strip()
    if value == "":
        raise ProviderConfigError(key, f"must be set in {env_file.name}")
    return value


def _read_env_file(env_file: Path) -> dict[str, str]:
    if not env_file.exists():
        raise ProviderConfigError(str(env_file), "file not found")
    values: dict[str, str] = {}
    for raw_line in env_file.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip().removeprefix("\ufeff").strip()
        if line == "" or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line.removeprefix("export ").strip()
        key, separator, raw_value = line.partition("=")
        if separator == "":
            continue
        values[_env_key(key)] = _unquote(raw_value.strip())
    return values


def _env_key(value: str) -> str:
    return value.strip().removeprefix("\ufeff").strip()


def _unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1]
    return value


def _redact_key(api_key: str) -> str:
    return f"{api_key[:3]}***" if api_key else "***"
