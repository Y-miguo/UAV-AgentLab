from __future__ import annotations

from copy import deepcopy

from pydantic import BaseModel

from uav_agentlab.llm_providers.base import LLMProvider
from uav_agentlab.mission_dsl.schema import Mission, MissionStep, Point3D, parse_mission_json
from uav_agentlab.simulators.mocksim import MockSim, SimulationResult


class ReplanAttempt(BaseModel):
    attempt: int
    mission_id: str
    success: bool
    failure_reason: str | None
    inserted_steps: int = 0
    strategy: str = "rule"
    llm_error: str | None = None


class ReplanReport(BaseModel):
    original_mission_id: str
    success: bool
    attempts: list[ReplanAttempt]
    final_mission: Mission
    final_result: SimulationResult


def run_replanning_loop(mission: Mission, max_attempts: int = 2, strategy: str = "rule", llm_provider: LLMProvider | None = None) -> ReplanReport:
    simulator = MockSim()
    current_mission = mission
    attempts: list[ReplanAttempt] = []
    final_result = simulator.run(current_mission)
    attempts.append(ReplanAttempt(attempt=0, mission_id=current_mission.mission_id, success=final_result.success, failure_reason=final_result.failure_reason))

    for attempt in range(1, max_attempts + 1):
        if final_result.success:
            break
        repaired = None
        llm_error = None
        used_strategy = strategy
        should_try_llm = strategy in {"llm", "hybrid"} and llm_provider is not None
        if strategy == "hybrid" and attempts and attempts[-1].strategy == "llm" and not attempts[-1].success:
            should_try_llm = False
        if should_try_llm:
            try:
                repaired = repair_with_llm(current_mission, final_result, llm_provider)
                used_strategy = "llm"
            except Exception as exc:
                llm_error = str(exc)
                if strategy == "llm":
                    attempts.append(ReplanAttempt(attempt=attempt, mission_id=current_mission.mission_id, success=False, failure_reason=final_result.failure_reason, strategy="llm", llm_error=llm_error))
                    break
        if repaired is None:
            repaired = repair_blocked_path(current_mission, final_result, attempt)
            used_strategy = "rule_fallback" if strategy == "hybrid" and llm_error else "rule"
        if repaired is None:
            break
        current_mission, inserted_steps = repaired
        final_result = simulator.run(current_mission)
        attempts.append(ReplanAttempt(attempt=attempt, mission_id=current_mission.mission_id, success=final_result.success, failure_reason=final_result.failure_reason, inserted_steps=inserted_steps, strategy=used_strategy, llm_error=llm_error))

    return ReplanReport(original_mission_id=mission.mission_id, success=final_result.success, attempts=attempts, final_mission=current_mission, final_result=final_result)


def repair_with_llm(mission: Mission, result: SimulationResult, llm_provider: LLMProvider) -> tuple[Mission, int]:
    if not hasattr(llm_provider, "repair_mission_json"):
        raise TypeError("LLM provider does not support repair_mission_json")
    mission_json = mission.model_dump_json(indent=2)
    failure_json = result.model_dump_json(indent=2)
    repaired_json = llm_provider.repair_mission_json(mission_json, failure_json)  # type: ignore[attr-defined]
    repaired = parse_mission_json(repaired_json)
    return repaired, max(0, len(repaired.steps) - len(mission.steps))


def repair_blocked_path(mission: Mission, result: SimulationResult, attempt: int = 1) -> tuple[Mission, int] | None:
    if result.failure_reason is None or not result.failure_reason.startswith("path_blocked:"):
        return None
    if result.failed_step_index is None:
        return None
    failed_step = mission.steps[result.failed_step_index]
    if failed_step.type == "GOTO" and failed_step.target is not None:
        target = failed_step.target
    elif failed_step.type == "RETURN_HOME":
        current_position = result.current_position or mission.home
        target = Point3D(x=mission.home.x, y=mission.home.y, z=current_position.z)
    else:
        return None

    obstacle_name = result.failure_reason.split(":", 1)[1]
    obstacle = next((item for item in mission.obstacles if item.name == obstacle_name), None)
    if obstacle is None:
        return None

    current_position = result.current_position or mission.home
    detour_margin = obstacle.radius_m + 15 + attempt * 5
    dx = target.x - current_position.x
    dy = target.y - current_position.y
    length = (dx * dx + dy * dy) ** 0.5 or 1.0
    normal_x = -dy / length
    normal_y = dx / length

    detour_a = Point3D(x=obstacle.center.x + normal_x * detour_margin, y=obstacle.center.y + normal_y * detour_margin, z=target.z)
    detour_b = Point3D(x=target.x + normal_x * detour_margin, y=target.y + normal_y * detour_margin, z=target.z)

    repaired = deepcopy(mission)
    repaired.mission_id = f"{mission.mission_id}_replanned_{attempt}"
    repaired.objective = mission.objective + f" | Replanned around obstacle {obstacle.name}."
    repaired_steps = repaired.steps
    repaired_steps[result.failed_step_index:result.failed_step_index] = [
        MissionStep(type="GOTO", target=detour_a, label=f"detour_{obstacle.name}_a"),
        MissionStep(type="GOTO", target=detour_b, label=f"detour_{obstacle.name}_b"),
    ]
    return repaired, 2
