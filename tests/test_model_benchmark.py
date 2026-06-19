from uav_agentlab.benchmark.model_benchmark import run_model_benchmark, save_model_benchmark


def test_model_benchmark_rule_outputs(tmp_path):
    summary = run_model_benchmark(['rule'], prompts=['巡检 A、B、C 三个点并返回'])
    save_model_benchmark(summary, tmp_path)
    assert summary.metrics['rule']['success_rate'] == 1.0
    assert (tmp_path / 'model_benchmark.json').exists()
    assert (tmp_path / 'model_benchmark.csv').exists()
    assert (tmp_path / 'model_benchmark_success_rate.png').exists()
