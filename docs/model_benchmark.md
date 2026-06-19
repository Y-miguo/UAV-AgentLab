# Model Benchmark

UAV-AgentLab can benchmark multiple planners or LLMs on natural-language prompts.

## Command

```powershell
python -m uav_agentlab.cli benchmark-models --models rule,ollama:gemma4:12b --output-dir paper\experiments
```

## Outputs

- `paper/experiments/model_benchmark.json`
- `paper/experiments/model_benchmark.csv`
- `paper/experiments/model_benchmark_report.md`
- `paper/experiments/model_benchmark_success_rate.png`

## Metrics

- Parse rate.
- Safety-valid rate.
- Simulation success rate.
- Average path length.

## Notes

Local LLM outputs can vary. UAV-AgentLab normalizes common Mission DSL aliases and uses deterministic simulation to evaluate whether generated plans are executable.
