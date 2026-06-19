from pathlib import Path

from uav_agentlab.benchmark.model_compare import compare_models
from uav_agentlab.mission_dsl.schema import load_mission
from uav_agentlab.replanning.repair import run_replanning_loop


def test_hybrid_replanning_falls_back_without_llm():
    mission = load_mission(Path("tasks/replanning/blocked_goto_001.json"))
    report = run_replanning_loop(mission, max_attempts=2, strategy="hybrid", llm_provider=None)
    assert report.success
    assert report.final_result.success


def test_rule_model_comparison_runs():
    rows = compare_models("巡检 A、B、C 三个点并返回", ["rule"])
    assert len(rows) == 1
    assert rows[0].parsed
    assert rows[0].safety_valid
    assert rows[0].success
