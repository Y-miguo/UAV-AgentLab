from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel

from uav_agentlab.mission_dsl.schema import load_mission
from uav_agentlab.safety.validator import validate_mission
from uav_agentlab.simulators.mocksim import MockSim


class EvaluationResult(BaseModel):
    task_count: int
    success_count: int
    success_rate: float
    safety_failure_count: int
    average_flight_time_sec: float
    average_path_length_m: float
    results: list[dict]


def evaluate_paths(paths: list[str | Path]) -> EvaluationResult:
    simulator = MockSim()
    rows: list[dict] = []
    success_count = 0
    safety_failures = 0
    total_time = 0.0
    total_path = 0.0
    for path in paths:
        mission = load_mission(path)
        safety = validate_mission(mission)
        result = simulator.run(mission)
        success_count += int(result.success)
        safety_failures += int(not safety.valid)
        total_time += result.flight_time_sec
        total_path += result.path_length_m
        rows.append({"task": str(path), "mission_id": mission.mission_id, "safety_valid": safety.valid, "success": result.success, "failure_reason": result.failure_reason, "flight_time_sec": result.flight_time_sec, "path_length_m": result.path_length_m, "battery_used_percent": result.battery_used_percent, "detected_objects": result.detected_objects})
    task_count = len(paths)
    return EvaluationResult(task_count=task_count, success_count=success_count, success_rate=success_count / task_count if task_count else 0.0, safety_failure_count=safety_failures, average_flight_time_sec=total_time / task_count if task_count else 0.0, average_path_length_m=total_path / task_count if task_count else 0.0, results=rows)


def save_evaluation(result: EvaluationResult, output: str | Path) -> None:
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    Path(output).write_text(json.dumps(result.model_dump(), ensure_ascii=False, indent=2), encoding="utf-8")
