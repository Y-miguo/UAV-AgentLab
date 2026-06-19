from pathlib import Path

from uav_agentlab.mission_dsl.schema import load_mission
from uav_agentlab.replanning.repair import run_replanning_loop
from uav_agentlab.simulators.mocksim import MockSim


def test_blocked_mission_fails_before_replanning():
    mission = load_mission(Path("tasks/replanning/blocked_goto_001.json"))
    result = MockSim().run(mission)
    assert not result.success
    assert result.failure_reason is not None
    assert result.failure_reason.startswith("path_blocked")


def test_blocked_mission_succeeds_after_replanning():
    mission = load_mission(Path("tasks/replanning/blocked_goto_001.json"))
    report = run_replanning_loop(mission, max_attempts=2)
    assert report.success
    assert len(report.attempts) >= 2
    assert report.final_result.success
