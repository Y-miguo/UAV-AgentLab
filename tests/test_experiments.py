from pathlib import Path

from uav_agentlab.experiments.runner import run_suite_experiment, save_experiment_outputs


def test_experiment_outputs_are_generated(tmp_path):
    summary = run_suite_experiment(Path("tasks/inspection"), mode="standard")
    save_experiment_outputs(summary, tmp_path)
    assert summary.rows
    assert (tmp_path / "suite_standard.json").exists()
    assert (tmp_path / "suite_standard.csv").exists()
    assert (tmp_path / "suite_standard_report.md").exists()
    assert (tmp_path / "suite_standard_success_rate.png").exists()
    assert (tmp_path / "suite_standard_path_length.png").exists()
