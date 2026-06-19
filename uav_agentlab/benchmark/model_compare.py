from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel

from uav_agentlab.llm_providers.ollama import OllamaProvider
from uav_agentlab.llm_providers.rule_based import RuleBasedProvider
from uav_agentlab.mission_dsl.schema import parse_mission_json
from uav_agentlab.safety.validator import validate_mission
from uav_agentlab.simulators.mocksim import MockSim


class ModelComparisonRow(BaseModel):
    name: str
    provider: str
    model: str | None = None
    parsed: bool
    safety_valid: bool
    success: bool
    failure_reason: str | None = None
    flight_time_sec: float | None = None
    path_length_m: float | None = None
    error: str | None = None


def compare_models(prompt: str, specs: list[str]) -> list[ModelComparisonRow]:
    rows: list[ModelComparisonRow] = []
    for spec in specs:
        provider_name, _, model_name = spec.partition(":")
        label = spec
        try:
            provider = OllamaProvider(model=model_name or "gemma4:12b") if provider_name == "ollama" else RuleBasedProvider()
            mission = parse_mission_json(provider.generate_mission_json(prompt))
            safety = validate_mission(mission)
            result = MockSim().run(mission)
            rows.append(ModelComparisonRow(name=label, provider=provider_name, model=model_name or None, parsed=True, safety_valid=safety.valid, success=result.success, failure_reason=result.failure_reason, flight_time_sec=result.flight_time_sec, path_length_m=result.path_length_m))
        except Exception as exc:
            rows.append(ModelComparisonRow(name=label, provider=provider_name, model=model_name or None, parsed=False, safety_valid=False, success=False, error=str(exc)))
    return rows


def save_comparison(rows: list[ModelComparisonRow], output: str | Path) -> None:
    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps([row.model_dump() for row in rows], ensure_ascii=False, indent=2), encoding="utf-8")
