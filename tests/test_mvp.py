from pathlib import Path

from uav_agentlab.mission_dsl.schema import load_mission
from uav_agentlab.safety.validator import validate_mission
from uav_agentlab.simulators.mocksim import MockSim


def test_inspection_mission_is_safe_and_runs():
    mission = load_mission(Path("tasks/basic/inspection_001.json"))
    safety = validate_mission(mission)
    assert safety.valid
    result = MockSim().run(mission)
    assert result.success
    assert result.path_length_m > 0
    assert result.safety_violations == 0


def test_area_search_detects_smoke():
    mission = load_mission(Path("tasks/basic/area_search_001.json"))
    result = MockSim().run(mission)
    assert result.success
    assert "smoke_1" in result.detected_objects


def test_unsafe_mission_fails_safety():
    mission = load_mission(Path("tasks/replanning/unsafe_missing_return_001.json"))
    safety = validate_mission(mission)
    assert not safety.valid
    assert {issue.code for issue in safety.issues} >= {"missing_return_home", "missing_land", "missing_abort_conditions"}
