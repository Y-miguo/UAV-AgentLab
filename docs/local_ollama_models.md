# Local Ollama Model Choices

## Installed Models

The following models were installed and tested locally:

| Model | Approx Size | Capability | Recommended Role |
|---|---:|---|---|
| `gemma4:12b` | ~7.6 GB | text, tools, vision | stronger local planner / hybrid repair |
| `qwen2.5:3b` | ~1.9 GB | text, tools | lightweight planning baseline |
| `deepseek-r1:1.5b` | ~1.1 GB | text reasoning | small reasoning baseline |
| `moondream` | ~1.7 GB | vision | lightweight visual smoke tests |

## Do UAV Mission Planners Need Vision?

Not always.

For the current UAV-AgentLab pipeline, most tasks are **mission planning tasks**, not raw image-understanding tasks. A text-only model can still:

- parse natural-language missions;
- generate Mission DSL JSON;
- decide task order;
- add return-home and landing steps;
- reason about constraints;
- repair plans using failure logs.

Vision is needed later for tasks such as:

- detecting smoke from drone images;
- finding red roofs or damaged panels;
- interpreting real camera frames;
- visual semantic navigation;
- AirSim or real-drone perception loops.

Therefore, text-only models are valid and useful for Phase 1-5 planning benchmarks. Vision models are optional for future perception benchmarks.

## Observed Local Benchmark Results

The current model benchmark shows that smaller local models often produce parseable but incomplete plans. For example, a model may forget `LAND` or output non-standard action names. This is expected and useful: it demonstrates why UAV-AgentLab needs schema validation, alias normalization, safety checking, and hybrid fallback.

Generated files:

- `paper/experiments/model_benchmark.csv`
- `paper/experiments/model_benchmark.json`
- `paper/experiments/model_benchmark_success_rate.png`
- `leaderboard/leaderboard.md`

## Run the Benchmark

```powershell
python -m uav_agentlab.cli benchmark-models --models rule,ollama:gemma4:12b,ollama:qwen2.5:3b,ollama:deepseek-r1:1.5b --output-dir paper\experiments
python -m uav_agentlab.cli leaderboard --experiment-dir paper\experiments --output-dir leaderboard
```
