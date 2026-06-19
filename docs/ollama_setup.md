# Ollama Setup

UAV-AgentLab supports local LLMs through Ollama.

## Check Ollama

```powershell
ollama list
```

The current tested model is:

```text
gemma4:12b
```

## Model Planning

```powershell
python -m uav_agentlab.cli plan "巡检 A、B、C 三个点，每个点拍照，然后返回降落" --provider ollama --model gemma4:12b --run-after
```

## Model Comparison

```powershell
python -m uav_agentlab.cli compare "巡检 A、B、C 三个点，每个点拍照，然后返回降落。最大高度 30 米。" --models rule,ollama:gemma4:12b
```

## Hybrid Replanning

```powershell
python -m uav_agentlab.cli replan tasks/replanning/blocked_goto_001.json --strategy hybrid --model gemma4:12b --max-attempts 3
```

## Notes

LLM outputs may drift from the schema. UAV-AgentLab normalizes common aliases and uses hybrid rule fallback when LLM repair fails.
