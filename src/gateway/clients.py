from __future__ import annotations

from collections.abc import Mapping
from typing import Any, cast

from opentelemetry.trace import TracerProvider
from pydantic_ai import Agent
from pydantic_ai.capabilities import Instrumentation
from pydantic_ai.exceptions import AgentRunError, ModelAuthenticationError, ModelNotFoundError
from pydantic_ai.models.instrumented import InstrumentationSettings
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.ollama import OllamaProvider
from pydantic_ai.providers.openai import OpenAIProvider
from pydantic_ai.providers.openrouter import OpenRouterProvider
from pydantic_ai.settings import ModelSettings

from config import ModelEntry, Route
from gateway.door import ClientFactory, GatewayFailed, ModelClient
from kernel import Code

TEMPERATURE = 0
INCLUDE_CONTENT = False


def _provider(route: Route, keys: Mapping[str, str]) -> OllamaProvider | OpenRouterProvider | OpenAIProvider:
    key = keys.get(route.key_env or "", "").strip() or None
    if route.key_env and key is None:
        raise GatewayFailed(Code.KEY_MISSING)
    if route.kind == "ollama":
        return OllamaProvider(base_url=route.base_url)
    if route.kind == "openrouter":
        return OpenRouterProvider(api_key=key)
    return OpenAIProvider(base_url=route.base_url, api_key=key)


class AgentClient:
    def __init__(
        self, entry: ModelEntry, route: Route, keys: Mapping[str, str], tracer_provider: TracerProvider | None = None
    ) -> None:
        self.host = route.host
        self.settings: dict[str, Any] = {**entry.settings, "temperature": TEMPERATURE}
        self.include_content = INCLUDE_CONTENT
        self.agent: Agent[None, str] = Agent(
            OpenAIChatModel(entry.id, provider=_provider(route, keys)),
            output_type=str,
            model_settings=cast(ModelSettings, self.settings),
            capabilities=[
                Instrumentation(InstrumentationSettings(include_content=False, tracer_provider=tracer_provider))
            ],
        )

    def complete(self, text: str) -> str:
        try:
            return self.agent.run_sync(text).output
        except ModelAuthenticationError:
            raise GatewayFailed(Code.MODEL_AUTH_ERROR) from None
        except ModelNotFoundError:
            raise GatewayFailed(Code.MODEL_NOT_FOUND) from None
        except AgentRunError:
            raise RuntimeError(Code.MODEL_ERROR) from None


def real_factory(keys: Mapping[str, str], tracer_provider: TracerProvider | None = None) -> ClientFactory:
    def make(name: str, entry: ModelEntry, route: Route) -> ModelClient:
        return AgentClient(entry, route, keys, tracer_provider)

    return make
