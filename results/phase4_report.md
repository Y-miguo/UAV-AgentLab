# UAV-AgentLab Phase 4 Report

## Benchmark Summary

| Suite | Tasks | Success | Success Rate | Safety Failures | Avg Path Length (m) |
|---|---:|---:|---:|---:|---:|
| all | 31 | 24 | 77.42% | 1 | 315.69 |
| basic | 2 | 2 | 100.00% | 0 | 308.78 |
| inspection | 8 | 8 | 100.00% | 0 | 160.31 |
| search | 8 | 8 | 100.00% | 0 | 453.99 |
| semantic | 6 | 6 | 100.00% | 0 | 699.07 |

## Replanning Summary

Replanning success: **True**. Attempts: #0=False, #1=False, #2=False, #3=True.

## Model Planning Comparison

| Model | Parsed | Safety Valid | Simulation Success | Path Length (m) | Error/Failure |
|---|---:|---:|---:|---:|---|
| rule | True | True | True | 147.57 |  |
| ollama:gemma4:12b | True | True | True | 150.0 |  |


## Dashboard Summary

Dashboard smoke tests passed through HTTP API endpoints. Browser screenshots were generated for the local dashboard page.


## Generated Artifacts

- `inspection_001_phase2.png`: trajectory plot for an inspection task.
- `blocked_goto_001_replan.png`: trajectory plot after obstacle-aware replanning.
- `phase3_hybrid_replan.png`: trajectory plot after LLM-assisted hybrid replanning.
- `phase3_model_compare.json`: model planning comparison with rule and Ollama/Gemma.
- `inspection_eval.json`, `search_eval.json`, `semantic_eval.json`: benchmark metrics.
- `phase3_hybrid_replan.json`: full LLM-assisted replanning trace.
- `dashboard_home.png` / `dashboard_home_chrome.png`: dashboard page screenshots.
- `dashboard_api_tasks.json`, `dashboard_api_run.json`, `dashboard_api_replan.json`: dashboard API smoke-test outputs.
