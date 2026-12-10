"""A config error gives a code and field places. It never gives a file value."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

import yaml
from pydantic import BaseModel, ValidationError

from config.schema import Checklist, Defaults, ModelEntry, ModelsFile, Role, Route

MODELS_PATH = Path("models.yaml")
BAD_CONFIG = "bad_config"
BAD_CHECKLIST = "bad_checklist"
KEY_MISSING = "key_missing"


class ConfigError(Exception):
    def __init__(self, code: str, fields: tuple[str, ...] = ()) -> None:
        super().__init__(f"{code}: {', '.join(fields) or 'file'}")
        self.code = code
        self.fields = fields


def _read[S: BaseModel](path: Path, schema: type[S], code: str) -> S:
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        raise ConfigError(code) from None
    try:
        return schema.model_validate(raw)
    except ValidationError as exc:
        fields = tuple(".".join(str(p) for p in err["loc"]) or "file" for err in exc.errors())
        raise ConfigError(code, fields) from None


@dataclass(frozen=True)
class ModelsConfig:
    defaults: Defaults
    routes: dict[str, Route]
    models: dict[str, ModelEntry]
    roles: dict[str, Role]

    def role_models(self, role: str, chain: str | None = None) -> list[str]:
        entry = self.roles.get(role)
        place = ("roles", role)
        if entry is None or (chain is not None and chain not in entry.chains):
            raise ConfigError(BAD_CONFIG, (".".join(place),))
        return list(entry.chains[chain].models) if chain is not None else [entry.primary]

    def switch_times(self, role: str, chain: str | None = None) -> list[float]:
        if chain is None:
            return []
        self.role_models(role, chain)
        return list(self.roles[role].chains[chain].switch_after_s)

    def host_of(self, model: str) -> str:
        return self.routes[self.models[model].route].host

    def allowed_hosts(self) -> frozenset[str]:
        return frozenset(route.host for route in self.routes.values())


def _check_links(data: ModelsFile) -> None:
    bad_models = tuple(f"models.{name}.route" for name, m in data.models.items() if m.route not in data.routes)
    bad_roles = tuple(
        f"roles.{name}" for name, role in data.roles.items() if set(role.model_names()) - set(data.models)
    )
    if bad_models or bad_roles:
        raise ConfigError(BAD_CONFIG, bad_models + bad_roles)


def load_models(path: Path = MODELS_PATH) -> ModelsConfig:
    data = _read(path, ModelsFile, BAD_CONFIG)
    _check_links(data)
    return ModelsConfig(defaults=data.defaults, routes=data.routes, models=data.models, roles=data.roles)


def require_keys(config: ModelsConfig, role: str, chain: str | None, env: Mapping[str, str]) -> None:
    """Each route of the role reads its key from the environment. A missing key stops the start. No default key."""
    routes = {config.models[name].route for name in config.role_models(role, chain)}
    missing = tuple(
        f"routes.{name}.key_env"
        for name in sorted(routes)
        if config.routes[name].key_env and not env.get(config.routes[name].key_env or "", "").strip()
    )
    if missing:
        raise ConfigError(KEY_MISSING, missing)


def load_checklist(path: Path) -> Checklist:
    return _read(path, Checklist, BAD_CHECKLIST)
