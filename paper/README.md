# Paper Materials

This folder contains the Phase 6 paper draft and experiment artifacts for UAV-AgentLab.

## Main Files

- `draft.md`: Markdown manuscript draft.
- `draft.docx`: Word manuscript draft generated from `draft.md`.
- `experiments/suite_standard.csv`: standard benchmark table.
- `experiments/ablation.csv`: ablation experiment table.
- `experiments/*_success_rate.png`: paper-ready success-rate figures.
- `experiments/*_path_length.png`: paper-ready path-length figures.

## Regenerate DOCX

```powershell
python scripts\make_paper_docx.py
```

## Regenerate Experiments

```powershell
python -m uav_agentlab.cli experiment --task-dir tasks --mode standard --output-dir paper\experiments
python -m uav_agentlab.cli ablation --task-dir tasks --output-dir paper\experiments
```

## Current Draft Title

UAV-AgentLab: An Execution-Centered Benchmark and Simulation Framework for LLM-based UAV Mission Agents
