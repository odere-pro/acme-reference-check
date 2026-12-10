from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path

import yaml
from pydantic import BaseModel, ValidationError

from config.schema import ModelEntry, ModelsConfig, ModelsFile, Route
from config.settings import Settings
from kernel import Code, CodedError
from resilience import BadBreakerPolicy, BadLimitPolicy, BadRetryPolicy, BreakerPolicy, LimitPolicy, RetryPolicy
from rules.schema import Checklist

MODELS_PATH = Path(__file__).resolve().parents[2] / "models.yaml"
BAD_CONFIG = Code.BAD_CONFIG
BAD_CHECKLIST = Code.BAD_CHECKLIST
KEY_MISSING = Code.KEY_MISSING
MODEL_MISSING = Code.MODEL_MISSING
MODEL_NOT_EVALUATED = Code.MODEL_NOT_EVALUATED
UNGATED_KINDS = frozenset({"ollama"})
DEFAULT_PROVIDER = "local"
REMOTE_SHARE = 0.6
DigestSource = Callable[[ModelEntry, Route], str | None]


class ConfigError(CodedError):
    def __init__(self, code: Code, fields: tuple[str, ...] = ()) -> None:
        super().__init__(code)
        self.fields = fields

    def __str__(self) -> str:
        return f"{self.code}: {', '.join(self.fields) or 'file'}"


def _read[S: BaseModel](path: Path, schema: type[S], code: Code) -> S:
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        raise ConfigError(code) from None
    try:
        return schema.model_validate(raw)
    except ValidationError as exc:
        fields = tuple(".".join(str(p) for p in err["loc"]) or "file" for err in exc.errors())
        raise ConfigError(code, fields) from None


def _bad_default(name: str, route: Route, models: dict[str, ModelEntry]) -> bool:
    if route.default_model is None:
        return False
    entry = models.get(route.default_model)
    return entry is None or entry.route != name


def _check_links(data: ModelsFile) -> None:
    bad_models = tuple(f"models.{name}.route" for name, m in data.models.items() if m.route not in data.routes)
    bad_defaults = tuple(
        f"routes.{name}.default_model" for name, route in data.routes.items() if _bad_default(name, route, data.models)
    )
    if bad_models or bad_defaults:
        raise ConfigError(BAD_CONFIG, bad_models + bad_defaults)


def _check_client_files(data: ModelsFile) -> None:
    missing = tuple(
        f"routes.{name}.{field}"
        for name, route in data.routes.items()
        for field, value in (("client_cert", route.client_cert), ("client_key", route.client_key))
        if value is not None and not Path(value).is_file()
    )
    if missing:
        raise ConfigError(BAD_CONFIG, missing)


def load_models(path: Path = MODELS_PATH) -> ModelsConfig:
    data = _read(path, ModelsFile, BAD_CONFIG)
    _check_links(data)
    _check_client_files(data)
    config = ModelsConfig(routes=data.routes, models=data.models, resilience=data.resilience)
    retry_policy(config)
    breaker_policy(config)
    return config


def retry_policy(config: ModelsConfig) -> RetryPolicy:
    try:
        return RetryPolicy.from_mapping(config.resilience.retry.model_dump())
    except BadRetryPolicy:
        raise ConfigError(BAD_CONFIG, ("resilience.retry",)) from None


def breaker_policy(config: ModelsConfig) -> BreakerPolicy:
    try:
        return BreakerPolicy.from_mapping(config.resilience.breaker.model_dump())
    except BadBreakerPolicy:
        raise ConfigError(BAD_CONFIG, ("resilience.breaker",)) from None


def limit_policy(config: ModelsConfig) -> LimitPolicy:
    block = config.resilience.limit
    try:
        return LimitPolicy.from_mapping(block.model_dump() if block else {})
    except BadLimitPolicy:
        raise ConfigError(BAD_CONFIG, ("resilience.limit",)) from None


def _clean(value: str | None) -> str | None:
    return (value or "").strip() or None


def pick_model(config: ModelsConfig, provider: str | None, model: str | None) -> str:
    route_name = _clean(provider) or DEFAULT_PROVIDER
    route = config.routes.get(route_name)
    if route is None:
        raise ConfigError(BAD_CONFIG, ("routes",))
    name = _clean(model) or route.default_model
    if name is None:
        place = ".".join(("routes", route_name, "default_model"))
        raise ConfigError(MODEL_MISSING, (place,))
    entry = config.models.get(name)
    if entry is None or entry.route != route_name:
        raise ConfigError(BAD_CONFIG, ("models",))
    return name


def select_model(config: ModelsConfig, provider: str | None, model: str | None, keys: Mapping[str, str]) -> str:
    name = pick_model(config, provider, model)
    route_name = config.models[name].route
    key_env = config.routes[route_name].key_env
    if key_env and not keys.get(key_env, "").strip():
        place = ".".join(("routes", route_name, "key_env"))
        raise ConfigError(KEY_MISSING, (place,))
    return name


def gated(config: ModelsConfig, model: str) -> bool:
    return config.routes[config.models[model].route].kind not in UNGATED_KINDS


def _require_record(entry: ModelEntry, prompt: str) -> str | None:
    record = entry.eval
    if record is None or record.result != "pass" or record.prompt != prompt or record.model != entry.id:
        raise ConfigError(MODEL_NOT_EVALUATED, ("models",))
    return record.digest


def require_eval(config: ModelsConfig, model: str, prompt: str, digest: str | None = None) -> None:
    if not gated(config, model):
        return
    evaluated = _require_record(config.models[model], prompt)
    if evaluated is None or evaluated != digest:
        raise ConfigError(MODEL_NOT_EVALUATED, ("models",))


@dataclass(frozen=True)
class RunConfig:
    route: str
    model: str


def resolve(
    config: ModelsConfig, settings: Settings, provider: str | None = None, model: str | None = None
) -> RunConfig:
    route = _clean(provider) or settings.provider or DEFAULT_PROVIDER
    name = pick_model(config, route, _clean(model) or settings.model)
    return RunConfig(config.models[name].route, name)


def validate_run(
    config: ModelsConfig, run: RunConfig, keys: Mapping[str, str], prompt: str, digests: DigestSource | None = None
) -> None:
    select_model(config, run.route, run.model, keys)
    if not gated(config, run.model):
        return
    entry = config.models[run.model]
    _require_record(entry, prompt)
    served = digests(entry, config.routes[entry.route]) if digests else None
    require_eval(config, run.model, prompt, served)


def fallback_model(config: ModelsConfig, model: str) -> str | None:
    if config.models[model].route == DEFAULT_PROVIDER:
        return None
    local = config.routes.get(DEFAULT_PROVIDER)
    return local.default_model if local else None


@dataclass(frozen=True)
class Attempt:
    model: str
    budget_s: float


def attempts(config: ModelsConfig, run: RunConfig, time_limit_s: float) -> tuple[Attempt, ...]:
    fallback = fallback_model(config, run.model)
    if fallback is None:
        return (Attempt(run.model, time_limit_s),)
    return (Attempt(run.model, time_limit_s * REMOTE_SHARE), Attempt(fallback, time_limit_s))


def load_checklist(path: Path) -> Checklist:
    return _read(path, Checklist, BAD_CHECKLIST)
