from pathlib import Path

from uav_agentlab.dashboard.server import create_handler
from uav_agentlab.mission_dsl.schema import load_mission
from uav_agentlab.simulators.mocksim import MockSim


def test_dashboard_handler_task_payload():
    handler = create_handler(Path('.'))
    assert handler.project_root.exists()


def test_dashboard_core_run_path():
    mission = load_mission(Path('tasks/inspection/inspection_001.json'))
    result = MockSim().run(mission)
    assert result.success
    assert result.path_length_m > 0
