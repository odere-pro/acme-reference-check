from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from merge import Finding


class Versions(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    rules: str
    prompt: str
    model: str


class Output(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    request_id: str
    degraded: bool
    findings: list[Finding]
    versions: Versions


def render(output: Output) -> str:
    return output.model_dump_json(indent=2)
