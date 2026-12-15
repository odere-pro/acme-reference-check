from __future__ import annotations

import ssl
from collections.abc import Mapping
from functools import cache
from typing import Any, cast
from urllib.parse import urlsplit

import httpx
import httpx2
from opentelemetry.trace import TracerProvider
from pydantic_ai import Agent
from pydantic_ai.capabilities import Instrumentation
from pydantic_ai.exceptions import AgentRunError, ModelAuthenticationError, ModelNotFoundError
from pydantic_ai.models.instrumented import InstrumentationSettings
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.models.openrouter import OpenRouterModel
from pydantic_ai.providers.ollama import OllamaProvider
from pydantic_ai.providers.openai import OpenAIProvider
from pydantic_ai.providers.openrouter import OpenRouterProvider
from pydantic_ai.settings import ModelSettings

from config import DigestSource, ModelEntry, Route
from gateway.door import GatewayFailed
from gateway.ports import ClientFactory, Completion, ModelClient
from kernel import Code

HttpClient = httpx.AsyncClient | httpx2.AsyncClient
ONE_USE = httpx2.Limits(max_keepalive_connections=0)
TEMPERATURE = 0
INCLUDE_CONTENT = False
DIGEST_TIMEOUT_S = 5.0
DIGEST_ERRORS = (httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError)
LISTINGS: Mapping[str, tuple[str, str, str, str]] = {
    "ollama": ("/api/tags", "models", "name", "digest"),
    "openrouter": ("/models", "data", "id", "canonical_slug"),
}


def _provider(
    route: Route, keys: Mapping[str, str], http_client: HttpClient | None
) -> OllamaProvider | OpenRouterProvider | OpenAIProvider:
    key = keys.get(route.key_env or "", "").strip() or None
    if route.key_env and key is None:
        raise GatewayFailed(Code.KEY_MISSING)
    if route.kind == "ollama":
        return OllamaProvider(base_url=route.base_url, http_client=http_client)
    if route.kind == "openrouter":
        return OpenRouterProvider(api_key=key, base_url=route.base_url, http_client=http_client)
    return OpenAIProvider(base_url=route.base_url, api_key=key, http_client=http_client)


@cache
def client_tls(cert: str, key: str) -> ssl.SSLContext:
    context = ssl.create_default_context()
    try:
        context.load_cert_chain(cert, key)
    except (OSError, ssl.SSLError):
        raise RuntimeError(Code.BAD_CONFIG) from None
    return context


def tls_client(cert: str, key: str) -> httpx2.AsyncClient:
    transport = httpx2.AsyncHTTPTransport(verify=client_tls(cert, key), limits=ONE_USE)
    return httpx2.AsyncClient(transport=transport)


def _http(route: Route, http_client: HttpClient | None) -> HttpClient | None:
    pair = route.client_pair
    if http_client is not None and pair is not None:
        raise RuntimeError(Code.BAD_CONFIG)
    if pair is None:
        return http_client
    return tls_client(*pair)


def _routing(entry: ModelEntry, route: Route) -> dict[str, Any]:
    routing = {**(entry.provider or {}), **(route.provider or {})}
    if routing and route.kind != "openrouter":
        raise RuntimeError(Code.BAD_CONFIG)
    return routing


class AgentClient:
    def __init__(
        self,
        entry: ModelEntry,
        route: Route,
        keys: Mapping[str, str],
        tracer_provider: TracerProvider | None = None,
        http_client: HttpClient | None = None,
    ) -> None:
        routing = _routing(entry, route)
        provider = _provider(route, keys, _http(route, http_client))
        self.host = urlsplit(provider.base_url).hostname or ""
        self.settings: dict[str, Any] = {**entry.settings, "temperature": TEMPERATURE}
        if routing:
            self.settings["openrouter_provider"] = routing
        model_class = OpenRouterModel if isinstance(provider, OpenRouterProvider) else OpenAIChatModel
        self.include_content = INCLUDE_CONTENT
        self.agent: Agent[None, str] = Agent(
            model_class(entry.id, provider=provider),
            output_type=str,
            model_settings=cast(ModelSettings, self.settings),
            capabilities=[
                Instrumentation(InstrumentationSettings(include_content=False, tracer_provider=tracer_provider))
            ],
        )

    def complete(self, text: str, timeout_s: float) -> Completion:
        try:
            result = self.agent.run_sync(text, model_settings=ModelSettings(timeout=timeout_s))
            usage = result.usage
            return Completion(result.output, usage.input_tokens, usage.output_tokens)
        except ModelAuthenticationError:
            raise GatewayFailed(Code.MODEL_AUTH_ERROR) from None
        except ModelNotFoundError:
            raise GatewayFailed(Code.MODEL_NOT_FOUND) from None
        except AgentRunError:
            raise RuntimeError(Code.MODEL_ERROR) from None


def _listing_url(route: Route, path: str) -> str:
    base = route.base_url.rstrip("/")
    return (base.removesuffix("/v1") if route.kind == "ollama" else base) + path


def model_digest(
    entry: ModelEntry, route: Route, keys: Mapping[str, str], http_client: httpx.Client | None = None
) -> str | None:
    listing = LISTINGS.get(route.kind)
    if listing is None:
        return None
    path, items, name_field, digest_field = listing
    key = keys.get(route.key_env or "", "").strip()
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    client = http_client or httpx.Client(timeout=DIGEST_TIMEOUT_S)
    try:
        body = client.get(_listing_url(route, path), headers=headers).raise_for_status().json()
        found = next((item.get(digest_field) for item in body[items] if item.get(name_field) == entry.id), None)
    except DIGEST_ERRORS:
        return None
    return found if isinstance(found, str) and found else None


def real_digests(keys: Mapping[str, str]) -> DigestSource:
    def source(entry: ModelEntry, route: Route) -> str | None:
        return model_digest(entry, route, keys)

    return source


def real_factory(keys: Mapping[str, str], tracer_provider: TracerProvider | None = None) -> ClientFactory:
    def make(name: str, entry: ModelEntry, route: Route) -> ModelClient:
        return AgentClient(entry, route, keys, tracer_provider)

    return make
