# Benchmark

UAV-AgentLab includes 31 benchmark tasks across five groups.

## Task Groups

- `basic`: simple demo tasks.
- `inspection`: waypoint inspection tasks.
- `search`: area search tasks.
- `semantic`: semantic target search tasks.
- `replanning`: blocked-path and unsafe tasks.

## Metrics

- Task success rate.
- Safety-valid rate.
- Average path length.
- Average flight time.
- Average battery usage.
- Replanning attempts.

## Standard Evaluation

```powershell
python -m uav_agentlab.cli eval tasks --output results/all_eval.json
```

## Paper Experiments

```powershell
python -m uav_agentlab.cli experiment --task-dir tasks --mode standard --output-dir paper\experiments
python -m uav_agentlab.cli ablation --task-dir tasks --output-dir paper\experiments
```

## Generated Outputs

- CSV tables.
- JSON result files.
- Markdown reports.
- Success-rate figures.
- Path-length figures.
