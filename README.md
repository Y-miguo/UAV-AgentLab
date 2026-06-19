# UAV-AgentLab

<p align="center">
  <img src="assets/demo.gif" alt="UAV-AgentLab Demo" width="900">
</p>

**UAV-AgentLab** is an execution-centered benchmark, simulation, replanning, and visualization framework for LLM-based UAV mission agents.

It is designed for one central question:

> Can large language models safely and reliably transform natural-language UAV missions into executable UAV mission plans under constraints?

## Why UAV-AgentLab?

Most LLM + drone demos stop at "the model generated a plan". UAV-AgentLab goes further:

```text
Generate → Validate → Execute → Log → Replan → Score → Visualize → Export paper figures
```

The LLM never controls motors directly. It only produces structured mission plans that are validated before execution.

## Highlights

- 100-task extended benchmark plus the original 31-task development benchmark.
- Structured UAV Mission DSL.
- Safety validator for altitude, geofence, return-home, landing, distance, and abort conditions.
- Lightweight MockSim backend for fast cross-platform experiments.
- Failure-aware replanning with rule and hybrid LLM strategies.
- Ollama/Gemma local model support.
- Formal Web Dashboard with static frontend assets, task cards, timelines, trajectory plots, result gallery, model comparison, and reports.
- Paper tooling for CSV, JSON, Markdown reports, PNG figures, and DOCX manuscript generation.
- GitHub Actions CI configuration included.

## One-Click Dashboard

On Windows, double-click:

```text
启动可视化界面.bat
```

Then open:

```text
http://127.0.0.1:8765
```

More screenshots:

- `assets/dashboard.png`
- `assets/dashboard_with_charts.png`
- `assets/ablation_success_rate.png`\n- `leaderboard/leaderboard.md`

## Quick Start

```powershell
python -m pip install -e ".[dev]"
pytest -q
python -m uav_agentlab.cli run tasks/inspection/inspection_001.json --plot results/demo.png
python -m uav_agentlab.cli replan tasks/replanning/blocked_goto_001.json --strategy hybrid --model gemma4:12b --plot results/replan.png
```

## Paper Experiments

```powershell
python -m uav_agentlab.cli experiment --task-dir tasks --mode standard --output-dir paper\experiments
python -m uav_agentlab.cli ablation --task-dir tasks --output-dir paper\experiments
python -m uav_agentlab.cli benchmark-models --models rule,ollama:gemma4:12b --output-dir paper\\experiments\npython -m uav_agentlab.cli leaderboard --experiment-dir paper\\experiments --output-dir leaderboard
```

## Paper Draft

- Markdown: `paper/draft.md`
- Word DOCX: `paper/draft.docx`
- Citation: `paper/citation.bib`

Regenerate DOCX:

```powershell
python scripts\make_paper_docx.py
```

## Documentation

- `docs/quickstart.md`
- `docs/mission_dsl.md`
- `docs/benchmark.md`
- `docs/model_benchmark.md`
- `docs/ollama_setup.md`\n- `docs/local_ollama_models.md`
- `docs/dashboard.md`
- `docs/release_checklist.md`
- `docs/UAV-AgentLab-Documentation.docx`

## Project Structure

```text
uav_agentlab/
├── benchmark/
├── dashboard/
├── experiments/
├── llm_providers/
├── mission_dsl/
├── replanning/
├── safety/
├── simulators/
└── visualization/
```

## Citation

```bibtex
@software{uav_agentlab_2026,
  title = {UAV-AgentLab: An Execution-Centered Benchmark and Simulation Framework for LLM-based UAV Mission Agents},
  author = {{UAV-AgentLab Contributors}},
  year = {2026},
  version = {0.1.0},
  url = {https://github.com/your-org/uav-agentlab},
  license = {Apache-2.0}
}
```

## License

Apache-2.0. See `LICENSE`.


